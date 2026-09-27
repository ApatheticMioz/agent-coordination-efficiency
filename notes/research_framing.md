# Research Framing & Foundational Notes: Task Decomposability & Coordination Efficiency

**Project:** Agent Coordination Efficiency (`agent-coordination-efficiency`)  
**Core Question:** When multiple AI agents collaborate under an identical total compute/token budget as a single AI operating alone, does teamwork produce a net cognitive benefit, or does inter-agent coordination waste resources?  
**Source Material:** Extracted and formalized from project research thread records (`a thread.txt`).

---

## 1. The Core Scientific Dispute & Central Hypothesis

### 1.1 The State of Prior Research (The 2024–2026 Impasse)
* **Early Literature (2023–2024):** Frameworks like AutoGen (Wu et al., 2024), MetaGPT, and ChatDev claimed dramatic performance leaps for multi-agent LLM systems over single agents across software engineering, reasoning, and debate.
* **The Compute-Normalized Counter-Finding (2025–2026):** Recent rigorous evaluations (e.g., Tran & Kiela, Stanford 2026; Gabauer, 2026) normalized the computational budget—granting the single agent equivalent thinking/reflection tokens, repeated sampling (best-of-$N$), or self-consistency. Under equal budgets, **the single agent consistently ties or outperforms the multi-agent team**.
* **The Proposed Mechanism:** The *Data Processing Inequality (DPI)* suggests that serial natural-language handoffs between discrete agents degrade mutual information, discard latent activation entropy, and waste tokens on conversational framing.

### 1.2 The Missing Variable: Task Decomposability ($\mathcal{D}$)
The prevailing literature suffers from a critical task-selection blind spot:
* Every equal-compute study showing single-agent dominance evaluated **low-decomposability, sequential reasoning tasks** (e.g., GPQA, GSM8K, MATH). In these tasks, step $t+1$ depends strictly on the exact latent state of step $t$. Splitting this work across agents creates a note-passing bottleneck where context is repeatedly lost.
* Real-world problems exhibit a wide spectrum of decomposability. In **high-decomposability tasks** (e.g., checking 10 independent facts from disjoint sources, auditing separate microservices), subtasks have zero mutual dependencies. In such tasks, inter-agent coordination overhead approaches zero, and agent specialization provides genuine parallelization advantages.

### 1.3 The Decomposability Inversion Hypothesis
> **Hypothesis:** Under strictly equalized token budgets, the performance delta between single-agent and multi-agent LLM systems is governed by Task Decomposability ($\mathcal{D}$). Multi-agent systems underperform single agents on tightly coupled sequential tasks due to the DPI communication tax, but match or outperform single agents on parallelizable, decomposable tasks where coordination overhead approaches zero.

---

## 2. Experimental Design & Decomposability Spectrum

The empirical evaluation stratifies tasks across three distinct tiers using established, public datasets:

| Tier | Decomposability ($\mathcal{D}$) | Task Description | Benchmark Dataset | Coordination Dependency | Expected Outcome |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | **Low ($\mathcal{D}_{\text{Low}}$)** | Sequential Multi-Hop Reasoning | **GSM8K / HotpotQA** (50 instances) | Step $t+1$ strictly requires Step $t$. High inter-agent message passing. | **Single-Agent Wins.** Coordination tax ($\text{COR} > 0.35$) deprives models of thinking tokens. |
| **Tier 2** | **Medium ($\mathcal{D}_{\text{Med}}$)** | Multi-Criteria Rubric Scoring | **Rubric-Based Essay/Code Evaluation** (50 instances) | Subtasks share artifact context but evaluate orthogonal criteria (Correctness, Security, Style). | **Statistical Parity.** Multi-agent matches single-agent within standard error. |
| **Tier 3** | **High ($\mathcal{D}_{\text{High}}$)** | Embarrassingly Parallel Verification | **FEVER / Climate-FEVER** (50 sets of 5 independent claims = 250 claims) | Zero mutual information across claims. Subtask $i$ is independent of subtask $j$. | **Multi-Agent Matches or Wins.** Near-zero coordination overhead ($\text{COR} \to 0$); specialization thrives. |

---

## 3. Methodological Traps & Rigor Invariants

### 3.1 Trap 1: Token-Budget Accounting (The Inter-Agent Message Leak)
* **The Mistake:** Counting only the user prompt and final output tokens, while ignoring intermediate agent-to-agent dialogue ("Here is my critique," "Based on your findings...").
* **The Invariant:** Every token exchanged between agents belongs to the team's compute quota:
  $$\text{Budget}_{\text{Total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$
  Where $T_{\text{coordination}} \equiv 0$ for single-agent baselines, but $T_{\text{coordination}} > 0$ for multi-agent teams. If budget accounting fails to capture coordination tokens, the comparison is scientifically invalid.

### 3.2 Trap 2: Pseudo-Independent Tasks (The Shared Context Confound)
* **The Mistake:** Constructing a "parallel" task by verifying 5 claims taken from the *same* news article. Because all claims share underlying article context, agents still implicitly depend on the same shared state—making it a sequential task in disguise.
* **The Invariant:** For high decomposability ($\mathcal{D}_{\text{High}}$), each subtask must be genuinely orthogonal (e.g., verifying 5 claims from 5 completely unrelated articles across disjoint domains).

### 3.3 Trap 3: Model-Tier Arbitrage (The BudgetMLAgent Confound)
* **The Mistake:** Claiming multi-agent efficiency by running a multi-agent system on cheap models (e.g., Gemini-Pro / GPT-3.5) and comparing it to a single agent on an expensive model (GPT-4), as done in *BudgetMLAgent* (ACM AIMLSystems 2024).
* **The Invariant:** Hold the underlying model architecture **strictly constant** across all experimental conditions (e.g., GPT-4o-mini across both single and multi-agent setups, or local Qwen 2.5-27B for deterministic replication).

---

## 4. Hardware, Compute Budget, and Execution Feasibility

* **Hardware Requirements:** Minimal. No local GPU cluster or fine-tuning required. Standard laptop executing Python API request harnesses.
* **Execution Stack:** Clean Python API harness (`requests` / official SDKs). No bloated, uncontrollable agent frameworks (e.g., avoid AutoGen/LangChain runtime opacity) to maintain deterministic token logging.
* **Compute Expenditure:**
  - 3 task sets $\times$ 50 examples $\times$ 2 conditions (single vs. multi-agent) $\times$ 3 repeat trials $\approx$ 900–1,200 invocations.
  - At cheap-tier API pricing (e.g., GPT-4o-mini or Claude 3.5 Haiku at $\sim\$0.15$–$\$0.25$ per million tokens), total empirical execution cost is **$15–$30 USD**, easily covered by standard research credits.

---

## 5. Differentiation from Base Papers

```
+---------------------------------------------------------------------------------------------------+
| DIMENSION             | BudgetMLAgent (ACM '24)         | Tran & Kiela (Stanford '26)    | OUR RESEARCH PROJECT             |
+-----------------------+---------------------------------+--------------------------------+----------------------------------+
| Comparison Type       | Expensive Single (GPT-4) vs.    | Equal thinking token budget;   | Equal token budget; identical    |
|                       | Cheap Multi (Gemini/GPT-3.5)    | single vs. multi-agent         | model; single vs. multi-agent    |
| Variables Controlled  | Confounded model choice with    | Fixed compute budget, but      | Fixed compute budget; fixed      |
|                       | architecture                    | tested only one task structure | model; varies task decomposability|
| Task Domain           | Machine learning coding only    | Multi-hop reasoning only       | 3 tiers across decomposability   |
|                       | (MLAgentBench)                  | (GPQA Diamond / GSM8K)         | spectrum (Sequential -> Parallel)|
| Cost Metric           | Total financial dollar spend    | Thinking token budget          | Formal Isomorphic Token Equation |
| Scientific Claim      | "Multi-agent cuts dollars"      | "Single-agent beats multi"     | "Task decomposability predicts  |
|                       |                                 |                                | the winner under equal compute"  |
+---------------------------------------------------------------------------------------------------+
```
