"""Publication figures (vector PDF + 300-dpi PNG). Colour-blind-validated categorical palette;
identity is never colour-alone (single = solid line, MAS = dashed, distinct markers, legends)."""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from scipy import stats  # noqa: E402

from .analysis import MASES, SINGLES, TIER_LABEL, TIER_SHORT, TOPO_LABEL, TOPO_ORDER, stars  # noqa: E402
from .config import TIER_D, TIERS  # noqa: E402

INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#d9d8d4", "#ffffff"
# validated categorical order (adjacent CVD dE >= 9.1, normal-vision dE >= 19.6)
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
STYLE = {t: {"color": CAT[i], "ls": "-" if t in SINGLES else "--", "marker": m}
         for i, (t, m) in enumerate(zip(TOPO_ORDER, ["o", "s", "^", "D", "v", "P"]))}
TIER_COLOR = {"low": CAT[0], "med": CAT[1], "high": CAT[2]}
TOKEN_COLORS = {"t_input": "#2a78d6", "t_reasoning": "#1baf7a", "t_coord": "#eb6834", "t_output": "#6250d6",
                "unused": "#e4e3df"}
DIVERGING = LinearSegmentedColormap.from_list("eq_div", ["#c2491c", "#eb6834", "#e8e7e4", "#2a78d6", "#1a4f99"])

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 9, "axes.titlesize": 9.5, "axes.titleweight": "bold",
    "axes.labelsize": 9, "legend.fontsize": 7.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "grid.linestyle": "-", "axes.axisbelow": True, "pdf.fonttype": 42, "ps.fonttype": 42,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
})


def _save(fig, outdir, name, formats):
    for fmt in formats:
        fig.savefig(os.path.join(outdir, f"{name}.{fmt}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def _budget_axis(ax, budgets):
    ax.set_xscale("log", base=2)
    bs = sorted(set(int(b) for b in budgets))
    ax.set_xticks(bs)
    ax.set_xticklabels([f"{b // 1000}k" if b % 1000 == 0 else str(b) for b in bs])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.xaxis.set_minor_locator(plt.NullLocator())


def _tiers(df):
    return [t for t in TIERS if t in set(df.tier)]


def _topos(df):
    s = set(df.topology.astype(str))
    return [t for t in TOPO_ORDER if t in s]


def fig_pareto_budget(summ, outdir, formats, tag):
    tiers = _tiers(summ)
    fig, axes = plt.subplots(1, len(tiers), figsize=(3.3 * len(tiers), 2.9), sharey=True, squeeze=False)
    for ax, tier in zip(axes[0], tiers):
        d = summ[summ.tier == tier]
        for topo in _topos(d):
            e = d[d.topology.astype(str) == topo].sort_values("budget")
            st = STYLE[topo]
            yerr = np.vstack([e.acc - e.acc_lo, e.acc_hi - e.acc]).clip(0)
            ax.errorbar(e.budget, e.acc, yerr=yerr, color=st["color"], ls=st["ls"], marker=st["marker"], lw=1.6,
                        ms=5, capsize=2.5, elinewidth=0.9, mec=SURFACE, mew=0.6, label=TOPO_LABEL[topo])
        _budget_axis(ax, summ.budget)
        ax.set_title(TIER_LABEL[tier])
        ax.set_xlabel("Token budget $B$")
        ax.set_ylim(-0.02, 1.02)
    axes[0][0].set_ylabel("Accuracy (95% CI)")
    h, l = axes[0][0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=6, frameon=False, handlelength=2.6)
    fig.tight_layout()
    _save(fig, outdir, f"fig1_pareto_budget{tag}", formats)


def fig_inversion(cf, outdir, formats, tag):
    c = cf[cf.contrast == "best_mas"]
    if c.empty or c.tier.nunique() < 2:
        return
    budgets = sorted(c.budget.unique())
    ramp = plt.get_cmap("Blues")(np.linspace(0.45, 0.95, len(budgets)))
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    tiers = _tiers(c)
    xs = np.array([TIER_D[t] for t in tiers])
    w = 0.035
    for i, (b, col) in enumerate(zip(budgets, ramp)):
        e = c[c.budget == b].set_index("tier").reindex(tiers)
        off = (i - (len(budgets) - 1) / 2) * w
        yerr = np.vstack([e.delta - e.ci_lo, e.ci_hi - e.delta]).clip(0)
        ax.errorbar(xs + off, e.delta, yerr=yerr, color=col, marker="o", ms=5, lw=1.6, capsize=2.5, elinewidth=0.9,
                    mec=SURFACE, mew=0.6, label=f"B={b // 1000}k" if b % 1000 == 0 else f"B={b}")
        for x, y, p in zip(xs + off, e.delta, e.p_holm):
            s = stars(p)
            if s:
                ax.annotate(s, (x, y), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=7, color=INK2)
    ax.axhline(0, color=INK, lw=0.9)
    ax.set_xticks(xs)
    ax.set_xticklabels([TIER_SHORT[t] for t in tiers])
    ax.set_xlabel("Task decomposability $\\mathcal{D}$")
    ax.set_ylabel("$\\Delta$ acc. (best MAS $-$ best single)")
    ax.set_title("Decomposability inversion (cross-fitted, 95% CI)")
    ax.legend(title="Budget", frameon=False, loc="best", title_fontsize=7.5)
    fig.tight_layout()
    _save(fig, outdir, f"fig2_inversion{tag}", formats)


def fig_delta_heatmap(cf, outdir, formats, tag):
    if cf.empty:
        return
    contrasts = [c for c in ["best_mas"] + MASES if c in set(cf.contrast)]
    tiers = _tiers(cf)
    budgets = sorted(cf.budget.unique())
    vmax = max(0.05, float(np.nanmax(np.abs(cf.delta))))
    fig, axes = plt.subplots(1, len(contrasts), figsize=(2.35 * len(contrasts) + 0.6, 0.55 * len(tiers) + 1.3),
                             squeeze=False, sharey=True)
    for ax, con in zip(axes[0], contrasts):
        M = np.full((len(tiers), len(budgets)), np.nan)
        P = np.full_like(M, np.nan)
        d = cf[cf.contrast == con]
        for r in d.itertuples():
            M[tiers.index(r.tier), budgets.index(r.budget)] = r.delta
            P[tiers.index(r.tier), budgets.index(r.budget)] = r.p_holm
        im = ax.imshow(M, cmap=DIVERGING, vmin=-vmax, vmax=vmax, aspect="auto")
        for i in range(len(tiers)):
            for j in range(len(budgets)):
                if np.isfinite(M[i, j]):
                    col = SURFACE if abs(M[i, j]) > 0.6 * vmax else INK
                    ax.text(j, i, f"{100 * M[i, j]:+.0f}{stars(P[i, j])}", ha="center", va="center", fontsize=7,
                            color=col)
        ax.set_xticks(range(len(budgets)))
        ax.set_xticklabels([f"{b // 1000}k" if b % 1000 == 0 else str(b) for b in budgets])
        ax.set_yticks(range(len(tiers)))
        ax.set_yticklabels([TIER_SHORT[t] for t in tiers])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title("Best MAS" if con == "best_mas" else TOPO_LABEL[con].replace("MAS: ", ""))
        ax.set_xlabel("Budget $B$")
    cb = fig.colorbar(im, ax=axes[0].tolist(), fraction=0.025, pad=0.02)
    cb.set_label("$\\Delta$ vs best single (pp)", fontsize=8)
    cb.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:+.0f}"))
    cb.outline.set_visible(False)
    _save(fig, outdir, f"fig3_delta_heatmap{tag}", formats)


def fig_cor_acc(summ, outdir, formats, tag):
    m = summ[summ.arch == "multi"]
    if len(m) < 4:
        return
    fig, ax = plt.subplots(figsize=(4.2, 3.1))
    for tier in _tiers(m):
        for topo in [t for t in MASES if t in set(m.topology.astype(str))]:
            d = m[(m.tier == tier) & (m.topology.astype(str) == topo)]
            ax.scatter(d.cor, d.acc, color=TIER_COLOR[tier], marker=STYLE[topo]["marker"], s=36, edgecolors=SURFACE,
                       linewidths=0.8, zorder=3)
        d = m[m.tier == tier]
        if len(d) >= 3 and d.cor.std() > 0:
            z = np.polyfit(d.cor, d.acc, 1)
            xs = np.linspace(d.cor.min(), d.cor.max(), 20)
            ax.plot(xs, np.polyval(z, xs), color=TIER_COLOR[tier], lw=1.0, alpha=0.8)
    from matplotlib.lines import Line2D

    h = [Line2D([], [], color=TIER_COLOR[t], marker="o", ls="-", lw=1, ms=5, label=TIER_SHORT[t]) for t in _tiers(m)]
    h += [Line2D([], [], color=INK2, marker=STYLE[t]["marker"], ls="none", ms=5, label=TOPO_LABEL[t].replace("MAS: ", ""))
          for t in MASES if t in set(m.topology.astype(str))]
    ax.legend(handles=h, frameon=False, fontsize=7, loc="best", ncol=2)
    title = "Coordination overhead vs accuracy (MAS cells)"
    if m.cor.nunique() > 1 and m.acc.nunique() > 1:
        rho, p = stats.spearmanr(m.cor, m.acc)
        title += f"\nSpearman $\\rho$={rho:.2f}, p={p:.2g}"
    ax.set_title(title)
    ax.set_xlabel("COR = $T_{\\mathrm{coord}}$ / $T_{\\mathrm{total}}$")
    ax.set_ylabel("Accuracy")
    ax.set_ylim(-0.02, 1.02)
    fig.tight_layout()
    _save(fig, outdir, f"fig4_cor_vs_acc{tag}", formats)


def fig_token_composition(summ, outdir, formats, tag):
    tiers = _tiers(summ)
    budgets = sorted(summ.budget.unique())
    topos = _topos(summ)
    fig, axes = plt.subplots(len(tiers), len(budgets), figsize=(1.75 * len(budgets) + 1.4, 1.35 * len(tiers) + 0.7),
                             sharex=True, sharey=True, squeeze=False)
    keys = ["t_input", "t_reasoning", "t_coord", "t_output"]
    names = {"t_input": "input", "t_reasoning": "reasoning", "t_coord": "coordination", "t_output": "output",
             "unused": "unused"}
    for i, tier in enumerate(tiers):
        for j, b in enumerate(budgets):
            ax = axes[i][j]
            d = summ[(summ.tier == tier) & (summ.budget == b)].set_index(summ.topology.astype(str)[
                (summ.tier == tier) & (summ.budget == b)]).reindex(topos)
            left = np.zeros(len(topos))
            for k in keys + ["unused"]:
                v = (b - d[keys].sum(axis=1)).clip(lower=0).values / b if k == "unused" else d[k].fillna(0).values / b
                ax.barh(range(len(topos)), v, left=left, color=TOKEN_COLORS[k], edgecolor=SURFACE, linewidth=1.0,
                        height=0.78, label=names[k] if (i == 0 and j == 0) else None)
                left += np.nan_to_num(v)
            ax.set_xlim(0, 1)
            ax.grid(False)
            ax.set_yticks(range(len(topos)))
            ax.set_yticklabels([TOPO_LABEL[t] for t in topos], fontsize=6.5)
            ax.invert_yaxis()
            if i == 0:
                ax.set_title(f"B={b // 1000}k" if b % 1000 == 0 else f"B={b}")
            if j == 0:
                ax.set_ylabel(TIER_SHORT[tier], fontsize=8)
            if i == len(tiers) - 1:
                ax.set_xlabel("share of B")
    h, l = axes[0][0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=5, frameon=False)
    fig.tight_layout()
    _save(fig, outdir, f"fig5_token_composition{tag}", formats)


def _frontier(x, y):
    o = np.argsort(x)
    fx, fy, best = [], [], -np.inf
    for i in o:
        if y[i] > best:
            best = y[i]
            fx.append(x[i])
            fy.append(y[i])
    return fx, fy


def fig_realized_pareto(summ, outdir, formats, tag, xcol="tokens", xlabel="Realised tokens per task (mean)",
                        name="fig6_pareto_realized"):
    tiers = _tiers(summ)
    if summ[xcol].max() <= 0:
        return
    fig, axes = plt.subplots(1, len(tiers), figsize=(3.3 * len(tiers), 2.9), sharey=True, squeeze=False)
    for ax, tier in zip(axes[0], tiers):
        d = summ[summ.tier == tier]
        for topo in _topos(d):
            e = d[d.topology.astype(str) == topo].sort_values(xcol)
            st = STYLE[topo]
            ax.plot(e[xcol], e.acc, color=st["color"], ls=st["ls"], marker=st["marker"], lw=1.4, ms=5, mec=SURFACE,
                    mew=0.6, label=TOPO_LABEL[topo])
        fx, fy = _frontier(d[xcol].values, d.acc.values)
        ax.step(fx, fy, where="post", color=INK, lw=0.9, alpha=0.7, label="Pareto frontier")
        ax.set_xscale("log")
        ax.set_title(TIER_LABEL[tier])
        ax.set_xlabel(xlabel)
        ax.set_ylim(-0.02, 1.02)
    axes[0][0].set_ylabel("Accuracy")
    h, l = axes[0][0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=7, frameon=False, handlelength=2.6)
    fig.tight_layout()
    _save(fig, outdir, f"{name}{tag}", formats)


def make_all(summ, cf, df, outdir, formats=("pdf", "png")):
    os.makedirs(outdir, exist_ok=True)
    models = list(summ.model.unique())
    for model in models:
        tag = "" if len(models) == 1 else "_" + str(model).replace("/", "_").replace(":", "_")
        s = summ[summ.model == model]
        c = cf[cf.model == model] if len(cf) else cf
        fig_pareto_budget(s, outdir, formats, tag)
        fig_inversion(c, outdir, formats, tag)
        fig_delta_heatmap(c, outdir, formats, tag)
        fig_cor_acc(s, outdir, formats, tag)
        fig_token_composition(s, outdir, formats, tag)
        fig_realized_pareto(s, outdir, formats, tag)
        if s.cost_usd.sum() > 0:
            fig_realized_pareto(s, outdir, formats, tag, xcol="cost_usd", xlabel="API cost per task (USD, mean)",
                                name="fig7_pareto_cost")
