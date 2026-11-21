import random
import threading

import pytest

from eqbench.ledger import BudgetViolation, Ledger
from eqbench.tokens import count_tokens, tail_tokens, truncate_tokens


def test_two_pools():
    L = Ledger(1000, 256)
    assert L.B_delib == 744 and L.B_terminal == 256
    g = L.reserve(5000)
    assert g == 744
    L.commit("delib", g, {"input": 100, "reasoning": 500})
    assert L.remaining() == 144
    t = L.reserve(999, "terminal")
    assert t == 256
    L.commit("terminal", t, {"output": 10})
    L.check_invariants()
    assert L.total() == 610


def test_overspend_rejected():
    L = Ledger(1000)
    g = L.reserve(100)
    with pytest.raises(BudgetViolation):
        L.commit("delib", g, {"reasoning": 101})


def test_unknown_kind_rejected():
    L = Ledger(1000)
    g = L.reserve(10)
    with pytest.raises(BudgetViolation):
        L.commit("delib", g, {"thinking": 5})


def test_concurrent_reservations_never_exceed_budget():
    L = Ledger(5000, 256)

    def worker(seed):
        rng = random.Random(seed)
        for _ in range(200):
            g = L.reserve(rng.randint(1, 300))
            spend = rng.randint(0, g)
            L.commit("delib", g, {"coord": spend // 2, "reasoning": spend - spend // 2})

    ts = [threading.Thread(target=worker, args=(i,)) for i in range(16)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    L.check_invariants()
    assert L.total() <= L.B_delib


@pytest.mark.parametrize("n", [0, 1, 5, 37, 200])
def test_truncate_and_tail_bounds(n):
    text = "The quick brown fox, jumps over 12,345 lazy dogs! " * 40 + "ünïcødé ✓ 日本語"
    assert count_tokens(truncate_tokens(text, n)) <= n
    assert count_tokens(tail_tokens(text, n)) <= n
    if n >= count_tokens(text):
        assert truncate_tokens(text, n) == text
