"""Experiment configuration. Every knob that shapes a topology lives here so the manifest records it
and the config hash keys resumable results (changing any knob = a different experiment)."""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, fields


@dataclass(frozen=True)
class Cfg:
    # sampling (proposal: tau = 0.2)
    temperature: float = 0.2
    temp_diverse: float = 0.7          # Best-of-N samples and debate round 0 need diversity
    temp_debate_later: float = 0.2     # debate rounds >= 1 (convergence)
    temp_terminal: float = 0.0

    # two-phase budget
    b_terminal: int = 256              # reserved forced-answer budget (proposal Sec. 8.2)
    min_gen: int = 24                  # a turn that cannot generate >= min_gen tokens is starved

    # single-agent baselines
    bon_max_n: int = 16                # Best-of-N: N = min(bon_max_n, avail // bon_sample_tokens)
    bon_sample_tokens: int = 350
    reflect_rounds: int = 3
    reflect_first_frac: float = 0.5    # share of remaining budget for the first attempt
    reflect_round_frac: float = 0.6    # share of remaining budget per reflection round

    # multi-agent topologies
    handoff_tokens: int = 100          # requested handoff length (prompted, not truncated)
    handoff_fallback_tokens: int = 150 # if no <handoff> tag: receiver gets the sender's last k tokens
    seq_decomp_frac: float = 0.25
    seq_decomp_max_out: int = 160
    seq_verifier_frac: float = 0.25
    seq_verifier_extra: int = 300
    max_workers: int = 5
    hier_coord_frac: float = 0.25
    hier_coord_max_out: int = 200
    hier_agg_reserve_frac: float = 0.20
    hier_agg_reserve_max: int = 600
    debate_agents: int = 3
    debate_rounds: int = 2
    debate_max_out: int = 0            # 0 = no per-turn cap beyond the agent's equal budget share

    # forced answer
    terminal_context_tokens: int = 1500  # tail of the agent's own reasoning shown to the terminal call

    # telemetry
    drift: bool = False                # embedding semantic drift per handoff (DPI proxy, Sec. 10.3)

    def to_dict(self) -> dict:
        return asdict(self)

    def hash(self) -> str:
        d = {k: v for k, v in self.to_dict().items() if k not in ("drift",)}  # telemetry-only knobs
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:12]

    @classmethod
    def from_dict(cls, d: dict | None) -> "Cfg":
        d = d or {}
        names = {f.name for f in fields(cls)}
        unknown = set(d) - names
        if unknown:
            raise ValueError(f"unknown Cfg keys: {sorted(unknown)}")
        return cls(**d)


# Nominal decomposability D = |independent subtasks| / |subtasks| (proposal Eq. 3 / Appendix B.3)
TIER_D = {"low": 0.0, "med": 0.5, "high": 1.0}
TIERS = ("low", "med", "high")
