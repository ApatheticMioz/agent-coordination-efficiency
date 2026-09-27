"""Multi-agent topologies (Proposal Section 9.3, item 2).

Every inter-agent message is accounted against the shared tracker's
``coordination`` component (T_coordination).  When the cumulative budget
B is exhausted, the harness halts and forces the terminal answer from the
remaining headroom (Section 9.2 enforcement protocol).
"""

from __future__ import annotations

from typing import List

from ..accounting.token_tracker import BudgetExhausted, TokenTracker
from .base import Agent, AgentResult
from .single_agent import LLMClient


class SequentialPipeline(Agent):
    """Topology A: Decomposer -> Worker -> Verifier.

    Each handoff serializes the upstream agent's output into the next
    agent's prompt; the serialized message tokens are T_coordination.
    """

    name = "multi_sequential"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        n_calls = 0
        try:
            # Stage 1: Decomposer
            r1 = self.llm.complete(prompt, max_tokens=tracker.remaining)
            tracker.add_input(len(prompt))
            tracker.add_reasoning(r1.reasoning_tokens)
            tracker.add_output(r1.output_tokens)
            n_calls += 1

            # Handoff 1: Decomposer -> Worker
            tracker.add_coordination(len(r1.text), sender="decomposer", receiver="worker")

            # Stage 2: Worker
            r2 = self.llm.complete(r1.text, max_tokens=tracker.remaining)
            tracker.add_reasoning(r2.reasoning_tokens)
            tracker.add_output(r2.output_tokens)
            n_calls += 1

            # Handoff 2: Worker -> Verifier
            tracker.add_coordination(len(r2.text), sender="worker", receiver="verifier")

            # Stage 3: Verifier (terminal answer)
            r3 = self.llm.complete(r2.text, max_tokens=tracker.remaining)
            tracker.add_reasoning(r3.reasoning_tokens)
            tracker.add_output(r3.output_tokens)
            n_calls += 1
            answer = r3.text
        except BudgetExhausted as exc:
            # Enforcement protocol: halt and emit terminal answer from
            # remaining headroom.
            answer = self._forced_terminal(tracker, exc)
            n_calls += 1

        return AgentResult(
            answer=answer,
            tracker=tracker,
            n_calls=n_calls,
            metadata={"topology": "sequential", "stages": 3},
        )

    def _forced_terminal(self, tracker: TokenTracker, exc: BudgetExhausted) -> str:
        r = self.llm.complete(
            "Emit the final answer using only the remaining budget.",
            max_tokens=max(1, tracker.remaining),
        )
        tracker.add_output(r.output_tokens)
        return r.text


class HierarchicalRouter(Agent):
    """Topology B: Coordinator decomposes, M subagents work in parallel,
    Coordinator aggregates intermediate returns."""

    name = "multi_hierarchical"

    def __init__(self, llm: LLMClient, n_subagents: int = 3) -> None:
        self.llm = llm
        self.n_subagents = n_subagents

    def run(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        n_calls = 0
        try:
            # Coordinator: decomposition
            r0 = self.llm.complete(prompt, max_tokens=tracker.remaining)
            tracker.add_input(len(prompt))
            tracker.add_reasoning(r0.reasoning_tokens)
            tracker.add_output(r0.output_tokens)
            n_calls += 1

            sub_returns: List[str] = []
            for i in range(self.n_subagents):
                # Dispatch: Coordinator -> subagent i
                tracker.add_coordination(len(r0.text), sender="coordinator", receiver=f"subagent_{i}")
                ri = self.llm.complete(r0.text, max_tokens=tracker.remaining)
                tracker.add_reasoning(ri.reasoning_tokens)
                tracker.add_output(ri.output_tokens)
                n_calls += 1
                # Return: subagent i -> Coordinator
                tracker.add_coordination(len(ri.text), sender=f"subagent_{i}", receiver="coordinator")
                sub_returns.append(ri.text)

            # Aggregation: Coordinator -> terminal answer
            r_agg = self.llm.complete("\n".join(sub_returns), max_tokens=tracker.remaining)
            tracker.add_reasoning(r_agg.reasoning_tokens)
            tracker.add_output(r_agg.output_tokens)
            n_calls += 1
            answer = r_agg.text
        except BudgetExhausted as exc:
            answer = self._forced_terminal(tracker, exc)
            n_calls += 1

        return AgentResult(
            answer=answer,
            tracker=tracker,
            n_calls=n_calls,
            metadata={"topology": "hierarchical", "n_subagents": self.n_subagents},
        )

    def _forced_terminal(self, tracker: TokenTracker, exc: BudgetExhausted) -> str:
        r = self.llm.complete(
            "Emit the final answer using only the remaining budget.",
            max_tokens=max(1, tracker.remaining),
        )
        tracker.add_output(r.output_tokens)
        return r.text


class MultiAgentDebate(Agent):
    """Topology C: decentralized debate among specialized persona agents
    in structured rounds until consensus or budget B is exhausted."""

    name = "multi_debate"

    def __init__(self, llm: LLMClient, n_agents: int = 3, max_rounds: int = 3) -> None:
        self.llm = llm
        self.n_agents = n_agents
        self.max_rounds = max_rounds

    def run(self, prompt: str, tracker: TokenTracker) -> AgentResult:
        n_calls = 0
        answer = ""
        rounds = 0
        try:
            for round_idx in range(self.max_rounds):
                rounds = round_idx + 1
                for a in range(self.n_agents):
                    # Broadcast: every agent receives the current transcript
                    tracker.add_coordination(len(prompt), sender="transcript", receiver=f"agent_{a}")
                    r = self.llm.complete(prompt, max_tokens=tracker.remaining)
                    tracker.add_reasoning(r.reasoning_tokens)
                    tracker.add_output(r.output_tokens)
                    n_calls += 1
                    prompt = prompt + "\n" + r.text  # append to transcript
                # Consensus check (stub): stop if all agents agree.
                if self._consensus_reached():
                    break
            answer = prompt  # terminal answer = final transcript (stub)
        except BudgetExhausted as exc:
            # Budget exhausted mid-debate: final agent emits terminal answer
            # from remaining headroom.
            r = self.llm.complete(
                "Emit the final answer using only the remaining budget.",
                max_tokens=max(1, tracker.remaining),
            )
            tracker.add_output(r.output_tokens)
            n_calls += 1
            answer = r.text

        return AgentResult(
            answer=answer,
            tracker=tracker,
            n_calls=n_calls,
            metadata={"topology": "debate", "rounds": rounds, "n_agents": self.n_agents},
        )

    def _consensus_reached(self) -> bool:
        """Stub consensus predicate; the real harness compares agent outputs."""
        return False
