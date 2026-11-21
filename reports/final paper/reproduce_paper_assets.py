#!/usr/bin/env python3
"""End-to-end 3-model reproducibility script for the IEEE conference paper:
  "When Does Teamwork Help? Task Decomposability and Two-Boundary
   Model-Capability Gating of Multi-Agent LLM Coordination Under Equal Compute Budgets"

Reads the frozen benchmark and raw execution logs (11,420 zero-error runs):
  - benchmarks/eqbench_v1.jsonl                       (150 frozen tasks, SHA-256)
  - results/llama3.2_eqbench/run_trial0.jsonl         (3,600 Trial-0 paired rows, 3B)
  - results/qwen2.5-coder_eqbench/run.jsonl           (3,600 Trial-0 paired rows, 7B)
  - results/qwen3.8-27b_eqbench/run.jsonl             (3,600 Trial-0 paired rows, 27B)
  - results/llama3.2_eqbench/run.jsonl                (+620 Trial-1 repeat pairs, R5)
  - results/*/analysis*/tables/* & results/combined_analysis_3models/tables/*

Outputs into `reports/final paper/`:
  - data/paper_numbers.json          All exact headline & table numbers
  - data/tables_summary.csv          Complete 216-cell summary across 3 models
  - data/tables_crossfit.csv         Cross-fitted Best-MAS & topology deltas + TOST
  - data/tables_regressions.csv      Task-clustered OLS M1--M4 across 3B/7B/27B/Pooled
  - data/tables_robustness.csv       Robustness R1--R3 + rank-full M5 (no collinearity warnings)
  - data/tables_low_split.csv        D_Low sub-tier GSM8K vs HotpotQA split
  - data/tables_drift.csv            Empirical semantic drift & fallback telemetry
  - data/tables_trial_sensitivity.csv Repeat-trial stability (620 Llama T0 vs T1 pairs)
  - data/tables_case_study.csv       Enterprise 150-task 3-scale routing policy simulation
  - figures/fig1..fig8.{pdf,png}     Vector PDF + 400 DPI PNG figures

Re-run at any time from the repository root:
  python3 "reports/final paper/reproduce_paper_assets.py"
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

SEED = 0
N_BOOT = 2000

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
DATA_DIR = OUT_DIR / "data"
FIG_DIR = OUT_DIR / "figures"
DATA_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

LLAMA_T0_JSONL = ROOT / "results/llama3.2_eqbench/run_trial0.jsonl"
LLAMA_ALL_JSONL = ROOT / "results/llama3.2_eqbench/run.jsonl"
QWEN7_JSONL = ROOT / "results/qwen2.5-coder_eqbench/run.jsonl"
QWEN27_JSONL = ROOT / "results/qwen3.8-27b_eqbench/run.jsonl"

COMB_TABLES = ROOT / "results/combined_analysis_3models/tables"
LLAMA_TABLES = ROOT / "results/llama3.2_eqbench/analysis_trial0/tables"
QWEN7_TABLES = ROOT / "results/qwen2.5-coder_eqbench/analysis/tables"
QWEN27_TABLES = ROOT / "results/qwen3.8-27b_eqbench/analysis/tables"

MODELS = [
    ("llama3.2:latest", "Llama3.2-3B (3B)", "0_3B", "3B"),
    ("qwen2.5-coder:7b-instruct-q4_K_M", "Qwen2.5-Coder-7B (7B)", "1_7B", "7B"),
    ("Qwen3.8-27B-AWQ-INT4", "Qwen3.8-27B-AWQ (27B)", "2_27B", "27B"),
]

TOPO_ORDER = ["single_cot", "single_reflect", "single_bon", "mas_seq", "mas_hier", "mas_debate"]
TOPO_LABELS = {
    "single_cot": "Single: CoT",
    "single_reflect": "Single: Reflect",
    "single_bon": "Single: Best-of-N",
    "mas_seq": "MAS: Sequential",
    "mas_hier": "MAS: Hierarchical",
    "mas_debate": "MAS: Debate",
}
TIER_LABELS = {
    "low": r"$\mathcal{D}_{\mathrm{Low}}$ ($D{=}0$)",
    "med": r"$\mathcal{D}_{\mathrm{Med}}$ ($D{=}0.5$)",
    "high": r"$\mathcal{D}_{\mathrm{High}}$ ($D{=}1$)",
}
COLORS = {
    "single_cot": "#1f77b4",
    "single_reflect": "#e66101",
    "single_bon": "#1b9e77",
    "mas_seq": "#d95f02",
    "mas_hier": "#7570b3",
    "mas_debate": "#e7298a",
}
MARKERS = {
    "single_cot": "o",
    "single_reflect": "s",
    "single_bon": "^",
    "mas_seq": "D",
    "mas_hier": "v",
    "mas_debate": "P",
}

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif", "Liberation Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.5,
    "axes.titlesize": 9.3,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.4,
    "xtick.labelsize": 7.7,
    "ytick.labelsize": 7.7,
    "legend.fontsize": 7.4,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load_jsonl_dedup(path: Path) -> pd.DataFrame:
    latest = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            key = (r["model"], r["task_id"], r["topology"], r["budget"], r["trial"])
            latest[key] = r
    return pd.DataFrame(list(latest.values()))


def ols_cluster(formula: str, data: pd.DataFrame, group_col: str = "task_id"):
    sub = data.dropna(subset=["score"]).reset_index(drop=True)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = smf.ols(formula, data=sub).fit(cov_type="cluster", cov_kwds={"groups": sub[group_col]})
        assert len(w) == 0, f"Unexpected OLS warning on `{formula}`: {[str(x.message) for x in w]}"
    return res


def save_fig(fig: plt.Figure, stem: str):
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=400, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Diagrams (Figs 1, 2, 8)
def draw_box(ax, x, y, w, h, title, body="", fc="#f5f8fc", ec="#1f4e79", lw=1.2, title_c="#0f2c59", fontsize=8.0):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.014,rounding_size=0.022",
                         facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3)
    ax.add_patch(box)
    if body:
        ax.text(x + w / 2, y + h * 0.69, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_c, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center",
                fontsize=fontsize - 1.0, color="#222222", zorder=4, linespacing=1.18)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_c, zorder=4, linespacing=1.18)


def arrow(ax, x1, y1, x2, y2, label="", rad=0.0, ls="-", color="#2c3e50", lx_off=0.0, ly_off=0.02, lw=1.3):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.45", lw=lw, color=color,
                        linestyle=ls, connectionstyle=f"arc3,rad={rad}"),
        zorder=2,
    )
    if label:
        mx, my = (x1 + x2) / 2 + lx_off, (y1 + y2) / 2 + ly_off
        ax.text(mx, my, label, ha="center", va="center", fontsize=7.0, fontweight="bold",
                color=color, bbox=dict(boxstyle="round,pad=0.13", fc="white", ec="none", alpha=0.92), zorder=5)


def make_fig1_conceptual():
    fig, ax = plt.subplots(figsize=(8.8, 4.1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.015, 0.62, 0.23, 0.30, "Architecture (A)",
             "Single: CoT, Reflect, BoN\nMulti: Seq, Hier, Debate\n(Held Constant Base LLM)",
             fc="#eaf2fb", ec="#1f77b4", fontsize=7.5)
    draw_box(ax, 0.015, 0.12, 0.23, 0.28, "Equal Token Ceiling (B)",
             r"$B \in \{1\mathrm{k}, 2\mathrm{k}, 4\mathrm{k}, 8\mathrm{k}\}$" + "\n" + r"$B = B_{\mathrm{delib}} + B_{\mathrm{term}}$" + "\nAtomic Two-Phase Ledger",
             fc="#f4f6f8", ec="#555555", fontsize=7.5)

    draw_box(ax, 0.365, 0.68, 0.255, 0.24, "Coordination Tax (COR)",
             r"$\mathrm{COR} = T_{\mathrm{coord}} / T_{\mathrm{total}}$" + "\nSingle: 0  |  MAS: 0.26-0.96",
             fc="#fff5eb", ec="#d95f02", fontsize=7.5)
    draw_box(ax, 0.365, 0.36, 0.255, 0.22, "DPI Semantic Drift (dS)",
             r"$1 - \cos(E(\mathrm{work}), E(\mathrm{handoff}))$" + "\nSchema Compression vs Loss",
             fc="#fef0f7", ec="#e7298a", fontsize=7.5)

    draw_box(ax, 0.355, 0.04, 0.275, 0.21, "Task Decomposability (D)",
             "Low (0) -> Med (0.5) -> High (1)\nIndependent Subtask Fraction",
             fc="#edf8f3", ec="#1b9e77", fontsize=7.5)
    draw_box(ax, 0.720, 0.04, 0.265, 0.21, "Two-Boundary Cap. Gate (M)",
             "3B Deficit | 7B Crossover Window\n27B Single Saturation (TOST Parity)",
             fc="#f2eff9", ec="#7570b3", fontsize=7.3)

    draw_box(ax, 0.720, 0.50, 0.265, 0.38, "Task Accuracy (Y)\n& Pareto Frontier",
             "Exact Match / Unit Tests / F1\nCross-Fit Delta, TOST & Breakeven\nCluster-OLS (N=10,800 Trial-0)",
             fc="#eef7ee", ec="#1b5e20", lw=1.6, fontsize=7.4)

    arrow(ax, 0.245, 0.80, 0.365, 0.80, "H1 / RQ3", ly_off=0.045)
    arrow(ax, 0.245, 0.68, 0.365, 0.50, "DPI loss", lx_off=-0.01, ly_off=0.045)
    arrow(ax, 0.62, 0.80, 0.720, 0.73, "RQ3 (-)", lx_off=0.005, ly_off=0.045)
    arrow(ax, 0.62, 0.47, 0.720, 0.58, "Cascade", lx_off=-0.005, ly_off=-0.04)
    arrow(ax, 0.245, 0.27, 0.365, 0.42, "Clamp", ls="--", color="#555555", lx_off=-0.015, ly_off=-0.04)
    arrow(ax, 0.492, 0.25, 0.492, 0.36, "", ls="-", color="#1b9e77")
    arrow(ax, 0.61, 0.25, 0.735, 0.50, "RQ2: multi x D", color="#1b9e77", lw=1.5, lx_off=0.015, ly_off=-0.03)
    arrow(ax, 0.855, 0.25, 0.855, 0.50, "M5 Gate", color="#7570b3", lw=1.5, lx_off=0.06, ly_off=0.0)

    save_fig(fig, "fig1_conceptual_model")


def make_fig2_flowchart():
    fig, ax = plt.subplots(figsize=(9.5, 3.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    bw = 0.148
    draw_box(ax, 0.02, 0.34, bw, 0.50, "1. Frozen Corpus",
             "150 Tasks (SHA-256)\n50 Low: GSM8K+Hotpot\n50 Med: Code Rubric\n50 High: K=5 FEVER",
             fc="#eef5fc", ec="#1f77b4", fontsize=6.4)
    draw_box(ax, 0.22, 0.34, bw, 0.50, "2. CRN & Topologies",
             "CRN per (task, trial)\nSingle: CoT, Refl, BoN\nMAS: Seq, Hier, Deb\nB in {1k, 2k, 4k, 8k}",
             fc="#f4f7f9", ec="#2c3e50", fontsize=6.4)
    draw_box(ax, 0.42, 0.34, 0.160, 0.50, "3. Atomic Ledger",
             "o200k_base Tokenizer\nB_delib + 256 B_term\nOllama 3B & 7B (5060)\nvLLM 27B-AWQ (A40)",
             fc="#fff7ed", ec="#d95f02", fontsize=6.3)
    draw_box(ax, 0.63, 0.34, bw, 0.50, "4. Audit & Eval",
             "Isolated python -I\nnomic-embed Drift dS\n10,800 T0 (+620 T1)\n0 Errors / 100% <= B",
             fc="#f2f9f5", ec="#1b9e77", fontsize=6.3)
    draw_box(ax, 0.83, 0.34, bw, 0.50, "5. Inference",
             "Cross-Fit (50 splits)\nBoot CI & TOST (+-5pp)\nHolm + Cluster OLS\n3-Scale M5 & R1-R5",
             fc="#f5f1fa", ec="#7570b3", fontsize=6.3)

    arrow(ax, 0.183, 0.59, 0.206, 0.59, lw=1.4)
    arrow(ax, 0.383, 0.59, 0.406, 0.59, lw=1.4)
    arrow(ax, 0.595, 0.59, 0.616, 0.59, lw=1.4)
    arrow(ax, 0.793, 0.59, 0.816, 0.59, lw=1.4)

    draw_box(ax, 0.08, 0.04, 0.84, 0.18, "Methodological Anti-Confound Invariants",
             "Same-Model Weights Within Arm   |   Full Coordination Accounting (Re-read = T_coord)   |   Protected 256-Tok Terminal Emission Pool",
             fc="#f9f9f9", ec="#7f8c8d", fontsize=6.6)
    arrow(ax, 0.50, 0.23, 0.50, 0.325, ls="--", color="#7f8c8d")

    save_fig(fig, "fig2_methodology_flowchart")


# ------------------------------------------------------------------ Empirical Figures
def make_fig3_pareto(summ: pd.DataFrame):
    fig, axes = plt.subplots(3, 3, figsize=(7.6, 5.9), sharex=True, sharey=True)
    tiers = ["low", "med", "high"]
    xs = np.arange(4)
    xticks = ["1k", "2k", "4k", "8k"]

    for r, (mkey, mname, _, _) in enumerate(MODELS):
        for c, tier in enumerate(tiers):
            ax = axes[r, c]
            sub = summ[(summ.model == mkey) & (summ.tier == tier)]
            for topo in TOPO_ORDER:
                d = sub[sub.topology == topo].sort_values("budget")
                ls = "-" if topo.startswith("single") else "--"
                ax.errorbar(
                    xs, d.acc,
                    yerr=[d.acc - d.acc_lo, d.acc_hi - d.acc],
                    label=TOPO_LABELS[topo], color=COLORS[topo], marker=MARKERS[topo],
                    linestyle=ls, linewidth=1.35, markersize=3.8, capsize=1.8, elinewidth=0.75,
                )
            ax.set_xticks(xs)
            ax.set_xticklabels(xticks)
            ax.set_ylim(-0.03, 1.03)
            ax.grid(True, linestyle=":", alpha=0.55)
            if r == 0:
                ax.set_title(TIER_LABELS[tier])
            if c == 0:
                short_m = mname.split(" (")[0]
                ax.set_ylabel(f"{short_m}\nAccuracy (95% CI)")
            if r == 2:
                ax.set_xlabel("Token Budget $B$")

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=6, frameon=False, bbox_to_anchor=(0.5, 1.02), columnspacing=0.8)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    save_fig(fig, "fig3_pareto_frontiers")


def make_fig4_inversion(cf: pd.DataFrame):
    fig, axes = plt.subplots(1, 3, figsize=(9.2, 3.05), sharey=True)
    bcols = {1000: "#9ecae1", 2000: "#4292c6", 4000: "#2171b5", 8000: "#08306b"}
    offsets = {1000: -0.105, 2000: -0.035, 4000: 0.035, 8000: 0.105}
    ds = [0.0, 0.5, 1.0]

    for idx, (ax, (mkey, mname, _, _)) in enumerate(zip(axes, MODELS)):
        sub = cf[(cf.model == mkey) & (cf.contrast == "best_mas")]
        ax.axhline(0.0, color="#111111", linewidth=1.0, zorder=1)
        ax.axhspan(-0.05, 0.05, color="#e8f5e9", alpha=0.55, zorder=0)
        for B in [1000, 2000, 4000, 8000]:
            d = sub[sub.budget == B].sort_values("D")
            x = np.array(ds) + offsets[B]
            ax.errorbar(
                x, d.delta, yerr=[d.delta - d.ci_lo, d.ci_hi - d.delta],
                label=f"$B={B//1000}\\mathrm{{k}}$", color=bcols[B], marker="o", mfc="white", mec=bcols[B], mew=1.0,
                linewidth=1.4, markersize=4.4, capsize=2.1, elinewidth=0.85, zorder=3,
            )
            sig = (d.p_holm < 0.05).to_numpy()
            ax.scatter(x[sig], d.delta.to_numpy()[sig], s=30, color=bcols[B], edgecolor="black", linewidth=0.9, zorder=5)
            for xi, row in zip(x, d.itertuples()):
                if row.p_holm >= 0.05 and pd.notna(row.p_tost) and row.p_tost < 0.05:
                    ax.text(xi, row.ci_hi + 0.024, "=", ha="center", va="center", fontsize=7.6, fontweight="bold",
                            color="#1b5e20", zorder=6)
        ax.set_xticks(ds)
        ax.set_xticklabels(["Low ($D{=}0$)", "Med ($D{=}0.5$)", "High ($D{=}1$)"])
        ax.set_title(mname)
        ax.set_xlabel("Task Decomposability $D$")
        ax.grid(True, linestyle=":", alpha=0.55)
    axes[0].set_ylabel(r"Cross-Fitted $\Delta$ Acc. (Best MAS $-$ Best Single)")
    handles, labels = axes[0].get_legend_handles_labels()
    eq_patch = plt.Line2D([0], [0], color="none", marker="$=$", markerfacecolor="#1b5e20", markeredgecolor="#1b5e20", ms=7, label=r"TOST Equiv. ($\pm 5$ pp)")
    sig_h = plt.Line2D([0], [0], color="none", marker="o", markerfacecolor="#2171b5", markeredgecolor="black", ms=5.5)
    ns_h = plt.Line2D([0], [0], color="none", marker="o", markerfacecolor="white", markeredgecolor="#2171b5", ms=5.0)
    handles += [sig_h, ns_h, eq_patch]
    labels += [r"Holm $p<.05$ (filled)", "n.s. (hollow)", r"TOST equiv. ($\pm 5$ pp)"]
    fig.legend(handles, labels, loc="upper center", ncol=7, frameon=False, bbox_to_anchor=(0.5, 1.05), columnspacing=1.0)
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    save_fig(fig, "fig4_inversion_crossover")


def cor_acc_spearman(summ: pd.DataFrame) -> dict:
    """Cell-level Spearman rho(COR, acc) over MAS cells, excluding the starved mas_hier@1k cells
    (the same subset plotted in Fig. 6b). Reported per model and per model x tier."""
    ms = summ[(summ.arch == "multi") & ~((summ.topology == "mas_hier") & (summ.budget == 1000))]
    out = {}
    for mkey, d in ms.groupby("model"):
        r = stats.spearmanr(d.cor, d.acc)
        out[mkey] = {"rho": float(r.statistic), "p": float(r.pvalue), "n_cells": int(len(d)), "by_tier": {}}
        for tr, dt in d.groupby("tier"):
            rt = stats.spearmanr(dt.cor, dt.acc)
            out[mkey]["by_tier"][tr] = {"rho": float(rt.statistic), "p": float(rt.pvalue), "n_cells": int(len(dt))}
    return out


def make_fig6_cor(summ: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.4))

    ax = axes[0]
    sub7 = summ[(summ.model == "qwen2.5-coder:7b-instruct-q4_K_M") & (summ.tier == "high") & (summ.budget == 4000)]
    sub27 = summ[(summ.model == "Qwen3.8-27B-AWQ-INT4") & (summ.tier == "high") & (summ.budget == 4000)]
    rows_plot, ylabels = [], []
    for sub, lbl in [(sub7, "7B@4k"), (sub27, "27B@4k")]:
        for topo in TOPO_ORDER:
            r = sub[sub.topology == topo].iloc[0]
            B = 4000
            rows_plot.append([r.t_input / B, r.t_reasoning / B, r.t_coord / B, r.t_output / B])
            ylabels.append(f"{TOPO_LABELS[topo].replace('Single: ', 'S:').replace('MAS: ', 'M:')} ({lbl})")
    arr = np.array(rows_plot)
    y = np.arange(len(ylabels))
    left = np.zeros(len(ylabels))
    comp_names = ["Input", "Reasoning", "Coord.", "Output"]
    comp_cols = ["#377eb8", "#4daf4a", "#e66101", "#7570b3"]
    for j in range(4):
        ax.barh(y, arr[:, j], left=left, color=comp_cols[j], label=comp_names[j], height=0.72)
        left += arr[:, j]
    ax.barh(y, np.maximum(0, 1.0 - left), left=left, color="#e6e6e6", label="Unused", height=0.72)
    ax.axhline(5.5, color="#333333", linestyle="--", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=6.6)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.0)
    ax.set_xlabel(r"Share of Token Budget $B{=}4000$ ($\mathcal{D}_{\mathrm{High}}$)")
    ax.set_title("(a) Budget Share Composition (7B vs 27B)", pad=22)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=5, fontsize=6.3, frameon=False, columnspacing=0.6, handletextpad=0.3)

    ax2 = axes[1]
    ms = summ[(summ.arch == "multi") & ~((summ.topology == "mas_hier") & (summ.budget == 1000))].copy()
    _sp = cor_acc_spearman(summ)
    _low = [v["by_tier"]["low"]["rho"] for v in _sp.values()]
    low_lo, low_hi = min(_low), max(_low)
    tcols = {"low": "#1f77b4", "med": "#d95f02", "high": "#1b9e77"}
    mstyles = {
        "llama3.2:latest": ("^", "Llama-3B"),
        "qwen2.5-coder:7b-instruct-q4_K_M": ("o", "Qwen-7B"),
        "Qwen3.8-27B-AWQ-INT4": ("s", "Qwen-27B"),
    }
    for tr in ["low", "med", "high"]:
        d = ms[ms.tier == tr]
        for mkey, (sh, _) in mstyles.items():
            dm = d[d.model == mkey]
            ax2.scatter(dm.cor, dm.acc, color=tcols[tr], marker=sh, s=22, alpha=0.80)
        if len(d) >= 3:
            slope, intercept = np.polyfit(d.cor, d.acc, 1)
            xs = np.linspace(d.cor.min(), d.cor.max(), 20)
            ax2.plot(xs, slope * xs + intercept, color=tcols[tr], linewidth=1.35)
    ax2.set_ylim(0.15, 1.0)
    ax2.set_xlabel(r"Coordination Overhead Ratio ($\mathrm{COR} = T_{\mathrm{coord}}/T_{\mathrm{total}}$)")
    ax2.set_ylabel("Cell Accuracy")
    ax2.set_title(r"(b) Non-Starved MAS COR vs. Accuracy (All 3 Models)", pad=22)
    ax2.grid(True, linestyle=":", alpha=0.55)
    leg_elems = [
        plt.Line2D([0], [0], color="#1f77b4", lw=1.5, label="Low ($D{=}0$)"),
        plt.Line2D([0], [0], color="#d95f02", lw=1.5, label="Med ($D{=}0.5$)"),
        plt.Line2D([0], [0], color="#1b9e77", lw=1.5, label="High ($D{=}1$)"),
        plt.Line2D([0], [0], marker="^", color="#444", ls="", ms=4.2, label="3B"),
        plt.Line2D([0], [0], marker="o", color="#444", ls="", ms=4.2, label="7B"),
        plt.Line2D([0], [0], marker="s", color="#444", ls="", ms=4.2, label="27B"),
    ]
    ax2.legend(handles=leg_elems, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=6, fontsize=5.9, frameon=False,
               columnspacing=0.7, handlelength=1.4, handletextpad=0.35)

    plt.tight_layout()
    save_fig(fig, "fig6_cor_decomposition")


def compute_robustness_drift_and_case_study(df3: pd.DataFrame, df_l_all: pd.DataFrame):
    rob_rows = []

    def rec(check, subset, term, res):
        ci = res.conf_int()
        rob_rows.append(dict(
            check=check, subset=subset, term=term,
            coef=float(res.params[term]), se=float(res.bse[term]),
            ci_lo=float(ci.loc[term, 0]), ci_hi=float(ci.loc[term, 1]),
            p=float(res.pvalues[term]), n_obs=int(res.nobs), r2=float(res.rsquared),
        ))

    # R1: Strictly consistent Starvation Sensitivity across all 4 scopes (3B, 7B, 27B, 3-Model Pooled)
    subsets = [
        ("Llama-3B", df3[df3.scale == "0_3B"]),
        ("Qwen-7B", df3[df3.scale == "1_7B"]),
        ("Qwen-27B", df3[df3.scale == "2_27B"]),
        ("Pooled-3M", df3),
    ]
    for name, sub in subsets:
        fe = " + C(scale)" if name == "Pooled-3M" else ""
        r_m1_full = ols_cluster("score ~ C(tier)*lb + multi + multi:D + multi:lb + multi:D:lb" + fe, sub)
        rec("R1_Full_M1", name, "multi:D", r_m1_full)

        # Consistent non-starved filter: starved == 0
        ns_stv0 = sub[sub.starved == 0].copy()
        r_m1_ns = ols_cluster("score ~ C(tier)*lb + multi + multi:D + multi:lb + multi:D:lb" + fe, ns_stv0)
        rec("R1_NoStv0_M1", name, "multi:D", r_m1_ns)

        # Strict structural filter: exclude all mas_hier@1k cells (consistent across M1 and M3)
        ns_mh1k = sub[~((sub.topology == "mas_hier") & (sub.budget == 1000))].copy()
        r_m1_mh = ols_cluster("score ~ C(tier)*lb + multi + multi:D + multi:lb + multi:D:lb" + fe, ns_mh1k)
        rec("R1_ExclMH1k_M1", name, "multi:D", r_m1_mh)

        mas_full = sub[sub.arch == "multi"]
        mas_stv0 = ns_stv0[ns_stv0.arch == "multi"]
        mas_mh1k = ns_mh1k[ns_mh1k.arch == "multi"]
        rec("R1_Full_M3", name, "cor", ols_cluster("score ~ cor + C(tier) + lb" + fe, mas_full))
        rec("R1_NoStv0_M3", name, "cor", ols_cluster("score ~ cor + C(tier) + lb" + fe, mas_stv0))
        rec("R1_ExclMH1k_M3", name, "cor", ols_cluster("score ~ cor + C(tier) + lb" + fe, mas_mh1k))

    # R2: Rank-full 3-Scale Two-Boundary Capability-Gating M5 (interacts ALL Eq.5 terms with C(scale))
    # Sensitivity of M5 to the starvation filter (same filters as R1) and to dropping B=1k entirely.
    m5_formula = "score ~ C(tier)*lb*C(scale) + (multi + multi:D + multi:lb + multi:D:lb)*C(scale)"
    m5_specs = [
        ("R2_Cap3Scale_M5", "Pooled-3M (10,800)", df3),
        ("R2_M5_NoStv0", "Pooled-3M (starved==0)", df3[df3.starved == 0]),
        ("R2_M5_B2kPlus", "Pooled-3M (B>=2k)", df3[df3.budget >= 2000]),
    ]
    for chk, sub_name, sub_df in m5_specs[1:]:
        r_s = ols_cluster(m5_formula, sub_df)
        for term in ["multi:D", "multi:D:C(scale)[T.1_7B]", "multi:D:C(scale)[T.2_27B]"]:
            rec(chk, sub_name, term, r_s)
    r_m5 = ols_cluster(m5_formula, df3)
    for term in [
        "multi",
        "multi:D",
        "multi:C(scale)[T.1_7B]",
        "multi:C(scale)[T.2_27B]",
        "multi:D:C(scale)[T.1_7B]",
        "multi:D:C(scale)[T.2_27B]",
        "multi:D:lb:C(scale)[T.1_7B]",
        "multi:D:lb:C(scale)[T.2_27B]",
    ]:
        rec("R2_Cap3Scale_M5", "Pooled-3M (10,800)", term, r_m5)

    # R3: Exact 150 Task Fixed Effects (C(task_id) + C(tier):lb -- NO collinear C(tier) main effect)
    for name, sub in subsets:
        fe = " + C(scale)" if name == "Pooled-3M" else ""
        r_fe = ols_cluster("score ~ C(task_id) + C(tier):lb + multi + multi:D + multi:lb + multi:D:lb" + fe, sub)
        rec("R3_TaskFE_M1", name, "multi:D", r_fe)

    rob_df = pd.DataFrame(rob_rows)

    # R4: D_Low sub-tier split (GSM8K vs HotpotQA across 3 models)
    low_sub = df3[df3.tier == "low"].groupby(["model", "scale", "kind", "arch", "budget"], as_index=False).agg(
        acc=("score", "mean"), n=("score", "size"), cor=("cor", "mean")
    )

    # R5: Repeat-Trial Stochastic Stability on Llama3.2-3B Trial-0 vs Trial-1 (620 paired entries)
    t1_keys = set(zip(df_l_all[df_l_all.trial == 1]["task_id"], df_l_all[df_l_all.trial == 1]["topology"], df_l_all[df_l_all.trial == 1]["budget"]))
    t0_sub = df_l_all[(df_l_all.trial == 0) & df_l_all.apply(lambda r: (r["task_id"], r["topology"], r["budget"]) in t1_keys, axis=1)].copy()
    t1_sub = df_l_all[df_l_all.trial == 1].copy()
    both = pd.concat([t0_sub, t1_sub], ignore_index=True)
    pair_sd = both.groupby(["task_id", "topology", "budget"], as_index=False).agg(
        sd=("score", "std"), n=("score", "size")
    )
    pair_sd = pair_sd[pair_sd.n == 2]
    t0_t1_summary = (
        both.groupby(["topology"], as_index=False)
        .agg(acc_t0=("score", lambda s: s[both.loc[s.index, "trial"] == 0].mean()),
             acc_t1=("score", lambda s: s[both.loc[s.index, "trial"] == 1].mean()),
             n_pairs=("score", lambda s: len(s) // 2))
    )
    sd_by_topo = pair_sd.groupby("topology", as_index=False)["sd"].mean().rename(columns={"sd": "mean_trial_sd"})
    t0_t1_summary = t0_t1_summary.merge(sd_by_topo, on="topology", how="left")
    pearson_r, pearson_p = stats.pearsonr(
        t0_sub.sort_values(["task_id", "topology", "budget"])["score"].values,
        t1_sub.sort_values(["task_id", "topology", "budget"])["score"].values,
    )

    # Drift & Fallback Telemetry across MAS non-starved B >= 2000
    mas_d = df3[(df3.arch == "multi") & (df3.budget >= 2000)].copy()
    mas_d["assign_fb"] = mas_d["extra"].apply(lambda e: float(bool(e.get("assign_fallback"))) if isinstance(e, dict) else 0.0)
    mas_d["agg_fb"] = mas_d["extra"].apply(lambda e: float(e.get("agg_fallback") is not None) if isinstance(e, dict) else 0.0)
    drift_df = mas_d.groupby(["model", "scale", "tier", "topology", "budget"], as_index=False).agg(
        acc=("score", "mean"),
        cor=("cor", "mean"),
        drift_mean=("drift", "mean"),
        drift_n=("drift", lambda s: int(s.notna().sum())),
        assign_fb_rate=("assign_fb", "mean"),
        agg_fb_rate=("agg_fb", "mean"),
    )

    # Case study: Enterprise 150-task simulation across ALL 3 scales (Two-Boundary Routing Law)
    # Gate: 3B -> Always Single (CoT uniform baseline + CoT/Reflect hybrid); 7B -> BoN/MAS-Hier; 27B -> Single-CoT (saturated)
    cs_rows = []
    for mkey, mlabel, scale_tag, _ in MODELS:
        dm = df3[df3.model == mkey]
        for B in [4000, 8000]:
            db = dm[dm.budget == B]
            policies = [
                ("Always Single-CoT", {"low": "single_cot", "med": "single_cot", "high": "single_cot"}),
                ("Always Single-Reflect", {"low": "single_reflect", "med": "single_reflect", "high": "single_reflect"}),
                ("Always Single-BoN", {"low": "single_bon", "med": "single_bon", "high": "single_bon"}),
                ("Always MAS-Hier", {"low": "mas_hier", "med": "mas_hier", "high": "mas_hier"}),
                ("Always MAS-Debate", {"low": "mas_debate", "med": "mas_debate", "high": "mas_debate"}),
            ]
            if scale_tag == "0_3B":
                policies.append(("Two-Boundary Router (3B: Single-CoT/Refl)", {"low": "single_cot", "med": "single_cot", "high": "single_reflect"}))
            elif scale_tag == "1_7B":
                policies.append(("Two-Boundary Router (7B: BoN + Hier)", {"low": "single_bon", "med": "single_bon", "high": "mas_hier"}))
            else:
                policies.append(("Two-Boundary Router (27B: Single-CoT)", {"low": "single_cot", "med": "single_cot", "high": "single_cot"}))

            for p_name, p_map in policies:
                sel = pd.concat([db[(db.tier == t) & (db.topology == topo)] for t, topo in p_map.items()])
                cs_rows.append(dict(
                    model=mlabel, scale=scale_tag, budget=B, policy=p_name,
                    accuracy=float(sel.score.mean()),
                    mean_tokens=float(sel.total.mean()),
                    mean_coord_tokens=float(sel.t_coord.mean()),
                    mean_wall_s=float(sel.wall_s.mean()),
                ))
    cs_df = pd.DataFrame(cs_rows)
    return rob_df, low_sub, drift_df, t0_t1_summary, (float(pearson_r), float(pearson_p), len(pair_sd)), cs_df


def make_fig7_robustness(rob_df: pd.DataFrame, low_sub: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.5), gridspec_kw={"wspace": 0.28})

    ax = axes[0]
    plot_items = [
        ("Pooled-3M M1 multi:D (Full, N=10.8k)", "R1_Full_M1", "Pooled-3M", "multi:D", "#1f77b4"),
        ("Pooled-3M M1 multi:D (NoStv, N=10.5k)", "R1_NoStv0_M1", "Pooled-3M", "multi:D", "#1f77b4"),
        ("Pooled-3M M1 multi:D (Task FE)", "R3_TaskFE_M1", "Pooled-3M", "multi:D", "#2171b5"),
        ("M5 Cap. Gate: 7B vs 3B (multi:D:7B)", "R2_Cap3Scale_M5", "Pooled-3M (10,800)", "multi:D:C(scale)[T.1_7B]", "#1b9e77"),
        ("M5 Cap. Gate: 27B vs 3B (multi:D:27B)", "R2_Cap3Scale_M5", "Pooled-3M (10,800)", "multi:D:C(scale)[T.2_27B]", "#7570b3"),
        ("M5 27B vs 3B (starved==0)", "R2_M5_NoStv0", "Pooled-3M (starved==0)", "multi:D:C(scale)[T.2_27B]", "#7570b3"),
        ("27B M1 multi:D (NoStv, N=3,483)", "R1_NoStv0_M1", "Qwen-27B", "multi:D", "#006d2c"),
        ("3B M3 COR (Full)", "R1_Full_M3", "Llama-3B", "cor", "#d95f02"),
        ("3B M3 COR (NoStv, N=1,695)", "R1_NoStv0_M3", "Llama-3B", "cor", "#e7298a"),
    ]
    y = np.arange(len(plot_items))
    ax.axvline(0.0, color="#111111", lw=1.0)
    for i, (lbl, chk, sub, term, col) in enumerate(plot_items):
        r = rob_df[(rob_df.check == chk) & (rob_df.subset == sub) & (rob_df.term == term)].iloc[0]
        ax.errorbar(r.coef, i, xerr=[[r.coef - r.ci_lo], [r.ci_hi - r.coef]],
                    fmt="o", color=col, markersize=4.4, capsize=2.4, elinewidth=1.2)
    ax.set_yticks(y)
    ax.set_yticklabels([p[0] for p in plot_items], fontsize=6.7)
    ax.invert_yaxis()
    ax.set_xlabel("OLS Estimate & 95% Task-Clustered CI")
    ax.set_title("(a) Coefficient Stability Across Specifications")
    ax.grid(True, linestyle=":", alpha=0.55)

    ax2 = axes[1]
    xs = np.arange(4)
    q7_low = low_sub[low_sub.scale == "1_7B"]
    q27_low = low_sub[low_sub.scale == "2_27B"]
    styles = [
        (q7_low, "gsm8k", "single", "#1b9e77", "--", "^", "7B GSM8K (Single)"),
        (q7_low, "gsm8k", "multi", "#d95f02", "--", "D", "7B GSM8K (MAS)"),
        (q7_low, "hotpot", "single", "#2171b5", "--", "s", "7B HotpotQA (Single)"),
        (q7_low, "hotpot", "multi", "#7570b3", "--", "o", "7B HotpotQA (MAS)"),
        (q27_low, "gsm8k", "single", "#005a32", "-", "^", "27B GSM8K (Single)"),
        (q27_low, "gsm8k", "multi", "#a63603", "-", "D", "27B GSM8K (MAS)"),
        (q27_low, "hotpot", "single", "#08519c", "-", "s", "27B HotpotQA (Single)"),
        (q27_low, "hotpot", "multi", "#54278f", "-", "o", "27B HotpotQA (MAS)"),
    ]
    for src, kind, arch, col, ls, mk, lbl in styles:
        d = src[(src.kind == kind) & (src.arch == arch)].sort_values("budget")
        ax2.plot(xs, d.acc, linestyle=ls, color=col, marker=mk, linewidth=1.35, markersize=4.0, label=lbl)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(["1k", "2k", "4k", "8k"])
    ax2.set_ylim(0.10, 1.01)
    ax2.set_xlabel("Token Budget $B$")
    ax2.set_ylabel("Mean Accuracy")
    ax2.set_title(r"(b) $\mathcal{D}_{\mathrm{Low}}$ by Source: 7B vs 27B")
    ax2.grid(True, linestyle=":", alpha=0.55)
    ax2.legend(loc="lower right", fontsize=5.9, ncol=2, frameon=True, framealpha=0.95, columnspacing=0.8, handlelength=2.2)

    save_fig(fig, "fig7_robustness")


def make_fig8_case_study(cs_df: pd.DataFrame):
    fig = plt.figure(figsize=(9.5, 3.8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 1.06], wspace=0.20)

    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    draw_box(ax, 0.02, 0.74, 0.39, 0.21, "Incoming Enterprise Task", "Classify (D, B, Model Cap.)", fc="#eef5fc", ec="#1f77b4", fontsize=6.3)
    draw_box(ax, 0.02, 0.40, 0.39, 0.24, "Gate 1: Mid-Cap Window?\n(7B <= Cap < 27B)", "3B Deficient | 27B Saturated", fc="#fff7ed", ec="#d95f02", fontsize=6.2)
    draw_box(ax, 0.02, 0.05, 0.39, 0.25, "Regime != Window:\nSingle-Agent Fast Path", "3B CoT/Refl: 71.02% (904 tok)\n27B Single-CoT: 88.75% (1,110 tok)", fc="#f4f6f8", ec="#2c3e50", fontsize=6.0)

    draw_box(ax, 0.56, 0.56, 0.42, 0.36, "Gate 2 (7B): D=High & B>=4k?", "YES -> MAS-Hier (5 Workers)\n76.8% (2,017 tok) vs BoN 70.8%\nNO -> Single-BoN (79.53% overall)", fc="#edf8f3", ec="#1b9e77", fontsize=6.0)
    draw_box(ax, 0.56, 0.05, 0.42, 0.40, "27B Saturation: Skip MAS", "27B Single-CoT hits 90.0% on High;\nMAS Debate@8k = 88.80% (4,530 tok)\nvs Single-CoT@4k = 88.75% (1,110 tok)\n(-75.5% tokens at parity!)", fc="#f2eff9", ec="#7570b3", fontsize=5.9)

    arrow(ax, 0.215, 0.73, 0.215, 0.655)
    arrow(ax, 0.425, 0.55, 0.545, 0.72, "7B Window", color="#1b9e77", lx_off=-0.01, ly_off=0.065)
    arrow(ax, 0.215, 0.39, 0.215, 0.315, "3B / 27B", color="#2c3e50", lx_off=0.085, ly_off=0.0)
    arrow(ax, 0.425, 0.17, 0.545, 0.23, "27B Save", ls="--", color="#7570b3", lx_off=0.0, ly_off=0.065)
    ax.set_title("(a) Two-Boundary Operational Routing Law")

    ax2 = fig.add_subplot(gs[1])
    sub7 = cs_df[(cs_df.scale == "1_7B") & (cs_df.budget == 4000)]
    sub27 = cs_df[(cs_df.scale == "2_27B") & (cs_df.budget == 4000)]

    style_map = {
        "Always Single-CoT": ("#1f77b4", "o"),
        "Always Single-Reflect": ("#e66101", "s"),
        "Always Single-BoN": ("#377eb8", "^"),
        "Always MAS-Hier": ("#7570b3", "v"),
        "Always MAS-Debate": ("#e7298a", "P"),
    }
    for r in sub7.itertuples():
        if "Router" in r.policy:
            ax2.scatter(r.mean_tokens, r.accuracy * 100, color="#1b9e77", marker="*", s=140, zorder=5, label="7B Gated Router")
            ax2.text(r.mean_tokens - 90, r.accuracy * 100 + 1.0, f"7B Router\n{r.accuracy*100:.2f}%", fontsize=6.1, fontweight="bold", color="#1b5e20", ha="center")
        else:
            col, mk = style_map[r.policy]
            ax2.scatter(r.mean_tokens, r.accuracy * 100, color=col, marker=mk, s=46, alpha=0.85, zorder=4)
            dx, dy = (65, -1.7) if "BoN" in r.policy else (65, 0.3)
            if "Debate" in r.policy:
                dx, dy = (-390, -2.0)
            elif "Hier" in r.policy:
                dx, dy = (-20, -2.0)
            ax2.text(r.mean_tokens + dx, r.accuracy * 100 + dy, f"7B:{r.accuracy*100:.2f}%", fontsize=5.8, color="#333333")

    for r in sub27.itertuples():
        if "Router" in r.policy:
            continue
        col, mk = style_map[r.policy]
        lab = r.policy if r.policy != "Always Single-CoT" else "Always Single-CoT (27B Router)"
        sz = 125 if r.policy == "Always Single-CoT" else 48
        edge = "#111111" if r.policy == "Always Single-CoT" else "none"
        ax2.scatter(r.mean_tokens, r.accuracy * 100, color=col, marker=mk, s=sz, edgecolors=edge, linewidths=1.1, zorder=5, label=lab)
        if r.policy == "Always Single-CoT":
            ax2.text(r.mean_tokens + 95, r.accuracy * 100 + 0.5, f"27B Router/CoT\n{r.accuracy*100:.2f}%", fontsize=6.1, fontweight="bold", color="#0f2c59")
        elif r.policy == "Always Single-Reflect":
            ax2.text(r.mean_tokens - 160, r.accuracy * 100 + 0.9, f"27B:Refl {r.accuracy*100:.2f}%", fontsize=5.8, color="#333333", ha="center")
        elif r.policy == "Always MAS-Debate":
            ax2.text(r.mean_tokens - 130, r.accuracy * 100 - 2.2, f"27B:Deb\n{r.accuracy*100:.2f}%", fontsize=5.8, color="#333333")
        elif r.policy == "Always MAS-Hier":
            ax2.text(r.mean_tokens + 65, r.accuracy * 100 + 0.4, f"27B:Hier {r.accuracy*100:.2f}%", fontsize=5.8, color="#333333")
        elif r.policy == "Always Single-BoN":
            ax2.text(r.mean_tokens - 80, r.accuracy * 100 + 0.9, f"27B:BoN\n{r.accuracy*100:.2f}%", fontsize=5.8, color="#333333")

    ax2.set_xlim(350, 3920)
    ax2.set_ylim(63.0, 93.2)
    ax2.set_xlabel("Mean Realized Tokens per Task ($B{=}4000$)")
    ax2.set_ylabel("Workload Accuracy (%) across 150 Tasks")
    ax2.set_title("(b) 150-Task Policy Trade-off (7B & 27B @ 4k)")
    ax2.grid(True, linestyle=":", alpha=0.55)
    ax2.legend(loc="lower left", fontsize=5.5, frameon=True, framealpha=0.95, ncol=2, columnspacing=0.6)
    save_fig(fig, "fig8_case_study")


def main():
    print("Loading datasets across all 3 model scales...")
    dl_t0 = load_jsonl_dedup(LLAMA_T0_JSONL)
    dl_all = load_jsonl_dedup(LLAMA_ALL_JSONL)
    dq7 = load_jsonl_dedup(QWEN7_JSONL)
    dq27 = load_jsonl_dedup(QWEN27_JSONL)

    for lbl, d in [("Llama-3B T0", dl_t0), ("Qwen-7B", dq7), ("Qwen-27B", dq27)]:
        assert len(d) == 3600 and d["error"].isna().all(), f"{lbl} bad state: len={len(d)}"
    t1_l = dl_all[dl_all.trial == 1]
    assert dl_all["error"].isna().all()

    df3 = pd.concat([dl_t0, dq7, dq27], ignore_index=True)
    df3["multi"] = (df3["arch"] == "multi").astype(float)
    df3["lb"] = np.log2(df3["budget"] / 1000.0)
    scale_map = {m: tag for m, _, tag, _ in MODELS}
    df3["scale"] = df3["model"].map(scale_map)

    summ = pd.read_csv(COMB_TABLES / "summary.csv")
    cf = pd.read_csv(COMB_TABLES / "crossfit.csv")
    reg_comb = pd.read_csv(COMB_TABLES / "regression.csv")
    reg_3b = pd.read_csv(LLAMA_TABLES / "regression.csv")
    reg_7b = pd.read_csv(QWEN7_TABLES / "regression.csv")
    reg_27b = pd.read_csv(QWEN27_TABLES / "regression.csv")
    reg_3b["scope"] = "llama3.2:3b"
    reg_7b["scope"] = "qwen2.5-coder:7b"
    reg_27b["scope"] = "qwen3.8:27b"
    reg_comb["scope"] = "pooled_3models"
    reg_all = pd.concat([reg_3b, reg_7b, reg_27b, reg_comb], ignore_index=True)

    rob_df, low_sub, drift_df, t0_t1_summary, t0_t1_corr, cs_df = compute_robustness_drift_and_case_study(df3, dl_all)

    # Export reproducible CSV datasets
    summ.to_csv(DATA_DIR / "tables_summary.csv", index=False)
    cf.to_csv(DATA_DIR / "tables_crossfit.csv", index=False)
    reg_all.to_csv(DATA_DIR / "tables_regressions.csv", index=False)
    rob_df.to_csv(DATA_DIR / "tables_robustness.csv", index=False)
    low_sub.to_csv(DATA_DIR / "tables_low_split.csv", index=False)
    drift_df.to_csv(DATA_DIR / "tables_drift.csv", index=False)
    t0_t1_summary.to_csv(DATA_DIR / "tables_trial_sensitivity.csv", index=False)
    cs_df.to_csv(DATA_DIR / "tables_case_study.csv", index=False)

    meta_bench = json.loads((ROOT / "benchmarks/eqbench_v1.jsonl.meta.json").read_text())
    hyp_comb = json.loads((ROOT / "results/combined_analysis_3models/hypotheses.json").read_text())
    hyp_3b = json.loads((ROOT / "results/llama3.2_eqbench/analysis_trial0/hypotheses.json").read_text())
    hyp_7b = json.loads((ROOT / "results/qwen2.5-coder_eqbench/analysis/hypotheses.json").read_text())
    hyp_27b = json.loads((ROOT / "results/qwen3.8-27b_eqbench/analysis/hypotheses.json").read_text())

    numbers = {
        "counts": {
            "llama_trial0_rows": int(len(dl_t0)),
            "qwen7_rows": int(len(dq7)),
            "qwen27_rows": int(len(dq27)),
            "pooled_trial0_rows": int(len(df3)),
            "llama_trial1_rows": int(len(t1_l)),
            "total_evaluated_rows": int(len(df3) + len(t1_l)),
            "llama_max_util": float(dl_t0["utilization"].max()),
            "qwen7_max_util": float(dq7["utilization"].max()),
            "qwen27_max_util": float(dq27["utilization"].max()),
            "total_usd": float(df3["cost_usd"].sum() + t1_l["cost_usd"].sum()),
        },
        "benchmark": meta_bench,
        "hypotheses_single": {
            "llama3.2:latest": hyp_3b["llama3.2:latest"],
            "qwen2.5-coder:7b": hyp_7b["qwen2.5-coder:7b-instruct-q4_K_M"],
            "qwen3.8:27b": hyp_27b["Qwen3.8-27B-AWQ-INT4"],
        },
        "hypotheses_combined_3models": hyp_comb,
        "trial0_vs_trial1_llama": {
            "n_paired_entries": t0_t1_corr[2],
            "pearson_r": t0_t1_corr[0],
            "pearson_p": t0_t1_corr[1],
            "by_topology": t0_t1_summary.to_dict(orient="records"),
        },
        "case_study": cs_df.to_dict(orient="records"),
        "robustness": rob_df.to_dict(orient="records"),
        "cor_acc_spearman_nonstarved_cells": cor_acc_spearman(summ),
    }
    (DATA_DIR / "paper_numbers.json").write_text(json.dumps(numbers, indent=2))

    print("Generating 8 vector PDF + 400 DPI PNG figures...")
    make_fig1_conceptual()
    make_fig2_flowchart()
    make_fig3_pareto(summ)
    make_fig4_inversion(cf)
    # Fig. 5 is drawn by the standalone script (single source of truth).
    import subprocess, sys
    subprocess.run([sys.executable, str(OUT_DIR / "make_fig5_heatmap.py")], check=True)
    make_fig6_cor(summ)
    make_fig7_robustness(rob_df, low_sub)
    make_fig8_case_study(cs_df)

    print("\n=== AUDIT & 3-MODEL DATASET TOTALS ===")
    print(json.dumps(numbers["counts"], indent=2))
    print("\n=== ROBUSTNESS & 3-SCALE CAPABILITY GATE (R1-R3, M5) ===")
    print(rob_df.to_string(index=False))
    print("\n=== ENTERPRISE CASE STUDY (3 SCALES @ 4K/8K) ===")
    print(cs_df.to_string(index=False))
    print(f"\nAll 3-model tables & figures written to {OUT_DIR}")


if __name__ == "__main__":
    main()
