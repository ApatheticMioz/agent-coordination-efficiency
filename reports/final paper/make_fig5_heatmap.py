#!/usr/bin/env python3
"""
Fig. 5 -- Cross-fitted MAS-vs-best-single-agent heatmaps (EqualCompute-Bench).

Reads the cross-fitted contrast table produced by the eqbench analysis pipeline
and draws a 3 (models) x 4 (contrasts) grid of tier x budget heatmaps.

Cell text  : cross-fitted Delta x 100 (percentage points), rounded to integers.
Solid box  : Holm-corrected p < .05 (per model, across the 12 tier x budget cells).
Dashed box : statistically equivalent, TOST +/-5 pp, p < .05 (and not significant).

Input  : results/combined_analysis_3models/tables/crossfit.csv
         (fallback: reports/final paper/data/tables_crossfit.csv)
Output : reports/final paper/figures/fig5_heatmap_deltas.{pdf,png}  (PNG at 400 DPI)

Usage  : python3 make_fig5_heatmap.py
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC_PRIMARY = ROOT / "results/combined_analysis_3models/tables/crossfit.csv"
SRC_FALLBACK = HERE / "data/tables_crossfit.csv"
FIG_DIR = HERE / "figures"
STEM = "fig5_heatmap_deltas"

MODELS = [
    ("llama3.2:latest", "Llama3.2-3B"),
    ("qwen2.5-coder:7b-instruct-q4_K_M", "Qwen2.5-Coder-7B"),
    ("Qwen3.8-27B-AWQ-INT4", "Qwen3.8-27B-AWQ"),
]
CONTRASTS = [("best_mas", "Best MAS"), ("mas_seq", "Sequential"),
             ("mas_hier", "Hierarchical"), ("mas_debate", "Debate")]
TIERS = [("low", "Low"), ("med", "Med"), ("high", "High")]
BUDGETS = [(1000, "1k"), (2000, "2k"), (4000, "4k"), (8000, "8k")]
ALPHA = 0.05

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
    "legend.fontsize": 7.6,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load() -> pd.DataFrame:
    src = SRC_PRIMARY if SRC_PRIMARY.exists() else SRC_FALLBACK
    cf = pd.read_csv(src)
    print(f"[fig5] source: {src}")
    return cf


def validate(cf: pd.DataFrame) -> None:
    """Fail loudly if the table is incomplete or inconsistent."""
    needed = {"model", "tier", "budget", "contrast", "delta", "p_holm", "p_tost"}
    missing = needed - set(cf.columns)
    assert not missing, f"missing columns: {missing}"
    for mkey, _ in MODELS:
        for ckey, _ in CONTRASTS:
            for tkey, _ in TIERS:
                for b, _ in BUDGETS:
                    rows = cf[(cf.model == mkey) & (cf.contrast == ckey) & (cf.tier == tkey) & (cf.budget == b)]
                    tag = f"{mkey}/{ckey}/{tkey}/{b}"
                    assert len(rows) == 1, f"{tag}: expected 1 row, found {len(rows)}"
                    r = rows.iloc[0]
                    assert np.isfinite(r.delta), f"{tag}: delta is NaN"
                    assert -1.0 <= r.delta <= 1.0, f"{tag}: delta out of range"
                    assert np.isfinite(r.p_holm) and 0 <= r.p_holm <= 1, f"{tag}: bad p_holm"
                    assert np.isfinite(r.p_tost) and 0 <= r.p_tost <= 1, f"{tag}: bad p_tost"
    print(f"[fig5] validated {len(MODELS) * len(CONTRASTS) * len(TIERS) * len(BUDGETS)} cells")


def fmt(v_pp: float) -> str:
    """Integer pp label with explicit sign; never prints '-0' or '+0'."""
    r = int(round(v_pp))
    return "0" if r == 0 else f"{r:+d}"


def main() -> None:
    cf = load()
    validate(cf)

    # Symmetric colour range covering every cell (no clipping), rounded up to 10 pp.
    vmax = math.ceil(cf[cf.contrast.isin([c for c, _ in CONTRASTS])].delta.abs().max() * 100 / 10) * 10
    cmap = plt.get_cmap("RdBu")

    fig, axes = plt.subplots(3, 4, figsize=(7.6, 5.6), sharex=True, sharey=True)
    n_sig = n_eq = 0
    im = None
    for r, (mkey, mname) in enumerate(MODELS):
        for c, (ckey, cname) in enumerate(CONTRASTS):
            ax = axes[r, c]
            sub = cf[(cf.model == mkey) & (cf.contrast == ckey)]
            mat = np.zeros((len(TIERS), len(BUDGETS)))
            for i, (tkey, _) in enumerate(TIERS):
                for j, (b, _) in enumerate(BUDGETS):
                    row = sub[(sub.tier == tkey) & (sub.budget == b)].iloc[0]
                    mat[i, j] = row.delta * 100
                    sig = row.p_holm < ALPHA
                    eq = (not sig) and row.p_tost < ALPHA
                    n_sig += sig
                    n_eq += eq
                    if sig:
                        ax.add_patch(Rectangle((j - 0.45, i - 0.43), 0.90, 0.86, fill=False,
                                               ec="black", lw=1.5, zorder=3))
                    elif eq:
                        ax.add_patch(Rectangle((j - 0.45, i - 0.43), 0.90, 0.86, fill=False,
                                               ec="#4d4d4d", lw=1.0, ls=(0, (2.2, 1.6)), zorder=3))
            im = ax.imshow(mat, cmap=cmap, vmin=-vmax, vmax=vmax, aspect="auto", zorder=1)
            for i in range(len(TIERS)):
                for j in range(len(BUDGETS)):
                    col = "white" if abs(mat[i, j]) > 0.55 * vmax else "#111111"
                    ax.text(j, i, fmt(mat[i, j]), ha="center", va="center",
                            fontsize=7.6, color=col, fontweight="bold", zorder=4)

            ax.set_xticks(range(len(BUDGETS)))
            ax.set_xticklabels([lab for _, lab in BUDGETS])
            ax.set_yticks(range(len(TIERS)))
            ax.set_yticklabels([lab for _, lab in TIERS])
            ax.tick_params(length=2.5)
            for s in ax.spines.values():
                s.set_visible(True)
                s.set_linewidth(0.6)
            if r == 0:
                ax.set_title(cname)
            if c == 0:
                ax.set_ylabel(f"{mname}\nTier")
            if r == len(MODELS) - 1:
                ax.set_xlabel("Budget $B$")

    fig.subplots_adjust(left=0.10, right=0.89, top=0.94, bottom=0.15, wspace=0.10, hspace=0.12)
    cbar_ax = fig.add_axes([0.905, 0.15, 0.015, 0.79])
    cb = fig.colorbar(im, cax=cbar_ax)
    cb.set_label(r"$\Delta$ vs. best single agent (pp)")

    handles = [
        Patch(facecolor="none", edgecolor="black", linewidth=1.5,
              label=r"MAS $\neq$ best single (Holm $p<.05$)"),
        Patch(facecolor="none", edgecolor="#4d4d4d", linewidth=1.0, linestyle=(0, (2.2, 1.6)),
              label=r"Equivalent (TOST $\pm5$ pp, $p<.05$)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, 0.0))

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{STEM}.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{STEM}.png", dpi=400, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig5] colour range +/-{vmax} pp; significant cells={n_sig}, equivalent cells={n_eq}")
    print(f"[fig5] wrote {FIG_DIR / (STEM + '.pdf')} and .png (400 DPI)")


if __name__ == "__main__":
    main()
