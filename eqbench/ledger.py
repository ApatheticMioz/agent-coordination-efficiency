"""Isomorphic token ledger (Eq. 1 of the proposal).

    Budget_total = T_input + T_reasoning + T_coord + T_output <= B

Two pools enforce the two-phase budget  B = B_delib + B_terminal :
  * ``delib``    : every normal agent turn (ingest + generation) draws from B_delib = B - B_terminal
  * ``terminal`` : the forced final-answer emission draws from the reserved B_terminal

Categories (what a token *is*) are independent of pools (where it is *paid from*): e.g. the
"FINAL ANSWER" line of a normal turn is category ``output`` but is paid from ``delib``.

Concurrency-safe hard ceiling.  An agent turn first ``reserve``s an upper bound on what it may
spend, then ``commit``s the actual charges (which must not exceed the reservation) and releases the
rest.  Because reservations are atomic, ``used + reserved <= capacity`` holds at all times even when
hierarchical workers or debaters run in parallel threads, so ``total() <= B`` is an invariant,
not a hope.  Any violation raises ``BudgetViolation`` (the run is then recorded as an error).

Marginal-ingest rule (identical for every topology):
  * generated tokens are charged once (reasoning | coord | output)
  * the first read of the task by anyone, and a single agent's own system prompt / harness
    instructions -> input
  * everything one agent sends to / assigns another (MAS role prompts, additional task copies,
    plans, handoffs, critiques, peer positions) -> coord      (so T_coord == 0 for single agents)
  * an agent re-reading its OWN prior context (KV-cache continuation) is free
"""
from __future__ import annotations

import threading
from collections import Counter

KINDS = ("input", "reasoning", "coord", "output")
POOLS = ("delib", "terminal")


class BudgetViolation(RuntimeError):
    pass


class Ledger:
    def __init__(self, B: int, B_terminal: int = 256):
        if B <= 0:
            raise ValueError("budget must be positive")
        self.B = int(B)
        self.B_terminal = int(min(B_terminal, B // 2))
        self.B_delib = self.B - self.B_terminal
        self.cap = {"delib": self.B_delib, "terminal": self.B_terminal}
        self.used = {p: 0 for p in POOLS}
        self.reserved = {p: 0 for p in POOLS}
        self.t = {k: 0 for k in KINDS}
        # provider-side telemetry (for cost/latency only; never used for budget decisions)
        self.api_prompt = 0
        self.api_completion = 0
        self.api_hidden_reasoning = 0
        self.calls = 0
        self.cached_calls = 0
        self.latency = 0.0
        self.events: list[dict] = []
        self._lock = threading.Lock()

    # ------------------------------------------------------------------ pools
    def remaining(self, pool: str = "delib") -> int:
        with self._lock:
            return max(0, self.cap[pool] - self.used[pool] - self.reserved[pool])

    def reserve(self, want: int, pool: str = "delib") -> int:
        """Atomically reserve up to ``want`` tokens; returns the granted amount (may be 0)."""
        with self._lock:
            avail = self.cap[pool] - self.used[pool] - self.reserved[pool]
            g = max(0, min(int(want), avail))
            self.reserved[pool] += g
            return g

    def commit(self, pool: str, granted: int, charges: dict | Counter, event: dict | None = None):
        """Charge actual spend (<= granted) and release the remainder of the reservation."""
        charges = {k: int(v) for k, v in dict(charges).items() if v}
        spent = sum(charges.values())
        bad = [k for k in charges if k not in KINDS]
        with self._lock:
            self.reserved[pool] -= granted
            if bad:
                raise BudgetViolation(f"unknown charge kinds {bad}")
            if any(v < 0 for v in charges.values()):
                raise BudgetViolation(f"negative charge {charges}")
            if spent > granted:
                raise BudgetViolation(f"spent {spent} > reserved {granted} in pool {pool}")
            self.used[pool] += spent
            for k, v in charges.items():
                self.t[k] += v
            if self.used[pool] > self.cap[pool] or self.total_unlocked() > self.B:
                raise BudgetViolation(f"pool {pool} over capacity: {self.used} / {self.cap}")
            if event is not None:
                ev = dict(event)
                ev.update(pool=pool, granted=granted, charges=charges)
                self.events.append(ev)

    def release(self, pool: str, granted: int):
        self.commit(pool, granted, {})

    # ------------------------------------------------------------- telemetry
    def record_api(self, prompt_tokens: int, completion_tokens: int, latency: float,
                   hidden_reasoning: int = 0, cached: bool = False):
        with self._lock:
            self.api_prompt += int(prompt_tokens or 0)
            self.api_completion += int(completion_tokens or 0)
            self.api_hidden_reasoning += int(hidden_reasoning or 0)
            self.calls += 1
            self.cached_calls += int(bool(cached))
            self.latency += float(latency or 0.0)

    # ---------------------------------------------------------------- totals
    def total_unlocked(self) -> int:
        return sum(self.t.values())

    def total(self) -> int:
        with self._lock:
            return self.total_unlocked()

    def delib_used(self) -> int:
        with self._lock:
            return self.used["delib"]

    def cor(self) -> float:
        """Coordination Overhead Ratio (Eq. 2): T_coord / Budget_total (realised)."""
        tot = self.total()
        return self.t["coord"] / tot if tot else 0.0

    def check_invariants(self):
        with self._lock:
            if any(self.reserved[p] != 0 for p in POOLS):
                raise BudgetViolation(f"dangling reservations {self.reserved}")
            if sum(self.used.values()) != self.total_unlocked():
                raise BudgetViolation("pool usage does not match category totals")
            if self.total_unlocked() > self.B:
                raise BudgetViolation(f"total {self.total_unlocked()} > B={self.B}")
