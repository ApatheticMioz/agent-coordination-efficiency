# When Does Teamwork Help?

**Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets**

## Overview

This project investigates a central open question in multi-agent LLM systems: *when does decomposing a task across multiple agents actually help, and when does it hurt?* We propose **task decomposability** — a structural property of the task itself — as a first-class predictor of coordination efficiency, measured under **strictly equal total compute budgets** (token- and cost-matched) between single-agent and multi-agent configurations.

## Theoretical Framing

- **Decomposability as a task property.** We formalize task decomposability along axes such as subtask independence, information locality, and recombination cost, and derive conditions under which parallel decomposition yields a net efficiency gain after accounting for inter-agent communication, context duplication, and integration overhead.
- **Coordination overhead model.** We model the cost of multi-agent coordination (message passing, context re-grounding, merge conflicts, error propagation) as an explicit function of decomposability, yielding a predictive boundary between regimes where teamwork helps and where it is counterproductive.
- **Equal-compute-budget constraint.** All comparisons are made at matched total compute (tokens, wall-clock, and cost), isolating the effect of *organization of work* from raw resource scaling.

## Empirical Benchmark Design

- **Task suite.** A stratified benchmark of tasks spanning the decomposability spectrum: highly parallelizable (e.g., independent sub-questions, multi-file code edits), partially decomposable (e.g., pipeline-style reasoning), and inherently monolithic (e.g., tightly-coupled long-context reasoning).
- **Agent configurations.** Single-agent baselines vs. multi-agent topologies (sequential, parallel, orchestrator/worker, debate/critic) instantiated across multiple LLM backends.
- **Metrics.** Task success rate, token efficiency (tokens per correct answer), cost-normalized accuracy, coordination overhead decomposition, and calibration of the decomposability predictor against observed efficiency gains.
- **Analysis.** Regression and causal-style analysis of decomposability features against efficiency deltas, with ablations isolating communication cost, context duplication, and integration failure modes.

## Target Publication Venues

- **Primary:** NeurIPS / ICML / ICLR (multi-agent LLM systems, LLM evaluation)
- **Secondary:** ACL / EMNLP (LLM reasoning and coordination), AAMAS (multi-agent systems), arXiv preprint for early dissemination

## Repository Structure

```
.
├── README.md
├── .gitignore
├── docs/          # Theoretical framing, design documents
├── benchmark/     # Task suite, harness, and evaluation scripts
├── experiments/   # Experiment configs and results
└── paper/         # LaTeX manuscript (compiled with MiKTeX / latexmk)
```

## Tooling

- **LaTeX:** MiKTeX 25.4 (pdflatex / xelatex / latexmk) on Windows
- **Version control:** Git, hosted as a private GitHub repository
