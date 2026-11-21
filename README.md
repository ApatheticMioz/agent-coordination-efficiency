# EqualCompute-Bench

Harness for **"When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM
Coordination Efficiency Under Equal Compute Budgets."**

It compares 3 single-agent and 3 multi-agent topologies on one model, under one hard token ceiling
`B`, across three decomposability tiers. It then tests whether decomposability `D` predicts when
teamwork pays off.

| Tier | D | Data | Metric | Gold labels |
|---|---|---|---|---|
| `low` | 0.0 | GSM8K + HotpotQA (gold paragraphs) | EM / token-F1 | dataset |
| `med` | 0.5 | HumanEval → 4-criterion code review | per-criterion acc. | construction + **unit-test execution** |
| `high` | 1.0 | K=5 independent FEVER claims (label-balanced) | per-claim 3-way acc. | dataset |

Topologies: `single_cot`, `single_reflect`, `single_bon` (self-consistency, N grows with B),
`mas_seq` (Decomposer→Worker→Verifier), `mas_hier` (Coordinator→≤5 parallel workers→Aggregator),
`mas_debate` (3 agents × 2 rounds, plurality vote).

---

## 1. Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,dotenv]"
cp .env.example .env            # add OPENAI_API_KEY (or a base URL for a local server)
pytest -q                       # 35 tests, offline, ~10 s
python -m eqbench smoke         # full offline pipeline with a mock model (no cost)
```

## 2. Reproduce the paper (one command per model)

```bash
python scripts/run_experiments.py --model gpt-4o-mini
python scripts/run_experiments.py --model Qwen/Qwen2.5-32B-Instruct --base-url http://localhost:8000/v1   # vLLM
python scripts/run_experiments.py --model qwen2.5:32b --base-url http://localhost:11434/v1                # Ollama
```

Or step by step:

```bash
# (a) build + FREEZE the benchmark once (JSONL + SHA-256). Commit benchmarks/*.meta.json with the paper.
python -m eqbench build --config configs/paper.yaml --out benchmarks/eqbench_v1.jsonl

# (b) pilot: ~2 % of the grid, to check cost/rate limits before the full run
python -m eqbench run --config configs/paper.yaml --model gpt-4o-mini --out results/gpt4omini/run.jsonl --limit 200

# (c) full grid: same command without --limit (it resumes; errored rows are retried)
python -m eqbench run --config configs/paper.yaml --model gpt-4o-mini --out results/gpt4omini/run.jsonl

# (d) audit + analyse (pass several result files to analyse multiple models together)
python -m eqbench audit   results/gpt4omini/run.jsonl
python -m eqbench analyze results/gpt4omini/run.jsonl --bench benchmarks/eqbench_v1.jsonl
```

If Hugging Face is not reachable, put local copies in a folder and pass `--data-dir`. The file names
it looks for are `gsm8k_test.jsonl`, `hotpot_dev_distractor_v1.json`, `HumanEval.jsonl.gz` and
`fever_dev.jsonl`.

**Grid size:** 150 instances × 6 topologies × 4 budgets × 3 trials = **10,800 runs**. Spend per run
is at most `B` canonical tokens. Provider billing is somewhat higher because system prompts are
re-sent on every call. Use the `--limit` pilot and the live `usd=` counter in the progress bar to
estimate cost before the full run.

## 3. Outputs

```
results/<model>/run.jsonl            one row per (task, topology, budget, trial): score, ledger, COR, cost, ...
results/<model>/run.manifest.json    argv, config, prompts hash, benchmark SHA, tokenizer, versions, git commit
results/<model>/run.traces.jsonl     every message of every agent (audit / qualitative examples)
results/<model>/llm_cache.sqlite     response cache (crash-safe resume, bit-identical reruns)
results/<model>/analysis/
  report.md  hypotheses.json         H1 / H2 / RQ2 / RQ3 verdicts with explicit criteria
  tables/*.csv  tables/*.tex         summary, pairwise, crossfit, regression, break-even, per-facet, LaTeX
  figures/fig1..fig7.{pdf,png}       Pareto vs B, inversion vs D, delta heatmap, COR-acc, token composition,
                                     realised-token Pareto frontier, cost frontier
```

## 4. Methodology as implemented

### 4.1 Isomorphic ledger (Eq. 1)
`T_input + T_reasoning + T_coord + T_output ≤ B`, with `B = B_delib + B_terminal`
(`B_terminal = 256`).

* **One canonical tokenizer** (tiktoken `o200k_base`) counts *everything*. This includes generated
  text, so `B` means the same thing for every topology and every serving model. Provider usage is
  logged separately and used only for cost. A real run refuses to start if the tokenizer can't load.
* **Hard ceiling.** Each turn atomically *reserves* budget, then *commits* actual spend. Output
  beyond the cap is truncated, and downstream agents only see what was paid for.
  `total ≤ B` is an invariant that is checked on every call, including under parallel workers.
  The analysis refuses to run if any row breaks it.
* **Marginal-ingest rule, identical for all topologies.** Generated tokens are charged once. The
  first read of the task, and a single agent's own prompts, count as `input`. Everything one agent
  sends to another (role prompts, extra task copies, plans, handoffs, peer positions) counts as
  `coord`. Re-reading your own context (KV-cache continuation) is free. So `T_coord ≡ 0` for single
  agents (tested).
* Hidden "thinking" tokens (o-series `reasoning_tokens`, inline `<think>`) are charged as
  `reasoning`. Thinking modes are disabled by default (`--allow-thinking` keeps them on).

### 4.2 Reproducibility
* The frozen benchmark plus its SHA-256 is verified on every load. The D_med builder depends on
  test-execution timing, so it must not be rebuilt per run.
* Seeds are derived as `sha256(seed|task|trial)`: the same seed for every topology and budget of an
  instance (common random numbers, so comparisons are paired).
* Resume keys on (model, task, topology, budget, trial). A results file rejects rows from a
  different config, prompt set or benchmark.
* Jobs run in instance-blocked order, so a partial run still yields complete paired blocks.

### 4.3 Statistics (`eqbench/analysis.py`)
| Question | Method |
|---|---|
| Cell accuracy | mean over instances (trial-averaged); 95 % **cluster bootstrap** CI |
| MAS vs single | paired per-instance Δ: bootstrap CI, **sign-flip permutation** p, Wilcoxon (Pratt), rank-biserial r, **Holm** per (model, tier) |
| Headline "best MAS − best single" | **cross-fitted** selection (choose on one half, evaluate on the other, 50 random splits). This removes the winner's-curse bias; the in-sample Δ is also reported for comparison |
| H2 parity | **TOST equivalence**, margin ±0.05 (`--margin`). "Not significant" is never treated as "equal" |
| RQ2: does D predict MAS advantage? | OLS, task-clustered SEs: `score ~ C(tier)*lb + multi + multi:D + multi:lb + multi:D:lb`. **`multi:D` is the test** |
| RQ3: COR → accuracy | cell-level Spearman + row-level OLS on MAS runs with tier/budget controls; `cor:D` interaction |
| Break-even budget | smallest B where the MAS-advantage CI excludes 0, plus the log-interpolated zero crossing |
| Data quality | parse rate, starvation rate, prompt-truncation rate, budget utilisation per cell |

## 5. Design notes and limitations (state these in the paper)
* **Starvation is a result, not a bug.** At `B=1k`, MAS agents that must each re-read the task
  (e.g. 4 rubric workers re-reading the code) can run out of budget. This *is* the coordination tax,
  and the analysis reports a starvation rate for every cell.
* `D` is **nominal** (three levels: 0, 0.5, 1). The regression treats it as a linear predictor, so
  claims about a continuous threshold should be framed as interpolation.
* "Equal compute" means an **equal ceiling**, not equal spend. Topologies use the budget differently
  (CoT stops early, BoN scales N), so report utilisation and the realised-token Pareto plot
  (`fig6`) next to the budget plot (`fig1`).
* HotpotQA uses gold paragraphs only (`--hotpot-distractors k` adds distractor paragraphs). FEVER
  evidence is capped at 400 characters per claim so 5 claims fit at `B=1k`.
* `mas_hier` falls back to a zero-token reducer (merging worker `PART k` verdicts, or a vote) only
  when the LLM aggregator fails to produce a parseable answer. How often that happens is logged in
  `extra.agg_fallback`.
* The mock model only tests the plumbing. Its numbers mean nothing.
