"""Agent Coordination Efficiency — EqualCompute-Bench.

Empirical benchmark for:
"When Does Teamwork Help? Task Decomposability as a Predictor of
Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets."

Core modules:
    core    — Isomorphic token ledger (Ledger), token counting, LLM/embedding client
    tasks   — 3-tier benchmark builder (D_low, D_med, D_high)
    agents  — 6 single- and multi-agent topologies under evaluation
    run     — Multithreaded grid evaluation runner
    analyze — Statistical synthesis (Wilcoxon tests, Pareto curves, COR vs. Acc)
"""

from .core import LLM, Ledger, Cfg, count_tokens, truncate_tokens, cost_usd
from .tasks import Task, build_benchmark
from .agents import run_instance, TOPOLOGIES

__version__ = "0.2.0"

__all__ = [
    "LLM",
    "Ledger",
    "Cfg",
    "count_tokens",
    "truncate_tokens",
    "cost_usd",
    "Task",
    "build_benchmark",
    "run_instance",
    "TOPOLOGIES",
]
