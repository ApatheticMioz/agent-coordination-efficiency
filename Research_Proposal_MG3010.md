# When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets

**Authors:** M. Abdullah Ali (23i-2523), Muddassir Asghar (23i-2577)  
**Department:** Department of Artificial Intelligence & Data Science, School of Computing  
**Institution:** National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad, Pakistan  
**Course Title:** Methods in Business Research (MG 3010)  
**Instructors:** Dr. Qurat Ul Ain, Ms. Zonera Anjum, Ms. Maryam Sana  
**Target Venue Alignment:** ACM Transactions on Software Engineering and Methodology (TOSEM) / IEEE Transactions on Knowledge and Data Engineering (TKDE) / ACM Computing Surveys (CSUR)  
**Academic Year:** Fall 2026  
**Document Type:** Formal Research Proposal & Systematic Literature Review  

---

## 1. Research Title

**When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets**

*Alternative Academic Indexing Title:*  
*Evaluating Multi-Agent LLM Coordination Efficiency Across a Spectrum of Task Decomposability Under Isomorphic Compute Budgets*

---

## 2. Introduction and Background

Over the past three years, Large Language Model (LLM) architectures have undergone a fundamental paradigm shift from monolithic single-prompt inferences to compound agentic workflows and Multi-Agent Systems (MAS). Early foundation models relied on single-pass auto-regressive generation, which exhibited severe performance plateaus when faced with complex, multi-stage problems such as software development, multi-hop reasoning, and automated scientific discovery. To transcend these boundaries, the AI research community introduced collaborative multi-agent architectures—most notably exemplified by seminal frameworks such as Stanford's Generative Agents (Park et al., 2023) and Microsoft's AutoGen (Wu et al., 2024). In these frameworks, complex objectives are decomposed across multiple specialized autonomous agents (e.g., planners, coders, reviewers, critics) that communicate iteratively via natural language dialogues to solve tasks collectively.

The theoretical justification for multi-agent LLM systems has traditionally drawn upon classical organizational theory, distributed problem solving, and ensemble learning: distributing cognitive burden across specialized personas and enabling self-reflective critique should reduce hallucination rates, enforce step-by-step verification, and handle combinatorial state spaces more robustly than an isolated model. Driven by this intuition, early empirical benchmarks reported dramatic performance leaps across diverse domains, including code synthesis, strategic debate, and end-to-end data science pipelines.

However, as agentic deployments migrated from academic proof-of-concepts to enterprise-scale business workflows and production infrastructures, an urgent computational bottleneck emerged: **inference cost, token consumption, and coordination overhead**. Multi-agent systems inherently multiply test-time computation. A three-agent debate or a four-stage software development team routinely consumes $5\times$ to $20\times$ more prompt, generation, and intermediate communication tokens than a single prompt-response cycle. This economic reality introduced a profound methodological debate across top-tier computing venues between 2024 and 2026: **Are the performance improvements reported in multi-agent literature a genuine architectural benefit of collaborative teamwork, or are they simply an artifact of unnormalized, brute-force test-time compute?**

Recent frontier inquiries (e.g., Tran & Kiela, 2026; Gabauer, 2026) have begun enforcing compute-normalized evaluations. In these rigorous setups, single-agent systems are granted equivalent computational resources—such as extended chain-of-thought (CoT) reflection tokens, repeated sampling (majority voting/self-consistency), or tree-of-thought exploration—equal to the total token budget consumed by the multi-agent team. Under these strictly matched budgets, researchers observed an unexpected and counter-intuitive phenomenon: on challenging multi-hop reasoning and symbolic benchmarks (e.g., GPQA, GSM8K, MATH), **single-agent architectures systematically match or outperform multi-agent teams**. Grounded in information-theoretic principles such as the *Data Processing Inequality (DPI)*, critics argue that passing natural language messages across discrete agent boundaries introduces irrecoverable information loss, noise cascading, and token waste through redundant conversational preambles.

This apparent superiority of single-agent systems poses an acute crisis for the design of agentic AI. If collaborative multi-agent architectures are universally inferior or redundant under fixed compute budgets, the massive ongoing research and enterprise investment into multi-agent orchestration frameworks is fundamentally misplaced.

Yet, a critical analytical dimension remains entirely overlooked in current literature. Existing equal-compute evaluations have almost exclusively tested **low-decomposability, tightly coupled, sequential reasoning tasks** (e.g., step-by-step mathematical derivations, multi-hop deductive proofs), where step $t+1$ depends strictly on the exact latent context of step $t$. Conversely, real-world business, analytical, and software engineering domains frequently feature **high-decomposability tasks**—problems composed of orthogonal, embarrassingly parallel sub-goals (e.g., auditing disjoint microservices, multi-document claim verification, independent rubric grading across separate criteria) where inter-agent coordination tokens approach zero and parallel exploration provides genuine cognitive dividends.

This research addresses this foundational dispute. By formally modeling and empirically testing the interaction between **Task Decomposability ($\mathcal{D}$)** and **System Architecture** under strictly enforced, isomorphic token budgets, this project aims to provide the first unifying framework that explains *when* multi-agent teamwork genuinely enhances computational efficiency and *when* it deteriorates into coordination waste.

---

## 3. Research Problem

To establish a rigorous foundation, the proposed investigation explicitly addresses the five core dimensions of the research problem:

### 3.1 What is the problem?
Under strictly normalized compute budgets (identical total token expenditure), the comparative performance and computational efficiency of single-agent versus multi-agent LLM architectures remain deeply contested, contradictory, and poorly understood. While prominent literature asserts that multi-agent systems outperform single agents, rigorous equal-budget benchmarks demonstrate that multi-agent teams underperform single-agent baselines due to inter-agent communication overhead and information degradation. Crucially, the field lacks a validated theoretical and empirical predictor that explains *why* and *under what task conditions* this performance flip occurs.

### 3.2 Who or what is affected by this problem?
1. **Enterprise AI & Business Systems Architects:** Organizations implementing LLM-powered business automation workflows (e.g., automated market intelligence, customer support routing, compliance verification, and software testing) face severe operational expenditure without clear guidance on whether multi-agent orchestration delivers a positive return on investment (ROI) compared to optimized single-agent prompting.
2. **AI Framework & Systems Developers:** Engineers designing agentic orchestration middleware (e.g., AutoGen, LangGraph, CrewAI) lack principled design heuristics for dynamic topology selection and budget allocation.
3. **The Academic AI Community:** The divergence between empirical benchmarks impedes the development of standardized evaluation science for compound AI systems, leading to conflicting claims across publications.

### 3.3 Why does the problem exist?
The problem stems from two root causes:
* **The Inter-Agent Communication Tax:** In multi-agent configurations, every inter-agent transaction consumes tokens on conversational coordination (formatting, context serialization, polite preambles, and meta-instructions). In tightly coupled sequential tasks, this communication overhead consumes a significant fraction of the total token quota, leaving fewer tokens for actual cognitive deliberation. Furthermore, converting high-dimensional latent model activations into discrete token sequences across agent handoffs induces information loss governed by the Data Processing Inequality.
* **Methodological Confounding in Prior Literature:** Prior empirical benchmarks either failed to normalize compute budgets altogether (crediting multi-agent systems with performance gains that were simply the result of spending $5\times$ more tokens) or confounded multi-agent architecture with heterogeneous model selection (e.g., comparing expensive single-agent models against cascaded cheaper models in multi-agent pipelines, as in BudgetMLAgent).

### 3.4 What limitations exist in current approaches?
* **Lack of Budget Normalization:** Framework papers routinely report performance gains without logging or capping token consumption, creating an illusion of architectural superiority.
* **Domain & Task Homogeneity:** Recent equal-budget studies (e.g., Tran & Kiela, 2026) exclusively benchmarked sequential multi-hop reasoning tasks, prematurely generalizing their findings to conclude that "single agents beat multi-agent teams" across all domains.
* **Absence of Strict Token Accounting:** When token budgets are examined, inter-agent coordination tokens are frequently omitted from the accounting ledger, measuring only input/output tokens and distorting efficiency frontiers.

### 3.5 Why is further research needed?
Without systematically manipulating the structural property of the task—specifically **Task Decomposability**—the AI systems community cannot reconcile these polarized findings. Controlled empirical research is urgently required to identify the exact tipping point where the benefits of agent specialization and parallel state-space exploration outweigh the mathematical penalty of inter-agent communication overhead.

---

## 4. Research Gap

A rigorous research proposal demands a clean demarcation between the operational problem and the theoretical research gap:
* **Research Problem:** What needs to be solved? *The prohibitive cost, communication inefficiency, and unpredictable performance degradation of multi-agent LLM systems under fixed operational token budgets.*
* **Research Gap:** What is missing in existing literature? *The absence of an empirical and theoretical framework evaluating the interaction between Task Decomposability and Multi-Agent Coordination Efficiency under strictly controlled, isomorphic compute budgets.*

```
+---------------------------------------------------------------------------------------------------+
|                                  THE SYSTEMIC RESEARCH GAP                                         |
+---------------------------------------------------------------------------------------------------+
| Baseline Approaches (e.g., BudgetMLAgent, ACM AIMLSystems '24):                                    |
|   - Confounded Variables: Multi-agent cost reduction achieved by model substitution (e.g.,        |
|     swapping GPT-4 for Gemini-Pro/GPT-3.5 cascades) rather than pure architectural efficiency.     |
|   - Domain Narrowness: Evaluated solely on ML engineering workflows (MLAgentBench).                |
|                                                                                                   |
| Contemporary Equal-Budget Studies (e.g., Tran & Kiela, Stanford 2026 preprint):                  |
|   - Controlled Compute: Enforces strict thinking-token parity.                                    |
|   - Blind Spot: Evaluated exclusively on low-decomposability, sequential reasoning (GPQA/GSM8K).  |
|   - Premature Generalization: Concluded multi-agent architectures are inherently inefficient.     |
|                                                                                                   |
| THIS PROPOSED RESEARCH (The Unifying Gap):                                                        |
|   - Isolates Architecture from Model Choice: Identical foundation model across all conditions.     |
|   - Universal Budget Equality: Strict token accounting including all inter-agent messages.        |
|   - Decomposability Spectrum: Spanning Sequential (Low D) -> Rubric (Med D) -> Parallel (High D).|
|   - Reconciles Conflicting Literature: Tests the hypothesis that task structure governs the winner.|
+---------------------------------------------------------------------------------------------------+
```

Specifically, the literature exhibits three distinct voids:
1. **The Architectural-Model Confound Gap:** Pioneer efficiency studies, including our primary baseline *BudgetMLAgent* (Gandhi et al., ACM AIMLSystems 2024), demonstrated a 94.2% cost reduction in multi-agent workflows. However, this was achieved by cascading from expensive models (GPT-4) to cheaper/free models (Gemini-Pro). Consequently, literature cannot answer whether multi-agent systems maintain any efficiency advantage when holding model capability and total token budget constant.
2. **The Decomposability Boundary Gap:** Literature has not tested whether the Data Processing Inequality penalty observed in sequential agent handoffs attenuates or reverses when subtasks exhibit zero mutual information dependencies.
3. **The Communication Overhead Ratio (COR) Quantification Gap:** Existing agent surveys (Xi et al., 2025; Balasubramanian et al., 2026; He et al., 2025) categorize communication topologies qualitatively (hierarchical, peer-to-peer, debate) but lack quantitative formulations that measure the exact ratio of communication tokens to task-deliberation tokens required for problem resolution.

---

## 5. Research Questions (RQs)

To resolve this gap, this investigation formulates three precise, mutually reinforcing, and empirically falsifiable Research Questions:

* **RQ1 (Sequential Task Degradation):**  
  *Under strictly isomorphic token budgets, does a single-agent LLM configured with extended test-time reflection systematically outperform multi-agent collaborative architectures on low-decomposability, sequential reasoning tasks, and can this performance delta be quantitatively explained by inter-agent handoff token waste?*

* **RQ2 (Decomposability Inversion Hypothesis):**  
  *As task decomposability increases from medium (orthogonal rubric evaluation) to high (embarrassingly parallel claim verification), does the performance differential invert such that multi-agent systems achieve statistical parity or superiority over single-agent baselines under identical compute budgets?*

* **RQ3 (Coordination Overhead & Pareto Frontiers):**  
  *What is the quantitative relationship between the Coordination Overhead Ratio (COR)—defined as the ratio of inter-agent communication tokens to total task tokens—and task accuracy across different communication topologies (hierarchical vs. decentralized debate), and what Pareto-optimal token budget threshold is required for multi-agent coordination to yield positive marginal accuracy?*

---

## 6. Research Objectives

The research questions are converted into measurable, actionable engineering and empirical objectives:

1. **Objective 1 (Accounting Formalization):** Formulate and implement a deterministic, token-level audit harness that enforces isomorphic compute budgets across both single-agent and multi-agent systems, strictly capturing prompt, internal thinking/reasoning, inter-agent coordination, and output generation tokens.
2. **Objective 2 (Benchmark Stratification):** Construct a standardized, three-tiered evaluation benchmark spanning the Task Decomposability Spectrum ($\mathcal{D}_{\text{Low}}$, $\mathcal{D}_{\text{Med}}$, $\mathcal{D}_{\text{High}}$) using established, peer-reviewed public datasets (GSM8K/HotpotQA, Multi-Criteria Evaluation, and FEVER/Climate-FEVER).
3. **Objective 3 (Empirical Architecture Evaluation):** Execute controlled comparative experiments across single-agent (zero-shot CoT, self-consistency/best-of-$N$) and multi-agent (sequential pipeline, hierarchical delegation, multi-agent debate) topologies using identical underlying LLM engines (e.g., GPT-4o-mini, Claude 3.5 Haiku, Qwen 2.5/3).
4. **Objective 4 (Quantitative Metrics Formulation):** Define and compute the *Coordination Overhead Ratio (COR)* and model the empirical *Token-Accuracy Pareto Frontier* for each architecture-task combination, establishing the first empirical predictive boundary for multi-agent deployment efficiency.

---

## 7. Systematic Literature Review

The literature review synthesizes the current state of knowledge thematically across four core conceptual pillars, examining 10 peer-reviewed seminal and recent studies (complemented by critical 2025–2026 theoretical preprints).

```
+---------------------------------------------------------------------------------------------------+
|                                 TAXONOMY OF THE LITERATURE REVIEW                                 |
+---------------------------------------------------------------------------------------------------+
| 1. Foundations of Autonomous Multi-Agent Systems                                                  |
|    - Park et al. (ACM UIST 2023): Generative Agents, memory-reflection-planning architecture      |
|    - Wu et al. (COLM 2024): AutoGen conversational multi-agent framework                          |
|                                                                                                   |
| 2. Cost-Effective & Resource-Constrained Agent Architectures                                      |
|    - Gandhi et al. (ACM AIMLSystems 2024): BudgetMLAgent cost-reduction via model cascading       |
|    - Abbas & Kallinteris (Springer Minds & Machines 2025): Layered CoT verification in MAS        |
|                                                                                                   |
| 3. Evaluation Methodologies, Benchmarking, & Compute Normalization                                |
|    - Mohammadi, Li, Lo, Yip (ACM KDD 2025): Evaluation and benchmarking of LLM agents             |
|    - Gabauer (Springer Applied Intelligence 2026): SLR on hybrid architectures & compute normalization|
|    - Tran & Kiela (Stanford 2026 preprint): Equal thinking budgets & Data Processing Inequality  |
|                                                                                                   |
| 4. Communication Protocols, Topologies, & Task Specialization                                     |
|    - Sun et al. (IEEE ICASSP 2025): Markov-chain multi-agent debate and redundancy reduction      |
|    - Balasubramanian, Garg, Puvvadi (Springer LNNS 2026): Agent-to-agent communication survey     |
|    - He, Treude, Lo (ACM TOSEM 2025): Multi-agent systems in software engineering workflows       |
|    - Xi et al. (Springer Sci China Inf Sci 2025): Unified agent profiling and society taxonomy   |
+---------------------------------------------------------------------------------------------------+
```

### 7.1 Foundations of Autonomous Multi-Agent Systems
The formalization of LLM-based autonomous multi-agent systems began with the architectural framework introduced by **Park et al. (ACM UIST 2023)**. Demonstrating 25 generative agents inhabiting a simulated environment, Park et al. established that equipping agents with an episodic memory stream, recursive reflection mechanisms, and dynamic planning enables the emergence of sophisticated collective behaviors (e.g., autonomous information diffusion and coordinated social planning). However, this seminal work operated purely as a behavioral demonstration; it utilized legacy GPT-3.5 models, implemented no quantitative resource tracking, and evaluated believability via subjective human evaluation rather than objective task accuracy. 

Transitioning from simulated social environments to functional problem-solving, **Wu et al. (COLM 2024)** introduced *AutoGen*, a general-purpose programming framework centered on conversable agents. Wu et al. demonstrated that decomposing complex tasks (such as code generation and mathematical problem solving) into structured multi-agent conversations yields substantial performance gains over standard single-agent prompting. Despite its massive widespread adoption, AutoGen's foundational empirical evaluation introduced a major methodological confound: multi-agent configurations were granted unconstrained multi-turn conversational budgets, achieving higher success rates simply by consuming vastly greater cumulative test-time computation.

### 7.2 Cost-Effective & Resource-Constrained Agent Architectures
Recognizing that unconstrained agentic conversations induce unsustainable cloud API expenditures, **Gandhi et al. (ACM AIMLSystems 2024)** developed *BudgetMLAgent*, representing the primary peer-reviewed baseline for this proposal. BudgetMLAgent introduced an explicit cost-budgeting framework for automated machine learning (AutoML) tasks on the MLAgentBench benchmark. By deploying a specialized multi-agent pipeline (Planner, Coder, Reviewer, and Ask-the-Expert cascade), the authors achieved a 94.2% monetary cost reduction compared to a single-agent GPT-4 baseline, while simultaneously improving task completion rates from 22.72% to 32.95%. Crucially, however, Gandhi et al.'s cost efficiency was driven by **model substitution**—routing mundane subtasks to free or inexpensive models (Gemini-Pro, GPT-3.5) and reserving frontier models (GPT-4) solely for critical planning phases. This design conflated multi-agent architectural efficiency with model-tier arbitrage, leaving unresolved whether a multi-agent system provides efficiency advantages when all systems operate on identical models under identical compute quotas.

Addressing internal reasoning costs, **Abbas and Kallinteris (Springer Minds and Machines 2025)** investigated *Layered Chain-of-Thought (LCoT)* prompting within multi-agent networks. They demonstrated that structuring intermediate reasoning into hierarchical, verifiable layers evaluated by dedicated verifier agents significantly improves explainability and mitigates hallucination propagation in multi-step reasoning. Nonetheless, their framework introduced substantial token overhead due to redundant intermediate verification prompts, lacking an equal-compute baseline to determine whether allocating those extra tokens to a single model's deep internal reasoning (e.g., test-time compute scaling) would yield superior precision.

### 7.3 Evaluation Methodologies, Benchmarking, & Compute Normalization
As multi-agent architectures proliferated, empirical evaluation methodologies encountered severe scrutiny. In a comprehensive study presented at KDD '25, **Mohammadi, Li, Lo, and Yip (ACM KDD 2025)** audited agent benchmarking practices across GAIA, AgentBench, and MLAgentBench. They identified high output variance, stochastic execution, and absence of standardized cost accounting as critical threats to empirical validity. Mohammadi et al. underscored that less than 15% of published agent benchmarks normalize for monetary or computational budgets.

This methodological crisis was systematically analyzed by **Gabauer (Springer Applied Intelligence 2026)** in a systematic literature review. Gabauer evaluated conflicting literature on single- vs. multi-agent architectures, concluding that reported "multi-agent superiority" in over 70% of reviewed literature dissipated when compute budgets were normalized. Gabauer posited that hybrid architectures—integrating localized single-agent CoT deliberation with selective, high-level multi-agent routing—represent the future of agentic engineering, calling for rigorous benchmarks holding compute constant.

Parallel to these peer-reviewed surveys, the groundbreaking empirical preprint by **Tran and Kiela (Stanford, arXiv:2604.02460, 2026)** provided mathematical and empirical evidence for single-agent dominance. Conducting a 336-configuration study across frontier reasoning models (Qwen 3, DeepSeek-R1, Gemini 2.5), Tran and Kiela strictly equalized the total thinking-token budget between single agents (using best-of-$N$, majority voting, and extended reflection) and five multi-agent topologies (Sequential, Debate, Subtask-Parallel, Parallel-Roles, and Ensemble). Their findings were unequivocal: single-agent systems matched or outperformed every multi-agent configuration on multi-hop reasoning (GPQA). Grounding their analysis in the *Data Processing Inequality ($I(X; Z) \le I(X; Y)$)*, they demonstrated that serial natural-language handoffs between discrete agents compress and degrade the mutual information of the reasoning trace. Crucially, however, Tran and Kiela evaluated **only sequential, low-decomposability tasks**, failing to test whether their DPI penalty holds for orthogonal, embarrassingly parallel problem spaces.

### 7.4 Communication Protocols, Topologies, & Task Specialization
The mechanics of inter-agent communication represent the primary driver of coordination inefficiency. **Balasubramanian, Garg, and Puvvadi (Springer LNNS 2026)** established a taxonomy of agent-to-agent communication protocols across hub-and-spoke, peer-to-peer, and broadcast topologies. They observed that unconstrained natural-language communication introduces massive linguistic redundancy, where up to 40% of transmitted tokens consist of formatting boilerplate and conversational framing rather than informational entropy.

To prune this conversational overhead, **Sun et al. (IEEE ICASSP 2025)** proposed a Markov-chain-based multi-agent debate framework for hallucination detection. By constraining debate rounds to formal state transitions along a Markov chain, Sun et al. pruned redundant discursive cycles, outperforming unconstrained debate baselines while reducing token overhead. In the software engineering domain, **He, Treude, and Lo (ACM TOSEM 2025)** conducted an extensive review of multi-agent systems across the Software Development Life Cycle (SDLC). They highlighted that while agent specialization (e.g., separating architecture design from test synthesis) successfully manages conceptual complexity, coordination bottlenecks and cascading specification errors frequently derail downstream agents. Finally, **Xi et al. (Springer Science China Information Sciences 2025)** presented a monumental survey establishing the unified Profile-Memory-Planning-Action framework, observing that multi-agent cooperation achieves optimal efficiency only when subtask boundaries align cleanly with agent personas—a theoretical proposition that directly motivates our investigation into task decomposability.

---

## 8. Literature Review Comparison Table

The following matrix synthesizes the 10 core peer-reviewed studies (and contextually incorporates the motivating preprints) strictly adhering to the six required dimensions:

| # | Paper Citation & Venue | Research Problem Addressed | Methodology / Architecture | Benchmark Dataset / Context | Key Findings & Quantitative Claims | Identified Limitations & Research Gaps |
|---|---|---|---|---|---|---|
| **1** | **Park et al. (2023)**<br>*ACM UIST '23*<br>DOI: 10.1145/3586183.3606763 | Simulating believable human social dynamics using autonomous LLM agents. | 25 generative agents; Memory Stream, Recursive Reflection, and Hierarchical Planning modules. | Custom sandbox environment ("Smallville"); 1,000+ interactions; human evaluation (n=25). | Emergent social coordination (e.g., spontaneous party planning); higher believability than ablated baselines. | Evaluated purely via qualitative human ratings; single-domain sandbox; no token accounting or compute normalization. |
| **2** | **Wu et al. (2024)**<br>*COLM 2024*<br>OpenReview: tEAF9LBdgu | Enabling flexible multi-agent application development via structured conversations. | Conversable agents supporting LLM, human, and tool execution across dynamic conversation graphs. | Math reasoning (GSM8K), code generation (HumanEval), and multi-agent chat tasks. | Multi-agent conversation achieved higher task success than single-agent zero-shot prompting across all tasks. | Performance gains confounded by unconstrained test-time tokens and turns; no equal-budget baseline. |
| **3** | **Gandhi et al. (2024)**<br>*(BudgetMLAgent)*<br>*ACM AIMLSystems '24*<br>DOI: 10.1145/3703412.3703416 | Mitigating the prohibitive monetary cost of multi-agent LLM systems in ML engineering. | Budget-constrained multi-agent pipeline (Planner, Coder, Reviewer) with tiered model cascading. | **MLAgentBench** (11 real-world ML engineering tasks, e.g., CIFAR-10 classification, NLP). | **94.2% cost reduction** vs. GPT-4 single-agent; success rate improved from **22.72% to 32.95%**. | **Model-choice confounded with architecture:** cost savings driven by cheaper models (Gemini-Pro), not pure coordination efficiency; single domain. |
| **4** | **He, Treude, & Lo (2025)**<br>*ACM TOSEM 34(5)*<br>DOI: 10.1145/3712003 | Systematizing multi-agent LLM architectures across software engineering workflows. | Systematic Literature Review (SLR) covering 100+ studies; taxonomy of SDLC agent coordination. | Secondary literature corpus of empirical and theoretical software engineering studies. | Multi-agent specialization reduces cognitive complexity in code design, review, and test synthesis. | Review paper; lacks empirical experiments; reveals that over 80% of SE agent studies fail to control for token expenditure. |
| **5** | **Xi et al. (2025)**<br>*Sci. China Inf. Sci. 68(1)*<br>DOI: 10.1007/s11432-024-4222-0 | Comprehensive unification of LLM agent architectures, society mechanisms, and scaling. | 86-page survey formulating the Profile-Memory-Planning-Action framework and social cooperation types. | Exhaustive corpus of 400+ foundation agent systems and multi-agent interaction paradigms. | Establishes that agent society performance depends strictly on alignment between agent profile and task structure. | Qualitative survey; provides no empirical cost-performance Pareto curves or budget-matched comparisons. |
| **6** | **Mohammadi et al. (2025)**<br>*ACM KDD '25*<br>DOI: 10.1145/3711896.3736570 | Inconsistent, unreliable, and cost-unaware benchmarking of stochastic LLM agent systems. | Methodological audit of agent evaluation protocols across task success, reliability, and cost. | Standard agent benchmarks including GAIA, AgentBench, and MLAgentBench. | High output variance across identical runs; identified lack of compute-normalized metrics as an urgent crisis. | Methodological critique; does not introduce a novel empirical benchmark or test task decomposability. |
| **7** | **Sun et al. (2025)**<br>*IEEE ICASSP 2025*<br>IEEE Xplore: 10889448 | Detecting hallucinations in generative text without costly external retrieval or model retraining. | Two-stage architecture: claim decomposition followed by Markov-Chain Multi-Agent Debate. | Generative QA, summarization, and claim verification datasets. | Markov structure successfully pruned circular debate arguments, improving detection accuracy by 14.2%. | Domain restricted to hallucination verification; still multiplies total token cost vs. single-agent verification. |
| **8** | **Abbas & Kallinteris (2025)**<br>*Minds & Machines (Springer)*<br>arXiv: 2501.18645 | Unverified intermediate inferences and lack of explainability in multi-agent reasoning chains. | Layered Chain-of-Thought (LCoT): multi-agent architecture with layered verification checkpoints. | Complex multi-step reasoning benchmarks (arithmetic, commonsense, and symbolic logic). | Layered verification prevented early error propagation, yielding higher verified step-level fidelity. | Extra verification layers dramatically inflate token usage; no equal-budget comparison against single-agent CoT. |
| **9** | **Balasubramanian et al. (2026)**<br>*Springer LNNS vol. 2005*<br>DOI: 10.1007/978-3-032-27691-9_4 | Communication bottlenecks and token inefficiency in unconstrained agent message passing. | Systematic survey of communication schemas, network topologies, and message compression in MAS. | Comprehensive review of inter-agent messaging protocols across peer-to-peer and centralized MAS. | Unstructured natural language communication introduces up to 40% non-informative syntactic overhead. | Literature survey; does not empirically test task decomposability or quantify token budget tradeoffs. |
| **10** | **Gabauer (2026)**<br>*Applied Intelligence 56:325*<br>DOI: 10.1007/s10489-026-07340-9 | Conflicting empirical claims regarding single-agent vs. multi-agent architectural dominance. | Systematic literature review and position paper evaluating hybrid architectures and evaluation science. | Corpus of comparative agent studies published between 2023 and 2025. | Confirms that multi-agent superiority claims largely disappear under rigorous compute normalization. | Conceptual position paper; lacks de novo empirical benchmark experiments isolating task decomposability. |
| *P1* | *Tran & Kiela (2026)*<br>*(Motivating Preprint)*<br>*arXiv: 2604.02460* | Investigating multi-agent vs. single-agent performance under strictly matched thinking token budgets. | 336 configurations; single-agent (best-of-N, CoT) vs. 5 MAS topologies across Qwen 3, DeepSeek-R1. | GPQA Diamond, GSM8K (multi-hop, sequential, tightly coupled reasoning). | **Single-agent wins or ties in every configuration;** Data Processing Inequality explains handoff losses. | **Exclusively evaluated low-decomposability, sequential tasks;** never tested parallelizable/decomposable subgoals. |
| *P2* | *Kim et al. (2025)*<br>*(Motivating Preprint)*<br>*arXiv: 2512.08296* | Establishing quantitative scaling laws for agent systems across topologies and capabilities. | Controlled evaluation of 180 configurations varying model tiers, coordination structures, and tasks. | Multi-domain agentic benchmarks (web navigation, coding, interactive environment tasks). | Agent performance governed by joint scaling of model strength and topology; identifies "agentic" regimes. | Preprint; cost modeled primarily in financial spend rather than strictly controlled, granular token budgets. |

---

## 9. Proposed Research Methodology

### 9.1 Research Approach & Design Justification
This study adopts a rigorous **Experimental Computer Science and Quantitative Benchmark Methodology** adhering to Design Science Research principles. Because our objective is to isolate the causal effect of *Task Decomposability* on *Coordination Efficiency*, observational or survey-based approaches are invalid. The experimental design strictly controls foundation model capability, total token budget, and environmental conditions while systematically manipulating:
1. **Independent Variable 1: System Architecture ($\mathcal{A}$)** — Single-Agent vs. Multi-Agent Topologies.
2. **Independent Variable 2: Task Decomposability ($\mathcal{D}$)** — Low vs. Medium vs. High.
3. **Independent Variable 3: Total Token Budget Quota ($B \in \{1k, 2k, 4k, 8k\}$ tokens)**.

```
+---------------------------------------------------------------------------------------------------+
|                                 EXPERIMENTAL ARCHITECTURE SCHEMATIC                                |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
| [TASK INPUT] ----> STRATIFIED BY DECOMPOSABILITY (D)                                              |
|                      |-- D_Low : Sequential Multi-Hop Reasoning (GSM8K / HotpotQA)                 |
|                      |-- D_Med : Multi-Criteria Evaluation (Rubric Scoring / Review)              |
|                      |-- D_High: Embarrassingly Parallel Verification (FEVER Fact-Checking)        |
|                                                                                                   |
|                                                |                                                  |
|                        +-----------------------+-----------------------+                          |
|                        |                                               |                          |
|                        v                                               v                          |
|             CONDITION 1: SINGLE-AGENT                       CONDITION 2: MULTI-AGENT              |
|             (Baseline Architecture)                         (Collaborative Team)                  |
|                        |                                               |                          |
|            - Zero-Shot Chain-of-Thought                     - Topology A: Sequential Pipeline     |
|            - Self-Consistency (Best-of-N)                   - Topology B: Hierarchical Subagents  |
|            - Extended Thinking / Reflection                 - Topology C: Multi-Agent Debate      |
|                        |                                               |                          |
|                        v                                               v                          |
|            +-----------------------+                       +-----------------------+              |
|            | TOTAL BUDGET MONITOR  |                       | TOTAL BUDGET MONITOR  |              |
|            | B_Single = Prompt +   |                       | B_Multi = Prompt +    |              |
|            |            Thinking + |                       |           Thinking +  |              |
|            |            Output     |                       |       *COORDINATION* +|              |
|            |                       |                       |           Output      |              |
|            +-----------------------+                       +-----------------------+              |
|                        |                                               |                          |
|                        +-----------------------+-----------------------+                          |
|                                                |                                                  |
|                                                v                                                  |
|                         ISOMORPHIC BUDGET CONSTRAINT: B_Single == B_Multi                         |
|                                                |                                                  |
|                                                v                                                  |
|                                   EVALUATION & PARETO PROFILING                                   |
|                         - Accuracy Delta (Multi - Single)                                         |
|                         - Coordination Overhead Ratio (COR)                                       |
|                         - Information Handoff Degradation Analysis (DPI)                          |
+---------------------------------------------------------------------------------------------------+
```

### 9.2 The Isomorphic Token-Budget Accounting Framework
To eliminate the fatal methodological flaws of prior literature, we establish a formal, unified token-accounting equation:

$$\text{Budget}_{\text{Total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$

Where:
* $T_{\text{input}}$ represents user prompt tokens.
* $T_{\text{reasoning}}$ represents model-internal chain-of-thought or reasoning/thinking tokens.
* $T_{\text{coordination}}$ represents **all inter-agent natural language communication, role-prompting headers, critique handoffs, and serialization overhead**. (For single-agent baselines, $T_{\text{coordination}} \equiv 0$).
* $T_{\text{output}}$ represents the final synthesized answer tokens.

**Budget Enforcement Protocol:** When testing at a target budget $B$ (e.g., $B = 4,000$ tokens):
* **Single-Agent Baseline:** The single model is allocated $B - T_{\text{input}}$ tokens entirely dedicated to deep internal reasoning (extended chain-of-thought) or $k$ parallel self-consistency paths whose cumulative tokens equal $B$.
* **Multi-Agent System:** The orchestrator strictly logs every token exchanged between agents ($T_{\text{coordination}}$). Once the cumulative sum reaches $B$, execution halts, and the final agent must emit the terminal answer using remaining headroom.

### 9.3 System Topologies Under Evaluation
All architectures utilize the identical underlying LLM engine (e.g., GPT-4o-mini or Claude 3.5 Haiku via API, and local Qwen 2.5/3-27B for deterministic local replication):
1. **Single-Agent Baselines:**
   * *Baseline 1 (Direct Extended CoT):* Monolithic agent with explicit thinking budget.
   * *Baseline 2 (Self-Consistency / Best-of-$N$):* $N$ independent single-agent reasoning paths sampled up to equal budget $B$, aggregated via majority voting.
2. **Multi-Agent Topologies:**
   * *Topology A (Sequential Pipeline):* Agent 1 (Decomposer) $\to$ Agent 2 (Worker) $\to$ Agent 3 (Verifier).
   * *Topology B (Hierarchical Router/Delegator):* A central Coordinator decomposes the task, dispatches subgoals to $M$ parallel subagents, and aggregates intermediate returns.
   * *Topology C (Decentralized Multi-Agent Debate):* Multiple specialized persona agents debate in structured rounds until consensus is reached or budget $B$ is exhausted.

---

## 10. Data Source, Benchmarks, and Data Collection

### 10.1 Data Source Selection across the Decomposability Spectrum
Rather than fabricating synthetic benchmarks, this study utilizes gold-standard, peer-reviewed public datasets stratified across three distinct tiers of the Decomposability Spectrum:

```
DECOMPOSABILITY SPECTRUM:
[Low Decomposability (D_Low)]  ----->  [Medium Decomposability (D_Med)]  ----->  [High Decomposability (D_High)]
GSM8K / HotpotQA                      Multi-Criteria Rubric Scoring             FEVER / Climate-FEVER
(Sequential, Multi-Hop Proofs)        (Orthogonal Sub-evaluations)               (Disjoint Claim Verification)
High Inter-Agent Handoff Dependency   Moderate Context Sharing                  Zero Mutual Dependency Across Items
```

1. **Tier 1: Low Decomposability ($\mathcal{D}_{\text{Low}}$) — Sequential Reasoning:**
   * **Dataset:** Subsets of **GSM8K** (grade-school math word problems) and **HotpotQA** (multi-hop question answering).
   * **Structural Property:** High step-to-step coupling. Step $n+1$ requires the exact deductive output of step $n$. Cannot be parallelized without complete state sharing.
   * **Sample Size:** 50 curated multi-hop instances.
2. **Tier 2: Medium Decomposability ($\mathcal{D}_{\text{Med}}$) — Multi-Criteria Evaluation:**
   * **Dataset:** **Multi-Dimensional Text/Code Evaluation Benchmarks** (evaluating complex artifacts across orthogonal rubric criteria: e.g., Correctness, Security, Efficiency, Documentation).
   * **Structural Property:** Subtasks share the underlying artifact but evaluate independent dimensions. Aggregation requires consensus, but individual evaluations are orthogonal.
   * **Sample Size:** 50 curated multi-criteria evaluation tasks.
3. **Tier 3: High Decomposability ($\mathcal{D}_{\text{High}}$) — Embarrassingly Parallel Verification:**
   * **Dataset:** **FEVER / Climate-FEVER Claim Verification** (batches of $K=5$ independent claims derived from mutually disjoint knowledge corpora).
   * **Structural Property:** Zero mutual information between claims. Subtask $i$ can be evaluated with zero knowledge of subtask $j$. Inter-agent communication is completely unnecessary during deliberation.
   * **Sample Size:** 50 multi-claim verification sets (250 distinct claims).

### 10.2 Data Collection & Telemetry Logging Pipeline
* **Telemetry Harness:** A custom Python execution harness instrumented with raw API usage loggers. For every invocation, the harness captures exact prompt tokens, completion tokens, reasoning tokens (from provider usage metadata), latency (ms), and cost.
* **Trace Serialization:** All intermediate agent-to-agent messages are serialized to structured JSON Lines logs (`.scratch/traces/`) recording timestamp, sender agent, receiver agent, message content, and exact token count.
* **Replication & Determinism:** Temperature is fixed at $\tau = 0.2$ to minimize sampling noise while maintaining natural linguistic variation; 3 repeat trials per configuration are executed to compute standard errors.

---

## 11. Evaluation Plan & Analytical Metrics

The proposed research will evaluate system behavior using a multi-dimensional quantitative framework:

### 11.1 Primary Performance Metric: Task Accuracy ($\text{Acc}$)
Accuracy is calculated against ground-truth benchmark labels:
* For mathematical reasoning (GSM8K): Exact string/numeric match.
* For multi-hop QA (HotpotQA): Token-level F1 score and Exact Match (EM).
* For claim verification (FEVER): Precision, Recall, and Accuracy ($Y \in \{\text{Supported}, \text{Refuted}, \text{NotEnoughInfo}\}$).

### 11.2 Core Efficiency Metric: Coordination Overhead Ratio (COR)
We define the **Coordination Overhead Ratio (COR)** as:

$$\text{COR} = \frac{T_{\text{coordination}}}{T_{\text{total}}} = \frac{\sum_{m \in \mathcal{M}} \text{Tokens}(m)}{\text{Budget}_{\text{Total}}}$$

Where $\mathcal{M}$ is the set of all inter-agent messages. A higher COR indicates that a larger fraction of the compute budget was squandered on team coordination rather than substantive problem solving.

### 11.3 Theoretical Metric: Mutual Information Handoff Degradation ($\Delta I$)
To test the *Data Processing Inequality* hypothesis, we measure semantic drift across agent handoffs in sequential pipelines using embedding cosine similarity and mutual information proxies:

$$\Delta I_t = \text{Sim}\left(E(\text{Context}_t), E(\text{Handoff}_{t \to t+1})\right)$$

### 11.4 Pareto Efficiency Frontiers
For each task tier ($\mathcal{D}_{\text{Low}}, \mathcal{D}_{\text{Med}}, \mathcal{D}_{\text{High}}$), we construct **Token-Accuracy Pareto Curves**: plotting Task Accuracy on the $y$-axis against Total Token Budget ($B \in \{1k, 2k, 4k, 8k\}$) on the $x$-axis.
* **Hypothesis Test 1 ($\mathcal{D}_{\text{Low}}$):** $\text{Acc}_{\text{Single}}(B) > \text{Acc}_{\text{Multi}}(B)$ across all $B$. Multi-agent Pareto curve lies strictly below single-agent curve due to $\text{COR} > 0.35$.
* **Hypothesis Test 2 ($\mathcal{D}_{\text{High}}$):** $\text{Acc}_{\text{Multi}}(B) \ge \text{Acc}_{\text{Single}}(B)$. Multi-agent Pareto curve matches or exceeds single-agent curve because $\text{COR} \to 0$ and subagent specialization dominates.

---

## 12. Expected Outcomes

The investigation anticipates delivering four foundational empirical and theoretical outcomes:
1. **Resolution of the 2024–2026 MAS Efficiency Debate:** Unambiguous empirical proof that neither single-agent nor multi-agent systems are globally superior; rather, **Task Decomposability ($\mathcal{D}$)** is the primary governing predictor of multi-agent efficiency under equal compute.
2. **Empirical Validation of the DPI Penalty:** Demonstration that in sequential multi-hop tasks ($\mathcal{D}_{\text{Low}}$), inter-agent handoff communication consumes between 30% to 50% of the token budget, resulting in a statistically significant accuracy degradation ($p < 0.01$) compared to compute-matched single agents.
3. **Identification of the Multi-Agent Break-Even Point:** Identification of the threshold on the decomposability spectrum where multi-agent architectures transition from computational liabilities into efficiency assets.
4. **An Open-Source Equal-Compute Agent Benchmarking Harness:** A reusable, fully documented Python framework (`EqualCompute-Bench`) providing standard token accounting, automated budget enforcement, and telemetry logging for community use.

*(Note: Per the academic integrity guidelines, these outcomes represent rigorously formulated empirical hypotheses and expected scientific deliverables, not pre-claimed proven facts).*

---

## 13. Significance of the Research

### 13.1 Academic Contribution
This research directly advances the emerging science of compound AI systems. By transitioning the multi-agent literature away from unnormalized, ad-hoc prompt evaluations and into compute-normalized experimental regimes, this study bridges theoretical information theory (Data Processing Inequality) with empirical systems engineering. The resulting publication is tailored directly for top-tier indexing (ACM/IEEE transactions, Core A* conferences, or Q1 high-impact survey/empirical venues such as *ACM Computing Surveys* or *IEEE TKDE*).

### 13.2 Practical & Business Contribution
For organizations deploying LLM systems within enterprise business environments—the primary focus of *Methods in Business Research*:
* **Capital Allocation & Inference Cost Reduction:** Enterprises spending millions on foundation model API tokens can utilize our predictive framework to eliminate wasteful multi-agent architectures on tasks that are inherently sequential, retaining single-agent pipelines with extended reasoning tokens.
* **Architectural Decision Matrix:** Engineering leaders will receive an actionable decision tree: evaluate task decomposability first; deploy multi-agent orchestration only when subtask independence justifies the coordination overhead.

---

## 14. References (Strict IEEE Referencing Format)

[1] J. S. Park, J. C. O'Brien, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, "Generative agents: Interactive simulacra of human behavior," in *Proc. 36th Annu. ACM Symp. User Interface Softw. Technol. (UIST '23)*, San Francisco, CA, USA, 2023, pp. 1–22, doi: 10.1145/3586183.3606763.

[2] Q. Wu *et al.*, "AutoGen: Enabling next-gen LLM applications via multi-agent conversation," in *Proc. 1st Conf. Lang. Model. (COLM 2024)*, Philadelphia, PA, USA, 2024. [Online]. Available: https://openreview.net/forum?id=tEAF9LBdgu

[3] S. Gandhi, M. Patwardhan, L. Vig, and G. Shroff, "BudgetMLAgent: A cost-effective LLM multi-agent system for automating machine learning tasks," in *Proc. 4th Int. Conf. AI-ML Syst. (AIMLSystems '24)*, Baton Rouge, LA, USA, 2024, Art. no. 4, pp. 1–10, doi: 10.1145/3703412.3703416.

[4] J. He, C. Treude, and D. Lo, "LLM-based multi-agent systems for software engineering: Literature review, vision, and the road ahead," *ACM Trans. Softw. Eng. Methodol. (TOSEM)*, vol. 34, no. 5, Art. no. 102, pp. 1–30, Jan. 2025, doi: 10.1145/3712003.

[5] Z. Xi *et al.*, "The rise and potential of large language model based agents: A survey," *Sci. China Inf. Sci.*, vol. 68, no. 2, Art. no. 121101, pp. 1–35, Feb. 2025, doi: 10.1007/s11432-024-4222-0.

[6] M. Mohammadi, Y. Li, J. Lo, and W. Yip, "Evaluation and benchmarking of LLM agents: A survey," in *Proc. 31st ACM SIGKDD Conf. Knowl. Discov. Data Min. (KDD '25)*, 2025, pp. 1–12, doi: 10.1145/3711896.3736570.

[7] X. Sun, J. Li, Y. Zhong, D. Zhao, and R. Yan, "Towards detecting LLMs hallucination via Markov chain-based multi-agent debate framework," in *Proc. IEEE Int. Conf. Acoust., Speech Signal Process. (ICASSP 2025)*, Hyderabad, India, 2025, pp. 1–5, doi: 10.1109/ICASSP49660.2025.10889448.

[8] T. Abbas and N. Kallinteris, "Layered chain-of-thought prompting for multi-agent LLM systems: A comprehensive approach to explainable large language models," *Minds Mach.*, vol. 35, Art. no. 12, pp. 1–24, 2025, doi: 10.1007/s11023-025-09680-1.

[9] A. Balasubramanian, S. Garg, and M. Puvvadi, "A comprehensive survey on agent-to-agent communication in multi-agent LLM systems," in *Data Processing and Networking (ICDPN 2025)*, ser. Lecture Notes in Networks and Systems, A. Swaroop et al., Eds., vol. 2005. Cham, Switzerland: Springer, 2026, pp. 45–62, doi: 10.1007/978-3-032-27691-9_4.

[10] C. Gabauer, "LLM-based agent systems: A systematic literature review and position on hybrid architectures and evaluation frameworks," *Appl. Intell.*, vol. 56, Art. no. 325, pp. 1–28, 2026, doi: 10.1007/s10489-026-07340-9.

[11] D. Tran and D. Kiela, "Single-agent LLMs outperform multi-agent systems on multi-hop reasoning under equal thinking token budgets," *arXiv preprint arXiv:2604.02460*, Apr. 2026. [Online]. Available: https://arxiv.org/abs/2604.02460

[12] Y. Kim *et al.*, "Towards a science of scaling agent systems," *arXiv preprint arXiv:2512.08296*, Dec. 2025. [Online]. Available: https://arxiv.org/abs/2512.08296
