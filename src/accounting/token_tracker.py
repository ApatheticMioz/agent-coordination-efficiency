"""Isomorphic Token-Budget Accounting (Proposal Section 9.2).

The core methodological contribution of this project is a *strict global
accounting constraint* that eliminates the confound of prior multi-agent
studies (where "multi-agent wins" was driven by extra test-time compute,
not by coordination per se).

The isomorphic token-budget formula is:

    Budget_Total = T_input + T_reasoning + T_coordination + T_output <= B

where:
    T_input        -- user prompt tokens
    T_reasoning    -- model-internal chain-of-thought / thinking tokens
    T_coordination -- ALL inter-agent natural-language communication,
                      role-prompting headers, critique handoffs, and
                      serialization overhead.  For single-agent baselines
                      T_coordination is identically 0.
    T_output       -- final synthesized answer tokens

Budget Enforcement Protocol (for a target budget B):
    * Single-Agent Baseline:  B - T_input tokens are allocated entirely to
      extended internal reasoning (test-time compute scaling) or to k
      parallel self-consistency paths whose cumulative sum equals B.
    * Multi-Agent System:     the orchestrator logs every token exchanged
      between agents (T_coordination).  Once the cumulative sum reaches B,
      execution halts and the final agent must emit the terminal answer
      using the remaining headroom.

This module provides the runtime instrumentation that enforces the
constraint and produces the per-component token ledger consumed by the
evaluation metrics (see ``src/evaluation/metrics.py``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


class BudgetExhausted(RuntimeError):
    """Raised when a token allocation would exceed the total budget B."""

    def __init__(self, component: str, requested: int, remaining: int):
        self.component = component
        self.requested = requested
        self.remaining = remaining
        super().__init__(
            f"Budget exhausted: requested {requested} tokens for "
            f"'{component}' but only {remaining} remain."
        )


@dataclass
class TokenBudget:
    """A fixed total compute budget B (in tokens).

    The budget is the *sole* controlled resource axis: every configuration
    (single- or multi-agent) is run against the identical B so that any
    performance delta can be attributed to the *organization of work*
    rather than to raw resource scaling.
    """

    total: int

    def __post_init__(self) -> None:
        if self.total <= 0:
            raise ValueError(f"Budget must be positive, got {self.total}")


@dataclass
class TokenTracker:
    """Per-run token ledger enforcing the isomorphic budget constraint.

    Components mirror the four terms of the Section 9.2 formula.  For a
    single-agent baseline the ``coordination`` component is never
    incremented (T_coordination == 0 by definition).

    The tracker is *strict*: any allocation that would push the cumulative
    total past ``budget.total`` raises :class:`BudgetExhausted`, at which
    point the harness must halt and force the terminal answer from the
    remaining headroom (per the enforcement protocol).
    """

    budget: TokenBudget
    input: int = 0
    reasoning: int = 0
    coordination: int = 0
    output: int = 0
    # Optional per-message ledger for the coordination component, so the
    # Coordination Overhead Ratio (COR) can be computed from the raw
    # inter-agent message set M.
    messages: List[Dict[str, int]] = field(default_factory=list)

    # ------------------------------------------------------------------ #
    # Accounting
    # ------------------------------------------------------------------ #
    @property
    def total(self) -> int:
        """Budget_Total = T_input + T_reasoning + T_coordination + T_output."""
        return self.input + self.reasoning + self.coordination + self.output

    @property
    def remaining(self) -> int:
        """Remaining headroom: B - Budget_Total (clamped at 0)."""
        return max(0, self.budget.total - self.total)

    @property
    def is_exhausted(self) -> bool:
        return self.total >= self.budget.total

    def _add(self, component: str, tokens: int) -> None:
        if tokens < 0:
            raise ValueError(f"token count for '{component}' must be >= 0")
        if self.total + tokens > self.budget.total:
            raise BudgetExhausted(component, tokens, self.remaining)
        setattr(self, component, getattr(self, component) + tokens)

    # ------------------------------------------------------------------ #
    # Component allocators (one per term of the formula)
    # ------------------------------------------------------------------ #
    def add_input(self, tokens: int) -> None:
        """Account user prompt tokens (T_input)."""
        self._add("input", tokens)

    def add_reasoning(self, tokens: int) -> None:
        """Account model-internal thinking / chain-of-thought tokens."""
        self._add("reasoning", tokens)

    def add_output(self, tokens: int) -> None:
        """Account final synthesized answer tokens (T_output)."""
        self._add("output", tokens)

    def add_coordination(self, tokens: int, sender: str = "", receiver: str = "") -> None:
        """Account one inter-agent message (part of T_coordination).

        Records the message in the ledger so COR can be recomputed from
        the raw message set M = {m_1, ..., m_|M|}.
        """
        self._add("coordination", tokens)
        self.messages.append(
            {"sender": len(sender), "receiver": len(receiver), "tokens": tokens}
        )

    # ------------------------------------------------------------------ #
    # Reporting
    # ------------------------------------------------------------------ #
    def breakdown(self) -> Dict[str, int]:
        """Return the four-term ledger as a dict (for JSON telemetry)."""
        return {
            "input": self.input,
            "reasoning": self.reasoning,
            "coordination": self.coordination,
            "output": self.output,
            "total": self.total,
            "budget": self.budget.total,
            "remaining": self.remaining,
        }

    def to_dict(self) -> Dict:
        d = self.breakdown()
        d["n_messages"] = len(self.messages)
        return d


def make_tracker(budget: int) -> TokenTracker:
    """Convenience constructor: build a tracker for a target budget B."""
    return TokenTracker(budget=TokenBudget(total=budget))
