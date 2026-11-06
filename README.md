# When Does Teamwork Help?
## Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Framework: EqualCompute-Bench](https://img.shields.io/badge/bench-EqualCompute--Bench-orange.svg)]()

### Academic Context
* **Course:** Methods in Business Research (MG 3010), Fall 2026
* **Institution:** Department of Artificial Intelligence & Data Science, FAST-NUCES, Islamabad, Pakistan
* **Researchers:** M. Abdullah Ali (23i-2523), Muddassir Asghar (23i-2577)
* **Instructors:** Dr. Qurat Ul Ain, Ms. Zonera Anjum, Ms. Maryam Sana

---

## 1. Overview & Core Hypothesis

Multi-agent Large Language Model (LLM) architectures are widely deployed for automated reasoning and software engineering under the assumption that persona collaboration improves accuracy. However, recent equal-compute studies demonstrate that single agents with extended test-time reflection systematically match or outperform multi-agent teams on multi-hop reasoning.

This project resolves this empirical contradiction through the **Task Decomposability Inversion Hypothesis**:
> *Under strictly equalized, isomorphic token budgets, the performance differential between single-agent and multi-agent LLM systems is governed by Task Decomposability ($\mathcal{D}$). On low-decomposability sequential reasoning tasks, multi-agent systems underperform single agents due to the Data Processing Inequality (DPI) communication tax; as task decomposability increases to orthogonal and parallelizable domains, coordination overhead approaches zero ($\text{COR} \to 0$) and multi-agent systems match or outperform compute-matched single agents.*

---

## 2. Repository Structure

```
.
├── README.md                           # Project overview, theoretical framing, and execution guide
├── requirements.txt                    # Python package dependencies
├── .env.example                        # Template for environment variables and API keys
├── .env                                # Local environment config (API keys, model endpoints)
├── instructions.md                     # Course assignment instructions and rubric
├── reports/                            # Academic deliverables, reports, proposals, and SLR data
│   ├── Assignment_02_Final_Report.pdf  # Assignment 02: Literature Search & Evidence Review (Compiled PDF)
│   ├── Assignment_02_Final_Report.tex  # LaTeX source for Assignment 02
│   ├── Assignment_02_Final_Report.md   # Markdown deliverable for Assignment 02
│   ├── Research_Proposal.pdf           # Assignment 01: Formal Research Proposal & SLR (PDF)
│   ├── Research_Proposal.tex           # LaTeX source for Assignment 01
│   ├── references.bib                  # BibTeX database with 32 verified citations
│   ├── Extraction_and_Quality_Table.csv# 15 included studies with 9-point quality scores
│   ├── raw_literature_results.csv      # 32 audited candidate papers across 2022-2026
│   ├── Search_Log.md                   # PRISMA search log across 5 bibliographic databases
│   └── problems.md                     # Literature audit & verification review
├── src/                                # EqualCompute-Bench core execution package
│   ├── __init__.py                     # Package entry point and exports
│   ├── core.py                         # Isomorphic token ledger, B_terminal guard, OpenAI client
│   ├── tasks.py                        # 3-tier benchmark builder (D_low, D_med, D_high)
│   ├── agents.py                       # 6 evaluated topologies (3 Single-Agent, 3 Multi-Agent)
│   ├── run.py                          # Resumable, multithreaded grid runner
│   └── analyze.py                      # Statistical analysis (Wilcoxon tests, Pareto curves, COR)
├── benchmarks/                         # Benchmark specifications and schemas
│   ├── sequential/schema.json          # Tier 1 schema: GSM8K & HotpotQA
│   ├── multi_criteria/schema.json      # Tier 2 schema: AST-mutated HumanEval
│   └── parallel/schema.json            # Tier 3 schema: K=5 FEVER claim verification
├── scripts/                            # Operational and build scripts
│   ├── run_experiments.py              # CLI evaluation entrypoint forwarding to src.run
│   ├── create_csvs.py                  # Generates raw literature and extraction CSVs
│   └── generate_report.py              # Compiles markdown report
└── notes/                              # Theoretical framing, audit records, threats to validity
    ├── research_framing.md             # Theoretical foundations and decomposability spectrum
    ├── threats_to_validity.md          # Internal, external, construct, and statistical validity
    └── citation_validation_audit.md    # Falsification audit for all 32 citations
```

---

## 3. Mathematical Foundations & Accounting Invariants

### 3.1 The Isomorphic Token-Budget Formula
Every evaluation enforces an identical global compute ceiling $B$:
$$B_{\text{total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$

* **$T_{\text{input}}$:** Initial user prompt and system instruction tokens.
* **$T_{\text{reasoning}}$:** Model-internal chain-of-thought and thinking tokens.
* **$T_{\text{coordination}}$:** All inter-agent message exchanges, role headers, and critique handoffs ($T_{\text{coordination}} \equiv 0$ for single agents).
* **$T_{\text{output}}$:** Final synthesized solution tokens.
* **$B_{\text{terminal}}$ Guard:** A reserved quota ($B_{\text{terminal}} = 256$ tokens) dedicated exclusively to terminal answer emission, capping deliberation at $B_{\text{delib}} = B - B_{\text{terminal}}$ to prevent truncation failures.

### 3.2 Coordination Overhead Ratio (COR)
$$\text{COR} = \frac{T_{\text{coordination}}}{B_{\text{total}}} = \frac{\sum_{m \in \mathcal{M}} \text{Tokens}(m)}{B_{\text{total}}}$$

### 3.3 Semantic Representation Drift ($\Delta S_t$)
To quantify information loss governed by the Data Processing Inequality ($I(X; Z) \le I(X; Y)$) across agent handoffs:
$$\Delta S_t = 1 - \text{CosineSim}\left(E(\text{Context}_t), E(\text{Handoff}_{t \to t+1})\right)$$

---

## 4. Evaluated Topologies & Benchmarks

### 4.1 System Topologies (6 Configurations)
* **Single-Agent Baselines ($T_{\text{coord}} \equiv 0$):**
  1. `single_cot`: Extended Chain-of-Thought with test-time reflection budget.
  2. `single_reflect`: Multi-turn iterative self-reflection inside the agent's continuous KV-cache.
  3. `single_bon`: Best-of-$N$ self-consistency sampling with majority voting ($\tau = 0.7$).
* **Multi-Agent Systems ($T_{\text{coord}} > 0$):**
  4. `mas_seq`: Sequential pipeline (Decomposer $\to$ Worker $\to$ Verifier) with `<work>` vs. `<handoff>` token isolation.
  5. `mas_hier`: Hierarchical router (Coordinator dispatches to $M$ parallel sub-agents $\to$ Aggregator).
  6. `mas_debate`: $A = 3$ diverse personas debating across $R = 2$ rounds with structured message passing.

### 4.2 Stratified Decomposability Spectrum
* **Tier 1: Low Decomposability ($\mathcal{D}_{\text{Low}} \to 0$):** GSM8K & HotpotQA. Step $t+1$ depends strictly on step $t$. Single agents dominate due to handoff token tax ($\text{COR} > 0.35$).
* **Tier 2: Medium Decomposability ($\mathcal{D}_{\text{Med}} \approx 0.5$):** Multi-criteria code review based on HumanEval. Bugs injected via Python AST mutations across 4 orthogonal dimensions (Correctness, Security, Efficiency, Documentation), verified via real unit-test execution.
* **Tier 3: High Decomposability ($\mathcal{D}_{\text{High}} \to 1.0$):** Embarrassingly parallel claim verification using FEVER ($K=5$ independent claims from disjoint corpora with zero mutual information). Multi-agent systems match or outperform single agents as $\text{COR} \to 0$.

---

## 5. Quickstart & Execution

### 5.1 Environment Setup
```bash
# 1. Clone repository and navigate to folder
cd agent-coordination-efficiency

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key and endpoints in .env
cp .env.example .env
# Edit .env and enter your OPENAI_API_KEY (or local vLLM endpoint)
```

### 5.2 Running Experiments

```bash
# Smoke test (cheap, fast verification across 2 instances and 1 budget level):
python -m src.run --n 2 --trials 1 --budgets 2000 --out results/smoke.jsonl

# Full grid evaluation (resumable across interruptions):
python -m src.run --model gpt-4o-mini --out results/run1.jsonl --drift

# Running on local open-weight model (Qwen 2.5-27B via vLLM):
python -m src.run --model Qwen/Qwen2.5-27B-Instruct --base-url http://localhost:8000/v1 --out results/qwen_run.jsonl
```

### 5.3 Statistical Analysis & Plotting
```bash
python -m src.analyze results/run1.jsonl
```
**Generated Artifacts:**
* `results/summary.csv`: Aggregated accuracy, SEM, COR, token allocations, latency, and cost per configuration.
* `results/tests.csv`: Paired non-parametric Wilcoxon signed-rank tests (Best Single-Agent vs. each Multi-Agent topology).
* `results/pareto_{low,med,high}.png`: Token Budget vs. Accuracy Pareto curves across tiers.
* `results/cor_vs_acc.png`: Coordination Overhead Ratio vs. Task Accuracy scatter with Spearman correlation.

---

## 6. Citation

If you use this benchmark harness, dataset schemas, or theoretical framework, please cite:

```bibtex
@inproceedings{ali2026teamwork,
  author    = {Muddassir Asghar and M. Abdullah Ali},
  title     = {When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets},
  booktitle = {Proceedings of Methods in Business Research (MG 3010)},
  year      = {2026},
  institution = {FAST National University of Computer and Emerging Sciences, Islamabad}
}
```
