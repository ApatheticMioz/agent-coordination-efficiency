import os

import numpy as np
import pandas as pd

from eqbench.analysis import crossfit_delta, holm, signflip_p, tost_p


def test_holm_matches_reference():
    p = np.array([0.01, 0.04, 0.03, 0.2])
    np.testing.assert_allclose(holm(p), [0.04, 0.09, 0.09, 0.2])


def test_signflip_exact_and_null():
    rng = np.random.default_rng(0)
    assert signflip_p(np.zeros(10), rng) == 1.0
    assert signflip_p(np.ones(12), rng) < 0.001
    ps = [signflip_p(rng.normal(size=30), rng, n_perm=2000) for _ in range(200)]
    assert 0.02 < np.mean(np.array(ps) < 0.05) < 0.10  # ~nominal size under H0


def test_tost():
    rng = np.random.default_rng(1)
    assert tost_p(rng.normal(0, 0.05, 200), 0.05) < 0.05
    assert tost_p(rng.normal(0.2, 0.05, 200), 0.05) > 0.5


def test_crossfit_removes_winners_curse():
    """6 topologies with identical true accuracy: the in-sample best-vs-best gap is selection noise;
    the cross-fitted estimate must be ~unbiased (mean ~0)."""
    rng = np.random.default_rng(2)
    cols = ["single_cot", "single_reflect", "single_bon", "mas_seq", "mas_hier", "mas_debate"]
    cf, ins = [], []
    for _ in range(150):
        X = pd.DataFrame(rng.binomial(1, 0.6, size=(40, 6)).astype(float), columns=cols)
        d, _ = crossfit_delta(X, cols[:3], ["mas_seq"], rng, n_splits=10)  # fixed MAS vs selected best single
        cf.append(d.mean())
        ins.append(X["mas_seq"].mean() - X[cols[:3]].mean().max())
    assert abs(np.mean(cf)) < 0.02
    assert np.mean(ins) < -0.03  # in-sample selection is biased toward the single agent


def test_analyze_end_to_end(bench_path, tmp_path):
    from eqbench.agents import TOPOLOGIES
    from eqbench.analysis import analyze, audit
    from eqbench.config import Cfg
    from eqbench.llm import MockLLM
    from eqbench.runner import run_grid

    out = str(tmp_path / "res.jsonl")
    run_grid(MockLLM(), bench_path, out, cfg=Cfg(drift=True), topologies=list(TOPOLOGIES), budgets=[1000, 4000],
             trials=2, threads=8, log=lambda *a: None)
    assert audit(out)
    res = analyze(out, outdir=str(tmp_path / "an"), n_boot=200, formats=["png"])
    for f in ["tables/summary.csv", "tables/crossfit.csv", "tables/regression.csv", "tables/main_table.tex",
              "report.md", "hypotheses.json", "figures/fig1_pareto_budget.png", "figures/fig5_token_composition.png",
              "tables/per_facet.csv"]:
        assert os.path.exists(tmp_path / "an" / f), f
    assert (res["summary"].acc_lo <= res["summary"].acc + 1e-9).all()
