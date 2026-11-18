"""python -m src.analyze results/run1.jsonl -> summary.csv, tests.csv, publication-grade PNG figures"""
import sys, os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Publication styling
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "legend.fontsize": 8,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

TOPO_STYLE = {
    "single_cot":     {"label": "Single: CoT",        "color": "#1b9e77", "ls": "-",  "marker": "o"},
    "single_reflect": {"label": "Single: Reflect",    "color": "#386cb0", "ls": "-",  "marker": "s"},
    "single_bon":     {"label": "Single: Best-of-N",  "color": "#7570b3", "ls": "-",  "marker": "^"},
    "mas_seq":        {"label": "MAS: Sequential",    "color": "#d95f02", "ls": "--", "marker": "D"},
    "mas_hier":       {"label": "MAS: Hierarchical",  "color": "#e7298a", "ls": "--", "marker": "v"},
    "mas_debate":     {"label": "MAS: Debate",        "color": "#e6ab02", "ls": "--", "marker": "P"},
}

TIER_META = {
    "low":  {"title": r"Low Decomposability ($\mathcal{D}_{\mathrm{Low}}$: GSM8K + HotpotQA)", "color": "#d95f02", "label": "Low (Sequential)"},
    "med":  {"title": r"Medium Decomposability ($\mathcal{D}_{\mathrm{Med}}$: Code Rubric)",   "color": "#386cb0", "label": "Medium (Multi-Criteria)"},
    "high": {"title": r"High Decomposability ($\mathcal{D}_{\mathrm{High}}$: Parallel FEVER)",  "color": "#1b9e77", "label": "High (Parallel)"},
}

TOPO_ORDER = ["single_cot", "single_reflect", "single_bon", "mas_seq", "mas_hier", "mas_debate"]


def _fmt_budget_axis(ax, budgets):
    ax.set_xscale("log", base=2)
    bs = sorted(set(budgets))
    ax.set_xticks(bs)
    ax.set_xticklabels([f"{b//1000}k" if b >= 1000 and b % 1000 == 0 else str(b) for b in bs])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())


def _plot_tier_panel(ax, d, budgets, title, show_ylabel=True):
    for topo in TOPO_ORDER:
        e = d[d["topology"] == topo].sort_values("budget")
        if e.empty:
            continue
        st = TOPO_STYLE[topo]
        yerr = e["sem"].fillna(0.0)
        ax.errorbar(
            e["budget"], e["acc"], yerr=yerr,
            label=st["label"], color=st["color"], linestyle=st["ls"], marker=st["marker"],
            linewidth=1.8, markersize=5.5, capsize=3, elinewidth=1.0, alpha=0.92
        )
    _fmt_budget_axis(ax, budgets)
    ax.set_ylim(-0.03, 1.05)
    ax.set_xlabel("Token Budget $B$")
    if show_ylabel:
        ax.set_ylabel("Task Accuracy")
    ax.set_title(title)
    ax.grid(True)


def main():
    path = sys.argv[1]
    outdir = os.path.dirname(path) or "."
    df = pd.read_json(path, lines=True)
    n_err = int(df["error"].notna().sum()) if "error" in df.columns else 0
    if n_err:
        print(f"[warn] Dropping {n_err} errored rows out of {len(df)} total rows")
    df = df[df["error"].isna()].copy()

    g = df.groupby(["tier", "arch", "topology", "budget"])
    summ = g.agg(
        acc=("score", "mean"),
        sem=("score", "sem"),
        std=("score", "std"),
        cor=("cor", "mean"),
        tokens=("total", "mean"),
        coord=("t_coord", "mean"),
        cost=("cost_usd", "mean"),
        latency=("latency_s", "mean"),
        drift=("drift", "mean"),
        n=("score", "count"),
    ).reset_index()
    summ.to_csv(f"{outdir}/summary.csv", index=False)
    print(summ.round(4).to_string(index=False))

    rows = []
    for (tier, B), d in df.groupby(["tier", "budget"]):
        inst = d.groupby(["task_id", "topology"])["score"].mean().unstack()
        singles = [c for c in inst.columns if c.startswith("single")]
        if not singles:
            continue
        best = inst[singles].mean().idxmax()
        for m in [c for c in inst.columns if c.startswith("mas")]:
            x = inst[[best, m]].dropna()
            diff = x[m] - x[best]
            try:
                p = float(stats.wilcoxon(diff).pvalue) if (diff != 0).any() else 1.0
            except Exception:
                p = np.nan
            rows.append(dict(
                tier=tier, budget=B, best_single=best, mas=m, n=len(x),
                acc_single=float(x[best].mean()), acc_mas=float(x[m].mean()),
                delta=float(diff.mean()), wilcoxon_p=p
            ))
    tests_df = pd.DataFrame(rows)
    tests_df.to_csv(f"{outdir}/tests.csv", index=False)
    if not tests_df.empty:
        print("\n=== Paired Wilcoxon Tests (Best Single vs MAS) ===")
        print(tests_df.round(4).to_string(index=False))

    all_budgets = summ["budget"].unique().tolist()

    # 1. Per-tier Pareto figures
    for tier, d in summ.groupby("tier"):
        fig, ax = plt.subplots(figsize=(6.2, 4.2))
        meta = TIER_META.get(tier, {"title": f"Pareto Frontier: tier={tier}"})
        _plot_tier_panel(ax, d, all_budgets, meta["title"])
        ax.legend(frameon=True, facecolor="white", framealpha=0.9, loc="best", ncol=2)
        fig.tight_layout()
        fig.savefig(f"{outdir}/pareto_{tier}.png", dpi=300)
        plt.close(fig)

    # 2. Combined 1x3 conference Pareto figure
    present_tiers = [t for t in ["low", "med", "high"] if t in summ["tier"].values]
    if len(present_tiers) >= 2:
        fig, axes = plt.subplots(1, len(present_tiers), figsize=(4.8 * len(present_tiers), 4.0), sharey=True)
        if len(present_tiers) == 1:
            axes = [axes]
        for idx, tier in enumerate(present_tiers):
            d = summ[summ["tier"] == tier]
            _plot_tier_panel(axes[idx], d, all_budgets, TIER_META[tier]["title"], show_ylabel=(idx == 0))
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.02),
                   ncol=min(6, len(labels)), frameon=True, facecolor="white")
        fig.tight_layout(rect=[0, 0, 1, 0.90])
        fig.savefig(f"{outdir}/pareto_combined.png", dpi=300)
        plt.close(fig)

    # 3. COR vs Accuracy scatter + Spearman correlation
    m = summ[summ["arch"] == "multi"].copy()
    if len(m) > 2:
        fig, ax = plt.subplots(figsize=(5.8, 4.3))
        for tier in present_tiers:
            d = m[m["tier"] == tier]
            if d.empty:
                continue
            meta = TIER_META[tier]
            for topo in ["mas_seq", "mas_hier", "mas_debate"]:
                dt = d[d["topology"] == topo]
                if dt.empty:
                    continue
                ax.scatter(
                    dt["cor"], dt["acc"],
                    color=meta["color"], marker=TOPO_STYLE[topo]["marker"],
                    s=55, alpha=0.85, edgecolors="white", linewidth=0.6,
                    label=f"{meta['label']} ({topo.replace('mas_', '')})"
                )
        rho, pval = stats.spearmanr(m["cor"], m["acc"])
        if len(m) >= 3 and np.isfinite(rho):
            z = np.polyfit(m["cor"], m["acc"], 1)
            xs = np.linspace(max(0.0, m["cor"].min() - 0.03), min(1.0, m["cor"].max() + 0.03), 50)
            ax.plot(xs, np.polyval(z, xs), color="#333333", ls=":", lw=1.4,
                    label=rf"Trend (Spearman $\rho={rho:.2f}, p={pval:.3g}$)")
        ax.set_xlabel(r"Coordination Overhead Ratio ($\mathrm{COR} = T_{\mathrm{coord}} / B_{\mathrm{total}}$)")
        ax.set_ylabel("Task Accuracy")
        ax.set_title("Coordination Overhead vs. Task Accuracy")
        ax.set_ylim(-0.03, 1.05)
        ax.grid(True)
        ax.legend(fontsize=7.2, loc="best", frameon=True, facecolor="white", ncol=2)
        fig.tight_layout()
        fig.savefig(f"{outdir}/cor_vs_acc.png", dpi=300)
        plt.close(fig)
        print(f"\nOverall Spearman(COR, acc): rho={rho:.4f}, p={pval:.4g}")
        for tier, d in m.groupby("tier"):
            if len(d) > 3:
                r_t, p_t = stats.spearmanr(d["cor"], d["acc"])
                print(f"  Tier {tier}: Spearman(COR, acc) rho={r_t:.4f}, p={p_t:.4g}")

    # 4. Decomposability Inversion figure: Best MAS - Best Single delta
    if not tests_df.empty and len(present_tiers) >= 2:
        best_delta = tests_df.loc[tests_df.groupby(["tier", "budget"])["delta"].idxmax()].copy()
        fig, ax = plt.subplots(figsize=(6.4, 4.2))
        bs = sorted(best_delta["budget"].unique())
        x = np.arange(len(present_tiers))
        w = 0.72 / max(1, len(bs))
        colors = ["#a6bddb", "#74a9cf", "#2b8cbe", "#045a8d"]
        for bi, b in enumerate(bs):
            vals = []
            for tier in present_tiers:
                sub = best_delta[(best_delta["tier"] == tier) & (best_delta["budget"] == b)]
                vals.append(float(sub["delta"].iloc[0]) if not sub.empty else 0.0)
            offset = (bi - (len(bs) - 1) / 2.0) * w
            ax.bar(x + offset, vals, width=w * 0.92, label=f"B={b//1000}k" if b >= 1000 else f"B={b}",
                   color=colors[bi % len(colors)], edgecolor="#222222", linewidth=0.5)
        ax.axhline(0.0, color="black", linewidth=1.0, linestyle="-")
        all_vals = best_delta["delta"].tolist()
        lo = min(min(all_vals) - 0.06, -0.10) if all_vals else -0.10
        hi = max(max(all_vals) + 0.06, 0.10) if all_vals else 0.10
        ax.set_ylim(lo, hi)
        ax.set_xticks(x)
        ax.set_xticklabels([TIER_META[t]["label"] for t in present_tiers])
        ax.set_ylabel(r"$\Delta$ Accuracy (Best MAS $-$ Best Single)")
        ax.set_title("Decomposability Inversion Across Equal Compute Budgets")
        ax.grid(True, axis="y")
        ax.legend(title="Budget", frameon=True, facecolor="white")
        fig.tight_layout()
        fig.savefig(f"{outdir}/decomposability_inversion.png", dpi=300)
        plt.close(fig)


if __name__ == "__main__":
    main()
