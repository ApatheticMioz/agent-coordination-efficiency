"""python -m eqbench.analyze results/run1.jsonl  -> summary.csv, tests.csv, pareto_*.png, cor_vs_acc.png"""
import sys, os
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = sys.argv[1]; outdir = os.path.dirname(path) or "."
df = pd.read_json(path, lines=True)
df = df[df["error"].isna()]
g = df.groupby(["tier", "arch", "topology", "budget"])
summ = g.agg(acc=("score", "mean"), sem=("score", "sem"), cor=("cor", "mean"), tokens=("total", "mean"),
             coord=("t_coord", "mean"), cost=("cost_usd", "mean"), latency=("latency_s", "mean"),
             drift=("drift", "mean"), n=("score", "count")).reset_index()
summ.to_csv(f"{outdir}/summary.csv", index=False); print(summ.round(3).to_string())

rows = []
for (tier, B), d in df.groupby(["tier", "budget"]):
    inst = d.groupby(["task_id", "topology"])["score"].mean().unstack()
    singles = [c for c in inst.columns if c.startswith("single")]
    if not singles: continue
    best = inst[singles].mean().idxmax()
    for m in [c for c in inst.columns if c.startswith("mas")]:
        x = inst[[best, m]].dropna(); diff = x[m] - x[best]
        try: p = stats.wilcoxon(diff).pvalue if (diff != 0).any() else 1.0
        except Exception: p = np.nan
        rows.append(dict(tier=tier, budget=B, best_single=best, mas=m, n=len(x),
                         acc_single=x[best].mean(), acc_mas=x[m].mean(), delta=diff.mean(), wilcoxon_p=p))
pd.DataFrame(rows).to_csv(f"{outdir}/tests.csv", index=False)

for tier, d in summ.groupby("tier"):
    plt.figure(figsize=(6, 4))
    for topo, e in d.groupby("topology"):
        e = e.sort_values("budget")
        plt.errorbar(e["budget"], e["acc"], yerr=e["sem"], marker="o", ls="-" if e["arch"].iloc[0] == "single" else "--", label=topo)
    plt.xscale("log", base=2); plt.xlabel("Token budget B"); plt.ylabel("Accuracy"); plt.title(f"Pareto: tier={tier}")
    plt.legend(fontsize=7); plt.tight_layout(); plt.savefig(f"{outdir}/pareto_{tier}.png", dpi=150); plt.close()

m = summ[summ["arch"] == "multi"]
if len(m) > 2:
    plt.figure(figsize=(5, 4))
    for tier, d in m.groupby("tier"): plt.scatter(d["cor"], d["acc"], label=tier)
    plt.xlabel("COR"); plt.ylabel("Accuracy"); plt.legend(); plt.tight_layout(); plt.savefig(f"{outdir}/cor_vs_acc.png", dpi=150)
    for tier, d in m.groupby("tier"):
        if len(d) > 3: print(tier, "Spearman(COR,acc)=", stats.spearmanr(d["cor"], d["acc"]))
