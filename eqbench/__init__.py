"""EqualCompute-Bench: multi- vs single-agent LLM systems under isomorphic token budgets.

Benchmark harness for "When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent
LLM Coordination Efficiency Under Equal Compute Budgets".

Modules
    tokens    canonical tokenizer (one tokenizer for every budget decision)
    ledger    concurrency-safe two-pool token ledger (Eq. 1), COR (Eq. 2)
    llm       OpenAI-compatible client, response cache, offline mock
    tasks     3-tier benchmark (D_low, D_med, D_high), freeze/load with SHA-256
    agents    6 topologies (3 single-agent, 3 multi-agent)
    runner    resumable grid runner with manifest and traces
    analysis  statistics, hypothesis tests, figures, LaTeX tables
    cli       ``python -m eqbench {build,run,analyze,audit,smoke}``
"""
__version__ = "1.0.0"

from .config import Cfg, TIER_D  # noqa: E402
from .ledger import Ledger, BudgetViolation  # noqa: E402
from .tokens import count_tokens, truncate_tokens, tokenizer_info  # noqa: E402

__all__ = ["Cfg", "TIER_D", "Ledger", "BudgetViolation", "count_tokens", "truncate_tokens", "tokenizer_info",
           "__version__"]
