# Experimental Threats to Validity & Operational Protocol

**Project:** Agent Coordination Efficiency (`agent-coordination-efficiency`)  
**Purpose:** Formalization of the research hypothesis, threat model, and methodological controls originally logged in raw project thread notes (`a thread.txt`).

---

## 1. Core Problem Statement & Research Thesis

### 1.1 The Research Problem
When a multi-agent LLM system (multiple collaborative agents) and a single-agent LLM (working in isolation) are granted an **identical total thinking/token budget**, does multi-agent collaboration produce a measurable performance improvement, or does the overhead of inter-agent coordination cause net efficiency loss?

### 1.2 The Decomposability Inversion Hypothesis
Prior studies demonstrating single-agent superiority under equal compute (e.g., Tran & Kiela, 2026) evaluated exclusively **low-decomposability, sequential reasoning tasks** where step $t+1$ depends strictly on step $t$. Under such tasks, inter-agent handoffs introduce severe information degradation governed by the *Data Processing Inequality (DPI)*. 

We hypothesize that **Task Decomposability ($\mathcal{D}$)** is the governing predictor of coordination efficiency:
* **Low Decomposability ($\mathcal{D}_{\text{Low}}$):** Single agents outperform multi-agent teams because coordination overhead squanders the token quota without providing parallelization benefits.
* **Medium Decomposability ($\mathcal{D}_{\text{Med}}$):** Multi-agent teams achieve parity with single agents.
* **High Decomposability ($\mathcal{D}_{\text{High}}$):** Multi-agent systems match or outperform single agents because subtasks are orthogonal, inter-agent communication overhead approaches zero ($\text{COR} \to 0$), and role specialization thrives.

---

## 2. Systematic Threats to Validity & Methodological Invariants

### 2.1 Threat 1: The Token Accounting Leakage (Internal Validity)
* **Risk:** In multi-agent configurations, agents exchange intermediate coordination messages ("Here is what I found," formatting instructions, meta-prompts). If the evaluation measures only the user prompt and the final answer tokens while ignoring inter-agent handoff messages, the team's compute consumption is artificially deflated, invalidating the equal-budget comparison.
* **Mitigation Control:** Enforce the strict global accounting invariant:
  $$\text{Budget}_{\text{Total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$
  Where $T_{\text{coordination}}$ captures every single token transmitted between agents. Once cumulative tokens hit $B$, execution halts and forces terminal answer emission.

### 2.2 Threat 2: The Pseudo-Independence Trap (Construct Validity)
* **Risk:** Constructing a "high-decomposability" task that appears parallel but secretly shares context. For example, verifying 5 facts extracted from the *same* news article looks like 5 independent tasks, but all 5 depend on the same shared context—making it a sequential/connected task in disguise.
* **Mitigation Control:** For Tier 3 ($\mathcal{D}_{\text{High}}$), all claims must originate from mutually disjoint knowledge corpora (e.g., FEVER / Climate-FEVER claims from completely unrelated articles across distinct domains). If removing claim $A$ alters how claim $B$ is evaluated, the task is rejected.

### 2.3 Threat 3: Model-Tier Arbitrage / Model Confounding (Internal Validity)
* **Risk:** Prior efficiency benchmarks (notably *BudgetMLAgent*, ACM AIMLSystems 2024) achieved a reported 94.2% cost reduction by swapping to cheaper/free models (Gemini-Pro) for routine worker roles and reserving GPT-4 only for planning. This confounds architectural coordination efficiency with model-tier substitution.
* **Mitigation Control:** Hold the underlying model checkpoint strictly identical across all conditions (e.g., GPT-4o-mini across both single and multi-agent setups, or local Qwen 2.5/3-27B for deterministic local replication).

### 2.4 Threat 4: Stochastic Output Variance & Sample Size (Statistical Validity)
* **Risk:** Stochastic generative sampling can produce misleading deltas on small test sets ($N < 20$).
* **Mitigation Control:** Stratify evaluation across 3 benchmark tiers (GSM8K/HotpotQA, Rubric Evaluation, FEVER) with $N=50$ instances per tier (250 distinct claims in Tier 3), running 3 repeat trials per configuration at fixed temperature ($\tau = 0.2$) to compute formal standard errors.

---

## 3. Operational Feasibility & Resource Budget

* **Compute & Hardware:** Zero local GPU infrastructure required. The experimental pipeline executes via standard Python HTTP requests against model APIs.
* **API Cost Envelope:**
  - 3 task tiers $\times$ 50 examples $\times$ 2 architectural conditions $\times$ 3 repeat trials $\approx$ 900–1,200 invocations.
  - At commodity API rates (e.g., GPT-4o-mini at \$0.15/1M input, \$0.60/1M output), total experimental compute cost is under **$20–$30 USD**.
* **Framework Minimalism:** Avoid opaque multi-agent frameworks (e.g., AutoGen, LangChain) that inject uncontrolled hidden prompts. Use direct, instrumented Python API harnesses (`src/accounting/token_tracker.py`) for deterministic token logging.
