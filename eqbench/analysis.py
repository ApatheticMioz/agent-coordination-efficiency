"""Statistical synthesis for EqualCompute-Bench.

Unit of analysis = benchmark instance (scores are averaged over trials first), so every CI and test
respects the clustering of trials within instances.

  * cell accuracy           mean over instances, 95% cluster-bootstrap CI
  * pairwise MAS vs single  paired diffs per instance: bootstrap CI, sign-flip permutation p,
                            Wilcoxon (Pratt) p, rank-biserial r, Holm correction per (model, tier)
  * best-vs-best (headline) CROSS-FITTED: the best single and best MAS are chosen on one half of the
                            instances and evaluated on the other half (repeated random splits), which
                            removes the winner's-curse bias of picking the max on the same data
  * parity (H2)             TOST equivalence on paired diffs with margin +-delta (default 0.05)
  * decomposability (RQ2)   OLS with task-clustered SEs:
                              score ~ C(tier)*lb + multi + multi:D + multi:lb + multi:D:lb
                            (lb = log2(B / B_min)); multi:D is the change in MAS advantage per unit D
  * COR (RQ3)               cell-level Spearman + row-level OLS (MAS rows) with tier/budget controls
  * break-even budget       smallest B at which the MAS advantage CI excludes 0 (and log-interpolated
                            zero crossing of the delta curve)
"""
from __future__ import annotations

import json
import math
import os
import warnings
from itertools import product

import numpy as np
import pandas as pd
from scipy import stats

from .config import TIER_D, TIERS

SINGLES = ["single_cot", "single_reflect", "single_bon"]
MASES = ["mas_seq", "mas_hier", "mas_debate"]
TOPO_ORDER = SINGLES + MASES
TOPO_LABEL = {"single_cot": "Single: CoT", "single_reflect": "Single: Reflect", "single_bon": "Single: Best-of-N",
              "mas_seq": "MAS: Sequential", "mas_hier": "MAS: Hierarchical", "mas_debate": "MAS: Debate"}
TIER_LABEL = {"low": r"$\mathcal{D}_{\mathrm{Low}}$ (GSM8K + HotpotQA)",
              "med": r"$\mathcal{D}_{\mathrm{Med}}$ (Code rubric)",
              "high": r"$\mathcal{D}_{\mathrm{High}}$ (Parallel FEVER)"}
TIER_SHORT = {"low": "Low (D=0)", "med": "Medium (D=0.5)", "high": "High (D=1)"}
KEY = ["model", "task_id", "topology", "budget", "trial"]


# =============================================================================== loading
def load(paths) -> tuple[pd.DataFrame, pd.DataFrame]:
    from .runner import read_rows

    paths = [paths] if isinstance(paths, str) else list(paths)
    rows = [r for p in paths for r in read_rows(p)]
    if not rows:
        raise ValueError(f"no rows in {paths}")
    df = pd.DataFrame(rows)
    if "error" not in df:
        df["error"] = None
    df["_ok"] = df["error"].isna()
    df = df.sort_values(["_ok", "ts"] if "ts" in df else ["_ok"])  # successful + latest last
    df = df.drop_duplicates(KEY, keep="last")
    err = df[~df["_ok"]].copy()
    ok = df[df["_ok"]].drop(columns="_ok").copy()
    ok["score"] = ok["score"].astype(float)
    if "D" not in ok:
        ok["D"] = ok["tier"].map(TIER_D)
    return ok, err


def audit(paths) -> bool:
    ok, err = load(paths)
    n = len(ok)
    over = ok[ok["total"] > ok["budget"]]
    print(f"rows ok={n} errored={len(err)}")
    print(f"budget compliance: {n - len(over)}/{n} rows with total <= B   (max utilization "
          f"{ok['utilization'].max():.4f})")
    sing = ok[ok["arch"] == "single"]
    print(f"T_coord == 0 for single agents: {bool((sing['t_coord'] == 0).all()) if len(sing) else 'n/a'}")
    cells = ok.groupby(["model", "tier", "topology", "budget"]).size().unstack("budget")
    print("\nrows per cell:\n" + cells.to_string())
    if len(err):
        print("\nerrors by topology:\n" + err.groupby("topology").size().to_string())
        print("\nmost common errors:\n" + err["error"].str[:120].value_counts().head(5).to_string())
    return len(over) == 0


# =============================================================================== stat helpers
def boot_mean_ci(x, n_boot, rng, alpha=0.05):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return (np.nan, np.nan)
    if len(x) == 1 or np.all(x == x[0]):
        return (float(x.mean()), float(x.mean()))
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    m = x[idx].mean(1)
    return (float(np.quantile(m, alpha / 2)), float(np.quantile(m, 1 - alpha / 2)))


def signflip_p(d, rng, n_perm=20000):
    """Two-sided paired permutation (sign-flip) test of mean(d) == 0; exact when n <= 16."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    n = len(d)
    if n == 0 or np.allclose(d, 0):
        return 1.0
    obs = abs(d.mean())
    if n <= 16:
        signs = np.array(list(product([-1, 1], repeat=n)))
    else:
        signs = rng.choice([-1, 1], size=(n_perm, n))
    null = np.abs((signs * d).mean(1))
    return float((np.sum(null >= obs - 1e-12) + (0 if n <= 16 else 1)) / (len(null) + (0 if n <= 16 else 1)))


def wilcoxon_p(d):
    d = np.asarray(d, float)
    if len(d) < 2 or np.allclose(d, 0):
        return 1.0
    try:
        return float(stats.wilcoxon(d, zero_method="pratt").pvalue)
    except Exception:
        return float("nan")


def rank_biserial(d):
    d = np.asarray(d, float)
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    wp, wm = r[d > 0].sum(), r[d < 0].sum()
    return float((wp - wm) / (wp + wm))


def tost_p(d, margin):
    """Paired TOST: H0 |mean diff| >= margin. Returns max of the two one-sided p-values."""
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        return float("nan")
    m, s = d.mean(), d.std(ddof=1)
    if s == 0:
        return 0.0 if abs(m) < margin else 1.0
    se = s / math.sqrt(n)
    p_lo = 1 - stats.t.cdf((m + margin) / se, n - 1)
    p_hi = stats.t.cdf((m - margin) / se, n - 1)
    return float(max(p_lo, p_hi))


def holm(p):
    p = np.asarray(p, float)
    out = np.full_like(p, np.nan)
    ok = np.isfinite(p)
    pv = p[ok]
    if len(pv) == 0:
        return out
    order = np.argsort(pv)
    adj = np.empty_like(pv)
    run = 0.0
    m = len(pv)
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * pv[i])
        adj[i] = min(1.0, run)
    out[ok] = adj
    return out


def stars(p):
    if not np.isfinite(p):
        return ""
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


def crossfit_delta(X: pd.DataFrame, singles, mases, rng, n_splits=50):
    """Per-instance cross-fitted best-MAS minus best-single difference.

    For each random half split, the best single / best MAS are selected by mean accuracy on one half
    and their per-instance difference is recorded on the other half (and vice versa). Each instance's
    value is averaged over splits. Returns (per-instance diffs, selection frequencies)."""
    X = X.dropna()
    n = len(X)
    singles = [c for c in singles if c in X]
    mases = [c for c in mases if c in X]
    if n < 4 or not singles or not mases:
        return None, {}
    A = X.values
    cols = list(X.columns)
    si = [cols.index(c) for c in singles]
    mi = [cols.index(c) for c in mases]
    acc = np.zeros(n)
    cnt = np.zeros(n)
    sel = {}
    for _ in range(n_splits):
        perm = rng.permutation(n)
        halves = [perm[: n // 2], perm[n // 2:]]
        for a, b in ((0, 1), (1, 0)):
            fit, ev = halves[a], halves[b]
            mu = A[fit].mean(0)
            s = si[int(np.argmax(mu[si]))]
            m = mi[int(np.argmax(mu[mi]))]
            acc[ev] += A[ev, m] - A[ev, s]
            cnt[ev] += 1
            key = (cols[m], cols[s])
            sel[key] = sel.get(key, 0) + 1
    tot = sum(sel.values())
    return acc / np.maximum(cnt, 1), {f"{m} vs {s}": v / tot for (m, s), v in sorted(sel.items(), key=lambda x: -x[1])}


# =============================================================================== core tables
def instance_table(df):
    return (df.groupby(["model", "tier", "D", "kind", "task_id", "topology", "arch", "budget"], as_index=False)
              .agg(score=("score", "mean"), score_sd=("score", "std"), n_trials=("score", "size"),
                   cor=("cor", "mean"), total=("total", "mean")))


def cell_summary(df, inst, n_boot, rng):
    g = df.groupby(["model", "tier", "topology", "arch", "budget"])
    s = g.agg(n_rows=("score", "size"), n_inst=("task_id", "nunique"), cor=("cor", "mean"), cor_B=("cor_B", "mean"),
              tokens=("total", "mean"), utilization=("utilization", "mean"), t_input=("t_input", "mean"),
              t_reasoning=("t_reasoning", "mean"), t_coord=("t_coord", "mean"), t_output=("t_output", "mean"),
              calls=("calls", "mean"), cost_usd=("cost_usd", "mean"), latency_s=("latency_s", "mean"),
              wall_s=("wall_s", "mean"), parse_rate=("parsed", "mean"), starve_rate=("starved", lambda x: (x > 0).mean()),
              prompt_trunc_rate=("prompt_truncated", "mean"), drift=("drift", "mean")).reset_index()
    accs, los, his, tsd = [], [], [], []
    for _, r in s.iterrows():
        x = inst[(inst.model == r.model) & (inst.tier == r.tier) & (inst.topology == r.topology)
                 & (inst.budget == r.budget)]
        accs.append(x.score.mean())
        lo, hi = boot_mean_ci(x.score, n_boot, rng)
        los.append(lo)
        his.append(hi)
        tsd.append(x.score_sd.mean())
    s.insert(5, "acc", accs)
    s.insert(6, "acc_lo", los)
    s.insert(7, "acc_hi", his)
    s.insert(8, "trial_sd", tsd)
    s["topology"] = pd.Categorical(s["topology"], [t for t in TOPO_ORDER if t in set(s.topology)] +
                                   sorted(set(s.topology) - set(TOPO_ORDER)))
    return s.sort_values(["model", "tier", "topology", "budget"]).reset_index(drop=True)


def _pivot(inst, model, tier, B):
    x = inst[(inst.model == model) & (inst.tier == tier) & (inst.budget == B)]
    return x.pivot_table(index="task_id", columns="topology", values="score")


def pairwise(inst, n_boot, rng, margin):
    rows = []
    for (model, tier, B), _ in inst.groupby(["model", "tier", "budget"]):
        P = _pivot(inst, model, tier, B)
        for m, s in product([c for c in MASES if c in P], [c for c in SINGLES if c in P]):
            x = P[[m, s]].dropna()
            d = (x[m] - x[s]).values
            lo, hi = boot_mean_ci(d, n_boot, rng)
            rows.append(dict(model=model, tier=tier, budget=B, mas=m, single=s, n=len(d), acc_mas=x[m].mean(),
                             acc_single=x[s].mean(), delta=d.mean() if len(d) else np.nan, ci_lo=lo, ci_hi=hi,
                             p_perm=signflip_p(d, rng), p_wilcoxon=wilcoxon_p(d), r_rb=rank_biserial(d),
                             p_tost=tost_p(d, margin)))
    out = pd.DataFrame(rows)
    if len(out):
        out["p_holm"] = np.nan
        for _, idx in out.groupby(["model", "tier"]).groups.items():
            out.loc[idx, "p_holm"] = holm(out.loc[idx, "p_perm"].values)
        out["equivalent"] = out["p_tost"] < 0.05
    return out


def crossfit_table(inst, n_boot, rng, margin, mas_sets=None):
    """Best-vs-best (all MAS vs all singles) plus each MAS vs the cross-fitted best single."""
    mas_sets = mas_sets or {"best_mas": MASES, **{m: [m] for m in MASES}}
    rows = []
    for (model, tier, B), _ in inst.groupby(["model", "tier", "budget"]):
        P = _pivot(inst, model, tier, B)
        for name, ms in mas_sets.items():
            if not any(m in P for m in ms):
                continue
            d, sel = crossfit_delta(P, SINGLES, ms, rng)
            if d is None:
                continue
            lo, hi = boot_mean_ci(d, n_boot, rng)
            Pi = P.dropna()
            ins = Pi[[c for c in ms if c in Pi]].mean().max() - Pi[[c for c in SINGLES if c in Pi]].mean().max()
            rows.append(dict(model=model, tier=tier, D=TIER_D[tier], budget=B, contrast=name, n=len(d),
                             delta=float(d.mean()), ci_lo=lo, ci_hi=hi, p_perm=signflip_p(d, rng),
                             p_tost=tost_p(d, margin), delta_insample=float(ins),
                             selection=json.dumps(dict(list(sel.items())[:3]))))
    out = pd.DataFrame(rows)
    if len(out):
        out["p_holm"] = np.nan
        for _, idx in out.groupby(["model", "contrast"]).groups.items():
            out.loc[idx, "p_holm"] = holm(out.loc[idx, "p_perm"].values)
        out["equivalent"] = out["p_tost"] < 0.05
    return out


def _ols_cluster(formula, data, groups):
    import statsmodels.formula.api as smf

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return smf.ols(formula, data=data).fit(cov_type="cluster", cov_kwds={"groups": groups})


def regressions(inst, df):
    """Decomposability-interaction models and COR models. Returns a tidy coefficient table."""
    out = []
    x = inst.copy()
    x["multi"] = (x["arch"] == "multi").astype(float)
    bmin = x["budget"].min()
    x["lb"] = np.log2(x["budget"] / bmin)
    multi_model = x["model"].nunique() > 1
    fe = " + C(model)" if multi_model else ""

    def add(name, res, keep=None):
        ci = res.conf_int()
        for term in res.params.index:
            if keep and not any(k == term for k in keep):
                continue
            out.append(dict(model_spec=name, term=term, coef=res.params[term], se=res.bse[term],
                            ci_lo=ci.loc[term, 0], ci_hi=ci.loc[term, 1], p=res.pvalues[term], n_obs=int(res.nobs),
                            n_clusters=int(x["task_id"].nunique()), r2=getattr(res, "rsquared", np.nan)))

    keep = ["multi", "multi:D", "multi:lb", "multi:D:lb"]
    if x["tier"].nunique() >= 2 and x["arch"].nunique() == 2:
        f = "score ~ C(tier)*lb + multi + multi:D + multi:lb + multi:D:lb" + fe
        if x["budget"].nunique() < 2:
            f = "score ~ C(tier) + multi + multi:D" + fe
            keep = ["multi", "multi:D"]
        add("M1 decomposability x arch (tier FE)", _ols_cluster(f, x, x["task_id"]), keep)
        # topology-specific slopes on D (each MAS and each single relative to single_cot)
        if x["topology"].nunique() > 2:
            f2 = "score ~ C(tier)*lb + C(topology, Treatment('single_cot')) + C(topology, Treatment('single_cot')):D" + fe
            if "single_cot" not in set(x["topology"]):
                f2 = f2.replace("Treatment('single_cot')", "Treatment()")
            if x["budget"].nunique() < 2:
                f2 = f2.replace("C(tier)*lb", "C(tier)")
            r2 = _ols_cluster(f2, x, x["task_id"])
            add("M2 topology-specific D slopes", r2, [t for t in r2.params.index if t.endswith(":D")])
    m = df[df["arch"] == "multi"].copy()
    if len(m) > 10 and m["cor"].std() > 0:
        m["lb"] = np.log2(m["budget"] / bmin)
        f3 = "score ~ cor" + (" + C(tier)" if m.tier.nunique() > 1 else "") + (" + lb" if m.budget.nunique() > 1 else "") + fe
        add("M3 COR -> score (MAS runs; tier+budget controls)", _ols_cluster(f3, m, m["task_id"]), ["cor"])
        if m.tier.nunique() > 1:
            f4 = "score ~ cor + cor:D" + " + C(tier)" + (" + lb" if m.budget.nunique() > 1 else "") + fe
            add("M4 COR x D (does overhead hurt less when D is high?)", _ols_cluster(f4, m, m["task_id"]),
                ["cor", "cor:D"])
    return pd.DataFrame(out)


def cor_correlations(summ):
    rows = []
    m = summ[summ["arch"] == "multi"]
    for (model,), d in m.groupby(["model"]):
        for tier in ["ALL"] + sorted(d.tier.unique(), key=lambda t: TIER_D.get(t, 9)):
            dd = d if tier == "ALL" else d[d.tier == tier]
            if len(dd) >= 4 and dd.cor.nunique() > 1 and dd.acc.nunique() > 1:
                rho, p = stats.spearmanr(dd.cor, dd.acc)
                rows.append(dict(model=model, tier=tier, n_cells=len(dd), spearman_rho=rho, p=p,
                                 mean_cor=dd.cor.mean()))
    return pd.DataFrame(rows)


def breakeven(cf):
    rows = []
    if cf.empty:
        return pd.DataFrame()
    for (model, tier, contrast), d in cf.groupby(["model", "tier", "contrast"]):
        d = d.sort_values("budget")
        sig_pos = d[d.ci_lo > 0]
        sig_neg = d[d.ci_hi < 0]
        cross = None
        lb, dl = np.log2(d.budget.values), d.delta.values
        for i in range(len(d) - 1):
            if dl[i] < 0 <= dl[i + 1] or dl[i] > 0 >= dl[i + 1]:
                t = dl[i] / (dl[i] - dl[i + 1]) if dl[i] != dl[i + 1] else 0
                cross = float(2 ** (lb[i] + t * (lb[i + 1] - lb[i])))
                break
        rows.append(dict(model=model, tier=tier, contrast=contrast,
                         first_B_mas_better=int(sig_pos.budget.min()) if len(sig_pos) else None,
                         first_B_single_better=int(sig_neg.budget.min()) if len(sig_neg) else None,
                         zero_crossing_B=cross, delta_at_min_B=float(dl[0]), delta_at_max_B=float(dl[-1])))
    return pd.DataFrame(rows)


def per_dimension(df, bench_path):
    """D_med per-criterion accuracy; D_high per-gold-label accuracy; D_low per-dataset accuracy."""
    from .tasks import DIMS, load_benchmark

    tasks, _ = load_benchmark(bench_path, verify=False)
    gold = {t.id: t.gold for t in tasks}
    rows = []
    for r in df.itertuples():
        g = gold.get(r.task_id)
        if g is None:
            continue
        if r.kind == "rubric":
            p = json.loads(r.final) if isinstance(r.final, str) else {}
            for d in DIMS:
                rows.append(dict(model=r.model, tier=r.tier, topology=r.topology, budget=r.budget, facet=d,
                                 correct=float(p.get(d) == g[d])))
        elif r.kind == "fever":
            p = json.loads(r.final) if isinstance(r.final, str) else [None] * len(g)
            for i, lab in enumerate(g):
                rows.append(dict(model=r.model, tier=r.tier, topology=r.topology, budget=r.budget,
                                 facet=f"gold={lab}", correct=float(p[i] == lab)))
                rows.append(dict(model=r.model, tier=r.tier, topology=r.topology, budget=r.budget,
                                 facet=f"position={i + 1}", correct=float(p[i] == lab)))
        else:
            rows.append(dict(model=r.model, tier=r.tier, topology=r.topology, budget=r.budget, facet=r.kind,
                             correct=float(r.score)))
    if not rows:
        return pd.DataFrame()
    x = pd.DataFrame(rows)
    return x.groupby(["model", "tier", "facet", "topology", "budget"], as_index=False).correct.mean()


# =============================================================================== hypotheses
def hypotheses(summ, pw, cf, reg, corr, margin):
    H = {}
    for model in summ.model.unique():
        h = {}
        c = cf[(cf.model == model)] if len(cf) else cf
        # H1: D_low single > every MAS at every budget
        lowc = c[(c.tier == "low") & (c.contrast.isin(MASES))] if len(c) else c
        if len(lowc):
            per_B = lowc.groupby("budget").apply(lambda d: bool((d.ci_hi < 0).all()), include_groups=False)
            mcor = summ[(summ.model == model) & (summ.tier == "low") & (summ.arch == "multi")].cor.mean()
            h["H1_low_single_dominates"] = {
                "criterion": "for every budget, each MAS minus cross-fitted best single has 95% CI < 0",
                "budgets_satisfied": f"{int(per_B.sum())}/{len(per_B)}",
                "verdict": "supported" if per_B.all() else ("partially supported" if per_B.any() else "not supported"),
                "mean_COR_low_MAS": round(float(mcor), 4),
                "COR_gt_0.35": bool(mcor > 0.35)}
        # H2: D_med / D_high parity or superiority of best MAS
        for tier in ("med", "high"):
            t = c[(c.tier == tier) & (c.contrast == "best_mas")] if len(c) else c
            if len(t):
                sup = (t.ci_lo > 0)
                eq = t.equivalent
                inf = (t.ci_hi < 0)
                h[f"H2_{tier}_parity_or_superiority"] = {
                    "criterion": f"best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within "
                                 f"+-{margin} (parity)",
                    "superior_budgets": [int(b) for b in t.budget[sup]],
                    "equivalent_budgets": [int(b) for b in t.budget[eq & ~sup]],
                    "inferior_budgets": [int(b) for b in t.budget[inf]],
                    "inconclusive_budgets": [int(b) for b in t.budget[~sup & ~eq & ~inf]],
                    "verdict": ("supported" if (sup | eq).all() else "partially supported" if (sup | eq).any()
                                else "not supported" if inf.any() else "inconclusive (CIs too wide; add instances)")}
        # RQ2 inversion: MAS advantage increases with D
        if len(reg):
            r = reg[(reg.model_spec.str.startswith("M1")) & (reg.term == "multi:D")]
            if len(r):
                r = r.iloc[0]
                h["RQ2_inversion_multi_x_D"] = {
                    "criterion": "coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs)",
                    "coef": round(float(r.coef), 4), "ci": [round(float(r.ci_lo), 4), round(float(r.ci_hi), 4)],
                    "p": float(r.p), "verdict": "supported" if (r.coef > 0 and r.p < 0.05) else "not supported"}
        # RQ3 COR vs accuracy
        if len(reg):
            r = reg[(reg.model_spec.str.startswith("M3")) & (reg.term == "cor")]
            cc = corr[(corr.model == model) & (corr.tier == "ALL")] if len(corr) else corr
            if len(r):
                r = r.iloc[0]
                h["RQ3_COR_accuracy"] = {
                    "criterion": "row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls)",
                    "coef": round(float(r.coef), 4), "p": float(r.p),
                    "cell_spearman_rho": round(float(cc.spearman_rho.iloc[0]), 4) if len(cc) else None,
                    "verdict": "supported" if (r.coef < 0 and r.p < 0.05) else "not supported"}
        H[model] = h
    return H


# =============================================================================== LaTeX
def _tex_escape(s):
    return str(s).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def latex_main_table(summ, model):
    s = summ[summ.model == model]
    budgets = sorted(s.budget.unique())
    tiers = [t for t in TIERS if t in set(s.tier)]
    cols = "l" + "".join("c" * len(budgets) for _ in tiers)
    lines = [r"\begin{table*}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{3.5pt}",
             rf"\caption{{Accuracy (95\% cluster-bootstrap CI) by topology, tier and token budget $B$. Model: "
             rf"\texttt{{{_tex_escape(model)}}}. Bold = best in column.}}", r"\label{tab:main}",
             rf"\begin{{tabular}}{{{cols}}}", r"\toprule"]
    head1 = "" + "".join(rf" & \multicolumn{{{len(budgets)}}}{{c}}{{{TIER_SHORT[t]}}}" for t in tiers) + r" \\"
    rule = "".join(rf"\cmidrule(lr){{{2 + i * len(budgets)}-{1 + (i + 1) * len(budgets)}}}" for i in range(len(tiers)))
    head2 = "Topology" + "".join(f" & {b // 1000}k" if b % 1000 == 0 else f" & {b}" for _ in tiers for b in budgets) + r" \\"
    lines += [head1, rule, head2, r"\midrule"]
    best = s.groupby(["tier", "budget"]).acc.max()
    for i, topo in enumerate([t for t in TOPO_ORDER if t in set(s.topology.astype(str))]):
        if i == len([t for t in SINGLES if t in set(s.topology.astype(str))]):
            lines.append(r"\midrule")
        cells = []
        for t in tiers:
            for b in budgets:
                r = s[(s.tier == t) & (s.budget == b) & (s.topology.astype(str) == topo)]
                if r.empty:
                    cells.append("--")
                    continue
                r = r.iloc[0]
                v = f"{100 * r.acc:.1f}"
                if abs(r.acc - best[(t, b)]) < 1e-12:
                    v = rf"\textbf{{{v}}}"
                cells.append(rf"\shortstack{{{v}\\[-1pt]\tiny[{100 * r.acc_lo:.0f},{100 * r.acc_hi:.0f}]}}")
        lines.append(_tex_escape(TOPO_LABEL[topo]) + " & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]
    return "\n".join(lines)


def latex_crossfit_table(cf, model):
    c = cf[(cf.model == model) & (cf.contrast == "best_mas")].sort_values(["D", "budget"])
    lines = [r"\begin{table}[t]", r"\centering", r"\small",
             r"\caption{Best MAS $-$ best single-agent accuracy (cross-fitted selection), 95\% bootstrap CI, "
             r"sign-flip permutation $p$ (Holm-adjusted) and TOST equivalence.}", r"\label{tab:crossfit}",
             r"\begin{tabular}{llrrrc}", r"\toprule",
             r"Tier & $B$ & $\Delta$ & 95\% CI & $p_{\mathrm{Holm}}$ & Equiv. \\", r"\midrule"]
    for r in c.itertuples():
        lines.append(rf"{TIER_SHORT[r.tier]} & {r.budget} & {100 * r.delta:+.1f} & "
                     rf"[{100 * r.ci_lo:+.1f}, {100 * r.ci_hi:+.1f}] & {r.p_holm:.3g}{stars(r.p_holm)} & "
                     rf"{'yes' if r.equivalent else 'no'} \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


def latex_regression(reg):
    lines = [r"\begin{table}[t]", r"\centering", r"\small",
             r"\caption{OLS with task-clustered standard errors. $D$ = nominal decomposability, "
             r"$\mathrm{lb}=\log_2(B/B_{\min})$, multi = 1 for multi-agent topologies.}", r"\label{tab:reg}",
             r"\begin{tabular}{llrrr}", r"\toprule", r"Model & Term & Coef. & 95\% CI & $p$ \\", r"\midrule"]
    for r in reg.itertuples():
        lines.append(rf"{_tex_escape(r.model_spec.split(' ')[0])} & \texttt{{{_tex_escape(r.term)}}} & {r.coef:+.3f} & "
                     rf"[{r.ci_lo:+.3f}, {r.ci_hi:+.3f}] & {r.p:.3g}{stars(r.p)} \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


# =============================================================================== report
def write_report(path, summ, cf, reg, corr, be, H, err, margin):
    L = ["# EqualCompute-Bench analysis report", ""]
    L.append(f"Equivalence margin (TOST): +-{margin}.  Unit of analysis: instance (trial-averaged).  ")
    L.append("Best-vs-best deltas use cross-fitted selection (no winner's curse).")
    L.append("")
    for model, h in H.items():
        L.append(f"## Model: `{model}`")
        L.append("")
        L.append("| Hypothesis | Verdict | Evidence |")
        L.append("|---|---|---|")
        for k, v in h.items():
            ev = {kk: vv for kk, vv in v.items() if kk not in ("verdict", "criterion")}
            L.append(f"| {k} | **{v['verdict']}** | {v['criterion']}; {json.dumps(ev)} |")
        L.append("")
        c = cf[(cf.model == model) & (cf.contrast == "best_mas")].sort_values(["D", "budget"]) if len(cf) else cf
        if len(c):
            L.append("### Best MAS - best single (cross-fitted)")
            L.append("")
            L.append("| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |")
            L.append("|---|---|---|---|---|---|---|")
            for r in c.itertuples():
                L.append(f"| {r.tier} | {r.budget} | {r.delta:+.3f} | [{r.ci_lo:+.3f}, {r.ci_hi:+.3f}] | "
                         f"{r.p_holm:.3g} | {r.equivalent} | {r.delta_insample:+.3f} |")
            L.append("")
    if len(reg):
        L.append("## Regressions (task-clustered SEs)")
        L.append("")
        L.append(reg[["model_spec", "term", "coef", "ci_lo", "ci_hi", "p", "n_obs", "n_clusters"]]
                 .round(4).to_markdown(index=False) if _has_tabulate() else reg.round(4).to_string(index=False))
        L.append("")
    if len(be):
        L.append("## Break-even budgets")
        L.append("")
        L.append(be.to_markdown(index=False) if _has_tabulate() else be.to_string(index=False))
        L.append("")
    if len(corr):
        L.append("## COR vs accuracy (cell-level Spearman, MAS cells)")
        L.append("")
        L.append(corr.round(4).to_markdown(index=False) if _has_tabulate() else corr.round(4).to_string(index=False))
        L.append("")
    L.append("## Data quality")
    L.append("")
    q = summ.groupby(["tier", "topology"], observed=True).agg(parse_rate=("parse_rate", "mean"),
                                                             starve_rate=("starve_rate", "mean"),
                                                             prompt_trunc_rate=("prompt_trunc_rate", "mean"),
                                                             utilization=("utilization", "mean")).round(3).reset_index()
    L.append(q.to_markdown(index=False) if _has_tabulate() else q.to_string(index=False))
    L.append("")
    L.append(f"Errored rows excluded: {len(err)} (re-run the same `eqbench run` command to retry them).")
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")


def _has_tabulate():
    try:
        import tabulate  # noqa: F401

        return True
    except ImportError:
        return False


# =============================================================================== entry point
def analyze(paths, outdir=None, bench_path=None, margin=0.05, n_boot=5000, seed=0, formats=("pdf", "png")):
    from . import figures

    paths = [paths] if isinstance(paths, str) else list(paths)
    outdir = outdir or os.path.join(os.path.dirname(os.path.abspath(paths[0])), "analysis")
    os.makedirs(os.path.join(outdir, "tables"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "figures"), exist_ok=True)
    rng = np.random.default_rng(seed)
    df, err = load(paths)
    if len(err):
        print(f"[warn] {len(err)} errored rows excluded (retry them by re-running `eqbench run`)")
    over = df[df.total > df.budget]
    if len(over):
        raise AssertionError(f"{len(over)} rows exceed their budget - ledger bug, refusing to analyse")
    if bench_path is None:
        mp = paths[0][:-6] + ".manifest.json" if paths[0].endswith(".jsonl") else None
        if mp and os.path.exists(mp):
            bp = json.load(open(mp)).get("benchmark", {}).get("path")
            bench_path = bp if bp and os.path.exists(bp) else None

    inst = instance_table(df)
    summ = cell_summary(df, inst, n_boot, rng)
    pw = pairwise(inst, n_boot, rng, margin)
    cf = crossfit_table(inst, n_boot, rng, margin)
    reg = regressions(inst, df)
    corr = cor_correlations(summ)
    be = breakeven(cf)
    H = hypotheses(summ, pw, cf, reg, corr, margin)
    comp = df.groupby(["model", "tier", "topology", "budget"]).size().unstack("budget").reset_index()

    T = lambda n: os.path.join(outdir, "tables", n)  # noqa: E731
    summ.to_csv(T("summary.csv"), index=False)
    inst.to_csv(T("instances.csv"), index=False)
    pw.to_csv(T("pairwise.csv"), index=False)
    cf.to_csv(T("crossfit.csv"), index=False)
    reg.to_csv(T("regression.csv"), index=False)
    corr.to_csv(T("cor_correlations.csv"), index=False)
    be.to_csv(T("breakeven.csv"), index=False)
    comp.to_csv(T("completeness.csv"), index=False)
    if len(err):
        err.to_csv(T("errors.csv"), index=False)
    if bench_path:
        try:
            per_dimension(df, bench_path).to_csv(T("per_facet.csv"), index=False)
        except Exception as e:  # noqa: BLE001
            print(f"[warn] per-facet breakdown skipped: {e}")
    with open(os.path.join(outdir, "hypotheses.json"), "w") as f:
        json.dump(H, f, indent=2, default=float)
    for model in summ.model.unique():
        tag = "" if summ.model.nunique() == 1 else "_" + str(model).replace("/", "_").replace(":", "_")
        with open(T(f"main_table{tag}.tex"), "w") as f:
            f.write(latex_main_table(summ, model))
        if len(cf):
            with open(T(f"crossfit_table{tag}.tex"), "w") as f:
                f.write(latex_crossfit_table(cf, model))
    if len(reg):
        with open(T("regression.tex"), "w") as f:
            f.write(latex_regression(reg))
    write_report(os.path.join(outdir, "report.md"), summ, cf, reg, corr, be, H, err, margin)
    figures.make_all(summ, cf, df, outdir=os.path.join(outdir, "figures"), formats=formats)

    pd.set_option("display.width", 200)
    cols = ["model", "tier", "topology", "budget", "acc", "acc_lo", "acc_hi", "cor", "utilization", "parse_rate"]
    print(summ[cols].round(3).to_string(index=False))
    print("\n" + json.dumps(H, indent=2, default=float))
    print(f"\nanalysis -> {outdir}")
    return {"summary": summ, "pairwise": pw, "crossfit": cf, "regression": reg, "hypotheses": H}
