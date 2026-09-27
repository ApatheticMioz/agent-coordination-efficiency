"""Single-agent baselines (Proposal Section 9.3, item 1).

Both baselines use the *entire* remaining budget (B - T_input) for internal
computation, so T_coordination == 0 by construction.  This is the control
condition against which every multi-agent topology is compared.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

from ..accounting.token_tracker import TokenTracker
from .base import Agent, AgentResult


class ExtendedCoTAgent(Agent):
    """Baseline 1: monolithic agent with an explicit thinking budget.

    The single LLM call is allowed to spend up to (B - T_input) tokens on
    internal chain-of-thought before emitting the terminal answer.
    """

    name = "single_extended_cot"

    def __init__(self, llm: "LLMClient") -> None:
        self.llm = llm

    def run(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        tracker.add_input(len(prompt))
        # One LLM call: reasoning tokens + output tokens, both drawn from
        # the remaining headroom.  The client is responsible for reporting
        # exact usage from provider metadata.
        response = self.llm.complete(prompt, max_tokens=tracker.remaining)
        tracker.add_reasoning(response.reasoning_tokens)
        tracker.add_output(response.output_tokens)
        return AgentResult(
            answer=response.text,
            tracker=tracker,
            n_calls=1,
            metadata={"mode": "extended_cot"},
        )


class SelfConsistencyAgent(Agent):
    """Baseline 2: N independent single-agent paths, majority-vote aggregate.

    The N paths share the budget: each path is capped so the cumulative
    sum of (reasoning + output) across all paths equals B - T_input.
    """

    name = "single_self_consistency"

    def __init__(self, llm: "LLMClient", n_paths: int = 5) -> None:
        self.llm = llm
        self.n_paths = n_paths

    def run(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        tracker.add_input(len(prompt))
        per_path_budget = tracker.remaining // self.n_paths
        votes: List[str] = []
        for _ in range(self.n_paths):
            sub = TokenTracker(budget=tracker.budget)
            # NOTE: in the real harness each path gets its own sub-tracker
            # whose allocations are folded back into the parent ledger.
            response = self.llm.complete(prompt, max_tokens=per_path_budget)
            sub.add_reasoning(response.reasoning_tokens)
            sub.add_output(response.output_tokens)
            tracker.add_reasoning(response.reasoning_tokens)
            tracker.add_output(response.output_tokens)
            votes.append(response.text)
        answer = _majority_vote(votes)
        return AgentResult(
            answer=answer,
            tracker=tracker,
            n_calls=self.n_paths,
            metadata={"mode": "self_consistency", "n_paths": self.n_paths},
        )


def _majority_vote(votes: List[str]) -> str:
    """Simple majority vote over terminal answers (stub aggregation)."""
    if not votes:
        return ""
    counts: dict = {}
    for v in votes:
        counts[v] = counts.get(v, 0) + 1
    return max(counts.items(), key=lambda kv: kv[1])[0]


@dataclass
class LLMResponse:
    """Provider response with exact usage metadata (Section 10.2 telemetry)."""

    text: str
    reasoning_tokens: int = 0
    output_tokens: int = 0


class LLMClient(ABC):
    """Interface for the underlying LLM engine.

    The concrete implementation (API or local) is injected by the harness
    (see ``scripts/run_experiments.py``).  The same client instance is
    shared by every topology so that model choice is *not* a free variable.
    """

    @abstractmethod
    def complete(self, prompt: str, max_tokens: int) -> LLMResponse:
        """One LLM invocation; must report exact token usage."""
        raise NotImplementedError
