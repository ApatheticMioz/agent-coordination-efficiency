import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def bench_path(tmp_path_factory):
    from eqbench.fixtures import write_fixture_data
    from eqbench.tasks import build_benchmark, save_benchmark

    d = tmp_path_factory.mktemp("bench")
    data = write_fixture_data(str(d / "data"))
    b = build_benchmark(["low", "med", "high"], 4, 0, data, fever_k=3)
    p = str(d / "bench.jsonl")
    save_benchmark(b, p, {"fixture": True})
    return p


@pytest.fixture(scope="session")
def tasks(bench_path):
    from eqbench.tasks import load_benchmark

    return load_benchmark(bench_path)[0]
