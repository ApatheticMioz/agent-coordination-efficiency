#!/usr/bin/env python3
"""Command-line evaluation runner (stub).

Drives the isomorphic token-budget experiment: for each (tier, topology,
budget) configuration, load a benchmark instance, run the topology under a
strict TokenTracker, score the result, and emit a JSONL telemetry row.

Usage:
    python scripts/run_experiments.py \
        --tier sequential \
        --topology single_extended_cot \
        --budgets 1000 2000 4000 8000 \
        --n-trials 3 \
        --out results/sequential_single_extended_cot.jsonl

The runner is a *stub*: the LLM client and instance loader are injected as
placeholders so the accounting/metrics pipeline can be exercised end-to-end
before the real API/local model client is wired in.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

# Make the project root importable when run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.accounting.token_tracker import BudgetExhausted, TokenBudget, make_tracker
from src.agents import (
    ExtendedCoTAgent,
    SelfConsistencyAgent,
    SequentialPipeline,
    HierarchicalRouter,
    MultiAgentDebate,
)
from src.evaluation.metrics import (
    coordination_overhead_ratio,
    exact_match,
    token_f1,
    classification_accuracy,
)

TOPOLOGIES = {
    "single_extended_cot": ExtendedCoTAgent,
    "single_self_consistency": SelfConsistencyAgent,
    "multi_sequential": SequentialPipeline,
    "multi_hierarchical": HierarchicalRouter,
    "multi_debate": MultiAgentDebate,
}

TIER_SCORERS = {
    "sequential": exact_match,
    "multi_criteria": lambda p, g: 0.0,  # rubric_aggregate (stub)
    "parallel": classification_accuracy,
}


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Equal-compute-budget evaluation runner")
    p.add_argument("--tier", required=True, choices=["sequential", "multi_criteria", "parallel"])
    p.add_argument("--topology", required=True, choices=list(TOPOLOGIES))
    p.add_argument("--budgets", type=int, nargs="+", default=[1000, 2000, 4000, 8000])
    p.add_argument("--n-trials", type=int, default=3)
    p.add_argument("--instances", type=Path, default=None,
                   help="Path to a JSONL file of benchmark instances.")
    p.add_argument("--out", type=Path, required=True, help="Output JSONL path.")
    return p.parse_args(argv)


def load_instances(path: Optional[Path]) -> List[dict]:
    """Load benchmark instances from a JSONL file (stub loader)."""
    if path is None or not path.exists():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def run_configuration(
    topology_name: str,
    instance: dict,
    budget: int,
    llm,
) -> dict:
    """Run one (topology, instance, budget) configuration and return a telemetry row."""
    tracker = make_tracker(budget)
    agent = TOPOLOGIES[topology_name](llm)
    try:
        result = agent(instance["prompt"], tracker)
        status = "ok"
    except BudgetExhausted as exc:
        # Enforcement protocol: the topology already emitted a forced
        # terminal answer; record the exhaustion event.
        result = agent._forced_terminal(tracker, exc) if hasattr(agent, "_forced_terminal") else None
        status = "budget_exhausted"

    scorer = TIER_SCORERS.get(instance.get("tier", "sequential"), exact_match)
    accuracy = 0.0
    if result is not None:
        try:
            accuracy = scorer(result.answer, instance.get("ground_truth", {}).get("answer", ""))
        except Exception:
            accuracy = 0.0

    return {
        "topology": topology_name,
        "tier": instance.get("tier"),
        "instance_id": instance.get("instance_id"),
        "budget": budget,
        "status": status,
        "accuracy": accuracy,
        "cor": coordination_overhead_ratio(tracker),
        "tokens": tracker.to_dict(),
        "n_calls": result.n_calls if result is not None else 0,
    }


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    instances = load_instances(args.instances)
    if not instances:
        print("No instances loaded; emitting empty result set.", file=sys.stderr)

    # Placeholder LLM client — replaced by the real API/local client.
    llm = _StubLLMClient()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as out:
        for budget in args.budgets:
            for trial in range(args.n_trials):
                for i, instance in enumerate(instances):
                    row = run_configuration(args.topology, instance, budget, llm)
                    row["trial"] = trial
                    out.write(json.dumps(row) + "\n")
    print(f"Wrote results to {args.out}")
    return 0


class _StubLLMClient:
    """Deterministic placeholder client for pipeline testing only."""

    def complete(self, prompt: str, max_tokens: int):
        from src.agents.single_agent import LLMResponse

        # Emit a small, deterministic response so the budget accounting is
        # exercised without a real model call.
        text = "stub-answer"
        return LLMResponse(text=text, reasoning_tokens=10, output_tokens=5)


if __name__ == "__main__":
    raise SystemExit(main())
