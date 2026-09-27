"""Common abstractions for single- and multi-agent topologies.

A topology is a callable that consumes a task prompt and a
:class:`~src.accounting.token_tracker.TokenTracker` and returns an
:class:`AgentResult`.  The tracker is the single source of truth for the
isomorphic budget constraint: every LLM call and every inter-agent message
must be accounted against it, and the harness halts on
:class:`~src.accounting.token_tracker.BudgetExhausted`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ..accounting.token_tracker import TokenTracker


@dataclass
class AgentResult:
    """Terminal output of a topology run.

    Attributes:
        answer: The final synthesized answer string.
        tracker: The token ledger for this run (already fully accounted).
        n_calls: Number of LLM invocations made.
        metadata: Free-form per-topology diagnostics (e.g. debate rounds,
            subagent returns, vote distribution).
    """

    answer: str
    tracker: TokenTracker
    n_calls: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "answer": self.answer,
            "n_calls": self.n_calls,
            "tokens": self.tracker.to_dict(),
            "metadata": self.metadata,
        }


class Agent(ABC):
    """Base class for every topology under evaluation.

    Subclasses implement :meth:`run`.  The base class enforces the
    bookkeeping contract: the returned result must carry the same tracker
    that was passed in (so the harness can read the final ledger).
    """

    name: str = "abstract"

    @abstractmethod
    def run(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        """Execute the topology against ``prompt`` under ``tracker``'s budget."""
        raise NotImplementedError

    def __call__(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        return self.run(prompt, tracker)
