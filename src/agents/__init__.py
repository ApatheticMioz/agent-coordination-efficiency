"""Agent topologies under evaluation (Proposal Section 9.3).

All topologies share the identical underlying LLM engine and the identical
total token budget B; only the *organization of work* varies.

Single-Agent Baselines:
    * Baseline 1 (Extended CoT): monolithic agent with an explicit thinking
      budget (B - T_input allocated to internal reasoning).
    * Baseline 2 (Self-Consistency / Best-of-N): N independent single-agent
      reasoning paths sampled up to equal budget B, aggregated by majority
      vote.

Multi-Agent Topologies:
    * Topology A (Sequential Pipeline): Decomposer -> Worker -> Verifier.
    * Topology B (Hierarchical Router/Delegator): a central Coordinator
      decomposes the task, dispatches subgoals to M parallel subagents, and
      aggregates intermediate returns.
    * Topology C (Decentralized Multi-Agent Debate): multiple specialized
      persona agents debate in structured rounds until consensus or budget
      B is exhausted.
"""

from .base import Agent, AgentResult
from .single_agent import ExtendedCoTAgent, SelfConsistencyAgent
from .multi_agent import (
    SequentialPipeline,
    HierarchicalRouter,
    MultiAgentDebate,
)

__all__ = [
    "Agent",
    "AgentResult",
    "ExtendedCoTAgent",
    "SelfConsistencyAgent",
    "SequentialPipeline",
    "HierarchicalRouter",
    "MultiAgentDebate",
]
