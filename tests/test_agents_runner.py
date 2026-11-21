import json

import pytest

from eqbench.agents import TOPOLOGIES, run_instance
from eqbench.config import Cfg
from eqbench.llm import MockLLM, ResponseCache
from eqbench.runner import read_rows, run_grid, stable_seed

BUDGETS = [300, 600, 1000, 2000, 8000]


@pytest.mark.parametrize("topo", list(TOPOLOGIES))
def test_every_topology_respects_budget(tasks, topo):
    llm = MockLLM(overrun=0.4)
    for t in tasks:
        for B in BUDGETS:
            row, tr = run_instance(llm, t, topo, B, 0, Cfg(), seed=7, trace=True)
            assert row["error"] is None, row["error"]
            assert row["total"] <= B
            parts = row["t_input"] + row["t_reasoning"] + row["t_coord"] + row["t_output"]
            assert parts == row["total"]
            if row["arch"] == "single":
                assert row["t_coord"] == 0 and row["cor"] == 0.0
            assert 0.0 <= row["score"] <= 1.0
            assert len(tr["events"]) == row["calls"], "one trace event per API call"


def test_hard_truncation_path_is_exercised(tasks):
    llm = MockLLM(overrun=1.0)
    rows = [run_instance(llm, t, "single_cot", 1000, 0, Cfg(), 1)[0] for t in tasks]
    assert sum(r["hard_truncations"] for r in rows) > 0
    assert all(r["total"] <= 1000 for r in rows)


def test_multi_agent_pays_coordination(tasks):
    llm = MockLLM()
    for topo in ("mas_seq", "mas_hier", "mas_debate"):
        row, _ = run_instance(llm, tasks[0], topo, 4000, 0, Cfg(), 3)
        assert row["t_coord"] > 0


def test_determinism_and_cache(tasks, tmp_path):
    a = run_instance(MockLLM(cache=ResponseCache(str(tmp_path / "c.sqlite"))), tasks[0], "mas_debate", 2000, 0, Cfg(), 5)[0]
    b = run_instance(MockLLM(cache=ResponseCache(str(tmp_path / "c.sqlite"))), tasks[0], "mas_debate", 2000, 0, Cfg(), 5)[0]
    assert b["cached_calls"] == b["calls"] > 0
    for k in ("final", "score", "total", "t_coord"):
        assert a[k] == b[k]


def test_stable_seed():
    assert stable_seed(0, "low-gsm-1", 2) == stable_seed(0, "low-gsm-1", 2)
    assert stable_seed(0, "low-gsm-1", 2) != stable_seed(0, "low-gsm-1", 1)


def test_resume_and_foreign_config(bench_path, tmp_path):
    out = str(tmp_path / "r.jsonl")
    kw = dict(topologies=["single_cot", "mas_seq"], budgets=[1000, 2000], trials=1, threads=4)
    s1 = run_grid(MockLLM(), bench_path, out, cfg=Cfg(), limit=7, log=lambda *a: None, **kw)
    assert s1["executed"] == 7
    s2 = run_grid(MockLLM(), bench_path, out, cfg=Cfg(), log=lambda *a: None, **kw)
    rows = read_rows(out)
    assert len(rows) == 7 + s2["executed"]
    keys = {(r["task_id"], r["topology"], r["budget"], r["trial"]) for r in rows}
    assert len(keys) == len(rows)
    with pytest.raises(RuntimeError):
        run_grid(MockLLM(), bench_path, out, cfg=Cfg(temperature=0.9), log=lambda *a: None, **kw)
    man = json.load(open(str(tmp_path / "r.manifest.json")))
    assert len(man["sessions"]) == 2 and man["bench_sha"]


def test_cfg_unknown_key():
    with pytest.raises(ValueError):
        Cfg.from_dict({"temprature": 0.1})
