import json

import pytest

from eqbench.tasks import DIMS, GSM8K, Fever, Hotpot, Rubric, load_benchmark, run_tests


def test_gsm8k_extract_score():
    t = GSM8K("g", "q", gold="1234", hint="")
    assert t.score(t.extract("blah\nFINAL ANSWER: $1,234")) == 1.0
    assert t.score(t.extract("FINAL ANSWER: 1234.0 apples")) == 1.0
    assert t.score(t.extract("Final answer - −5")) == 0.0
    assert t.extract("\\boxed{1234}") == repr(1234.0)
    assert t.extract("no answer here\nreally") is None
    assert t.score(None) == 0.0


def test_hotpot_f1():
    t = Hotpot("h", "q", gold="The Czech Republic")
    assert t.score(t.extract("FINAL ANSWER: Czech Republic.")) == 1.0
    assert 0 < t.score("the Republic") < 1
    y = Hotpot("h", "q", gold="yes")
    assert y.score("no") == 0.0 and y.score("Yes") == 1.0


def test_rubric_extract_variants():
    t = Rubric("r", "s", [d for d in DIMS], {d: "PASS" for d in DIMS})
    j = 'FINAL ANSWER: {"correctness":"PASS","security":"FAIL","efficiency":"PASS","documentation":"PASS"}'
    assert t.score(t.extract(j)) == 0.75
    loose = "FINAL ANSWER: correctness=pass, security: PASS, efficiency = Pass, documentation: pass"
    assert t.score(t.extract(loose)) == 1.0
    assert t.extract("FINAL ANSWER: correctness PASS") is None
    assert t.assemble_from_parts({0: "PASS", 1: "PASS", 2: "FAIL", 3: "PASS"}) is not None
    assert t.assemble_from_parts({0: "PASS"}) is None


def test_fever_extract_variants():
    t = Fever("f", "s", ["a", "b", "c"], ["SUPPORTS", "REFUTES", "NOT ENOUGH INFO"])
    assert t.score(t.extract('FINAL ANSWER: ["SUPPORTS","REFUTES","NOT ENOUGH INFO"]')) == 1.0
    assert t.score(t.extract("FINAL ANSWER: supported, refuted, NEI")) == 1.0
    assert t.score(t.extract("FINAL ANSWER: SUPPORTS, NOT ENOUGH INFORMATION, REFUTES")) == pytest.approx(1 / 3)
    assert t.extract("FINAL ANSWER: SUPPORTS") is None
    assert t.score(t.extract("PART 1: SUPPORTS\nPART 2: REFUTES\nPART 3: NEI")) == 1.0
    v = t.vote([json.dumps(["SUPPORTS"] * 3), json.dumps(["REFUTES"] * 3), json.dumps(["SUPPORTS", "REFUTES", "REFUTES"])])
    assert json.loads(v) == ["SUPPORTS", "REFUTES", "REFUTES"]


def test_rubric_labels_are_execution_verified(tasks):
    from eqbench.fixtures import HUMANEVAL

    rows = {r["task_id"].replace("/", "_"): r for r in HUMANEVAL}
    med = [t for t in tasks if t.kind == "rubric"]
    assert med
    for t in med:
        r = rows[t.id[len("med-"):]]
        src = t.shared.split("```python\n")[1].split("\n```")[0]
        assert run_tests(src, r["test"], r["entry_point"]) == (t.gold["correctness"] == "PASS")
        assert ("os.system" in src) == (t.gold["security"] == "FAIL")
        assert ("_waste" in src) == (t.gold["efficiency"] == "FAIL")


def test_security_defect_never_executes_shell(tmp_path):
    marker = tmp_path / "pwned"
    src = f"import os\ndef f(x):\n    os.system('touch {marker}')\n    return x\n"
    assert run_tests(src, "def check(g):\n    assert g(1) == 1\n", "f")
    assert not marker.exists()


def test_benchmark_freeze_detects_tampering(bench_path, tmp_path):
    tasks, meta = load_benchmark(bench_path)
    assert len(tasks) == meta["n_tasks"]
    bad = tmp_path / "b.jsonl"
    bad.write_bytes(open(bench_path, "rb").read().replace(b"Solve", b"Solv3", 1))
    (tmp_path / "b.jsonl.meta.json").write_text(open(bench_path + ".meta.json").read())
    with pytest.raises(ValueError):
        load_benchmark(str(bad))


def test_roundtrip(tasks):
    from eqbench.tasks import Task

    for t in tasks:
        u = Task.from_dict(t.to_dict())
        assert u.full_prompt() == t.full_prompt() and u.gold == t.gold and type(u) is type(t)
