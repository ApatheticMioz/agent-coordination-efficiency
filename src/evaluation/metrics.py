"""Analytical metrics (Proposal Section 11).

Implements the three metrics defined in the proposal:

    11.1  Task Accuracy (Acc)
    11.2  Coordination Overhead Ratio (COR)
    11.3  Semantic Representation Drift (Delta S)

plus the Pareto-efficiency bookkeeping used to plot Token-Accuracy curves
(Section 11.4).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

from ..accounting.token_tracker import TokenTracker


# ------------------------------------------------------------------------ #
# 11.2  Coordination Overhead Ratio (COR)
# ------------------------------------------------------------------------ #
def coordination_overhead_ratio(tracker: TokenTracker) -> float:
    """COR = T_coordination / Budget_Total.

    A higher COR means a larger fraction of the compute budget was
    squandered on inter-agent coordination rather than substantive problem
    solving.  For single-agent baselines T_coordination == 0, so COR == 0.

    Returns 0.0 when the total budget is zero (degenerate guard).
    """
    total = tracker.total
    if total == 0:
        return 0.0
    return tracker.coordination / total


# ------------------------------------------------------------------------ #
# 11.1  Task Accuracy (Acc)
# ------------------------------------------------------------------------ #
def exact_match(predicted: str, gold: str) -> float:
    """GSM8K-style exact string/numeric match (1.0 / 0.0)."""
    return 1.0 if _normalize(predicted) == _normalize(gold) else 0.0


def token_f1(predicted: str, gold: str) -> float:
    """HotpotQA-style token-level F1."""
    pred_tokens = _normalize(predicted).split()
    gold_tokens = _normalize(gold).split()
    if not pred_tokens or not gold_tokens:
        return 0.0
    common = _multiset_intersect(pred_tokens, gold_tokens)
    if not common:
        return 0.0
    precision = len(common) / len(pred_tokens)
    recall = len(common) / len(gold_tokens)
    return 2 * precision * recall / (precision + recall)


def classification_accuracy(predictions: Sequence[str], golds: Sequence[str]) -> float:
    """FEVER-style per-claim classification accuracy over a batch."""
    if not golds or len(predictions) != len(golds):
        raise ValueError("predictions and golds must be non-empty and equal length")
    correct = sum(1 for p, g in zip(predictions, golds) if p == g)
    return correct / len(golds)


def _normalize(s: str) -> str:
    return " ".join(s.lower().strip().split())


def _multiset_intersect(a: List[str], b: List[str]) -> List[str]:
    from collections import Counter

    ca, cb = Counter(a), Counter(b)
    return list((ca & cb).elements())


# ------------------------------------------------------------------------ #
# 11.3  Semantic Representation Drift (Delta S)
# ------------------------------------------------------------------------ #
def semantic_drift(
    context_embeddings: Sequence[Sequence[float]],
    handoff_embeddings: Sequence[Sequence[float]],
) -> float:
    """Delta S_t = 1.0 - CosineSim(E(Context_t), E(Handoff_{t->t+1})).

    Measures semantic representation drift across agent handoffs in a
    sequential pipeline (the Data Processing Inequality test).  Returns the
    mean cosine *distance* over the paired (context, handoff) embedding
    sequences.  A value near 0.0 means the handoff preserves the upstream
    context (lossless); a value near 1.0 indicates total information loss.
    """
    if len(context_embeddings) != len(handoff_embeddings):
        raise ValueError("context and handoff embedding sequences must align")
    if not context_embeddings:
        return 0.0
    drifts = [
        1.0 - _cosine(c, h)
        for c, h in zip(context_embeddings, handoff_embeddings)
    ]
    return sum(drifts) / len(drifts)


def _cosine(u: Sequence[float], v: Sequence[float]) -> float:
    if len(u) != len(v):
        raise ValueError("embedding dimension mismatch")
    dot = sum(a * b for a, b in zip(u, v))
    nu = sum(a * a for a in u) ** 0.5
    nv = sum(b * b for b in v) ** 0.5
    if nu == 0.0 or nv == 0.0:
        return 0.0
    return dot / (nu * nv)


# ------------------------------------------------------------------------ #
# 11.4  Pareto-efficiency bookkeeping
# ------------------------------------------------------------------------ #
@dataclass
class ParetoPoint:
    """One point on a Token-Accuracy Pareto curve.

    x = total token budget B, y = task accuracy Acc, tagged with the
    topology and tier so curves can be grouped and compared.
    """

    budget: int
    accuracy: float
    topology: str
    tier: str
    cor: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "budget": self.budget,
            "accuracy": self.accuracy,
            "topology": self.topology,
            "tier": self.tier,
            "cor": self.cor,
        }


def build_pareto_curve(
    points: Sequence[ParetoPoint],
) -> List[ParetoPoint]:
    """Return the Pareto frontier (max accuracy for each budget) sorted by
    ascending budget, ready for plotting."""
    by_budget: Dict[int, float] = {}
    for p in points:
        by_budget[p.budget] = max(by_budget.get(p.budget, 0.0), p.accuracy)
    frontier = []
    best = -1.0
    for budget in sorted(by_budget):
        acc = by_budget[budget]
        if acc >= best:
            frontier.append(
                ParetoPoint(
                    budget=budget,
                    accuracy=acc,
                    topology=next(p.topology for p in points if p.budget == budget),
                    tier=next(p.tier for p in points if p.budget == budget),
                )
            )
            best = acc
    return frontier
