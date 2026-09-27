# Benchmarks — The Decomposability Spectrum

This directory holds the task suites used to stratify experiments across the
**Decomposability Spectrum** (Section 10 of the proposal). Each subdirectory is
one tier of the spectrum and contains a `schema.json` documenting the canonical
instance format plus a `tasks/` folder for curated instances.

## The Three Tiers

| Tier | Directory | Decomposability | Structural Property | Source Datasets |
|------|-----------|-----------------|--------------------|-----------------|
| 1 | `sequential/` | **Low** ($\mathcal{D}_{\text{Low}}$) | High step-to-step coupling; step $n{+}1$ requires the exact output of step $n$. Cannot be parallelized without full state sharing. | GSM8K, HotpotQA (multi-hop) |
| 2 | `multi_criteria/` | **Medium** ($\mathcal{D}_{\text{Med}}$) | Subtasks share one artifact but evaluate **orthogonal** rubric dimensions (correctness, security, efficiency, documentation). Aggregation requires consensus; individual evaluations are independent. | Multi-dimensional text/code evaluation benchmarks |
| 3 | `parallel/` | **High** ($\mathcal{D}_{\text{High}}$) | **Zero mutual information** between subtasks; subtask $i$ is evaluable with no knowledge of subtask $j$. Inter-agent communication is unnecessary during deliberation. | FEVER / Climate-FEVER (batches of $K=5$ disjoint claims) |

**Target sample size:** 50 curated instances per tier (250 distinct claims in
Tier 3).

## Canonical Instance Schema

All tiers share a common envelope so the evaluation harness
(`scripts/run_experiments.py`) can load any tier uniformly. The tier-specific
`schema.json` files extend this envelope.

```json
{
  "instance_id": "seq_gsm8k_0001",
  "tier": "sequential",
  "decomposability": "low",
  "source_dataset": "GSM8K",
  "prompt": "The full user-facing task prompt.",
  "ground_truth": {
    "answer": "42",
    "label": null,
    "rubric": null
  },
  "scoring": {
    "metric": "exact_match",
    "params": {}
  },
  "metadata": {
    "n_subtasks": 1,
    "coupling": "sequential",
    "notes": ""
  }
}
```

### Tier-specific extensions

- **`sequential/`** — `ground_truth.answer` is a single terminal value;
  `scoring.metric` is `exact_match` (GSM8K) or `token_f1` / `exact_match`
  (HotpotQA). `metadata.coupling = "sequential"`.
- **`multi_criteria/`** — `ground_truth.rubric` is a map of criterion →
  reference score; `scoring.metric = "rubric_aggregate"`.
  `metadata.coupling = "orthogonal"`.
- **`parallel/`** — `ground_truth.label` is per-claim
  (`Supported` / `Refuted` / `NEI`); `scoring.metric = "classification"`
  (precision / recall / accuracy). `metadata.coupling = "independent"`,
  `metadata.n_subtasks = K`.

## Layout

```
benchmarks/
├── README.md
├── sequential/
│   ├── schema.json
│   └── tasks/
├── multi_criteria/
│   ├── schema.json
│   └── tasks/
└── parallel/
    ├── schema.json
    └── tasks/
```
