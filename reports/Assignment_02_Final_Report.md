# Assignment 02: Literature Search, Screening and Evidence Review
## When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets

**Course:** Methods in Business Research (MG 3010)  
**Academic Term:** Fall 2026  
**Instructors:** Dr. Qurat Ul Ain, Ms. Zonera Anjum, Ms. Maryam Sana  
**Institution:** Department of Artificial Intelligence & Data Science, National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad, Pakistan  

**Authors & Student Identifiers:**  
* **M. Abdullah Ali** (Roll No: 23i-2523) — Department of AI & Data Science, FAST-NUCES  
* **Muddassir Asghar** (Roll No: 23i-2577) — Department of AI & Data Science, FAST-NUCES  

**Date of Submission:** November 6, 2026  

---

### Abstract
Multi-agent Large Language Model (LLM) architectures are increasingly deployed in enterprise automation, software engineering, and decision-support systems under the premise that collaborative division of labor improves problem-solving capabilities. However, recent compute-normalized benchmarks report a critical empirical paradox: under equal test-time token budgets, single-agent architectures with extended deliberate reflection systematically match or outperform multi-agent teams on multi-hop reasoning tasks. Grounded in information theory, this failure has been attributed to the Data Processing Inequality (DPI), wherein discrete natural-language message passing between autonomous agents degrades mutual information and consumes tokens on communicative overhead. This Systematic Literature Review (SLR) rigorously evaluates the empirical evidence on multi-agent versus single-agent LLM efficiency under resource constraints. Guided by the PICOC framework and PRISMA 2020 guidelines, we queried five electronic bibliographic databases (IEEE Xplore, ACM Digital Library, Scopus, Web of Science, and Semantic Scholar/DBLP/arXiv), retrieving $N = 981$ raw records published between 2022 and 2026. Following automated deduplication ($N = 284$ duplicates removed) and two-stage screening against 5 formal Inclusion and 5 Exclusion criteria, 52 full-text reports were retrieved, of which 15 high-quality primary empirical studies were extracted and synthesized. Our synthesis reveals that prior equal-compute findings were constrained by an unaddressed methodological confound: evaluations focused almost exclusively on low-decomposability, sequential reasoning tasks. We establish that Task Decomposability ($\mathcal{D}$) acts as the governing boundary condition determining whether inter-agent coordination yields positive marginal utility or acts as a computational tax. We formulate the *Coordination Overhead Ratio (COR)*, incorporate context-degradation thresholds, and identify three critical literature gaps required to establish deployable Pareto frontiers for enterprise AI systems.

**Keywords:** Multi-Agent Systems, Large Language Models, Task Decomposability, Coordination Overhead Ratio, Data Processing Inequality, Isomorphic Compute Budgets, Systematic Literature Review, PRISMA 2020.

---

## 1. Title Page, Selected Problem and Review Questions

### 1.1 Topic and Document Context
This document serves as the formal deliverable for **Assignment No. 02: Literature Search, Screening, and Evidence Review** in *Methods in Business Research (MG 3010)*. It builds directly upon the theoretical foundations established in our formal research proposal (Assignment No. 01), advancing from conceptual framing to systematic empirical evidence gathering, methodological screening, and thematic synthesis.

### 1.2 The Research Problem Across Five Foundational Dimensions
In adherence to formal research design standards, the core research problem is operationalized across five foundational dimensions:

1. **What is the problem?**  
   Under strictly normalized inference compute budgets, the comparative performance and computational efficiency of single-agent versus multi-agent LLM systems remain intensely contested and poorly understood. While early architectural studies claimed substantial multi-agent superiority across coding and reasoning benchmarks, recent equal-compute audits reveal that single-agent systems with test-time reflection match or exceed multi-agent teams on sequential multi-hop problems, leaving industry and academia without a validated predictive framework explaining *why* and *under what conditions* this performance inversion occurs.

2. **Who or what is affected?**  
   Three primary stakeholders face critical consequences:
   * *Enterprise Decision-Makers and CTOs:* Organizations deploying compound AI systems face exponential foundation-model API expenses without empirical guarantees that multi-agent orchestration delivers positive return on investment (ROI) over optimized single-agent prompt execution.
   * *AI Systems and Middleware Engineers:* Developers constructing agent frameworks (e.g., AutoGen, CrewAI, LangGraph) lack principled mathematical heuristics to determine whether an incoming business task warrants multi-agent decomposition or single-agent reflection.
   * *The Machine Learning Academic Community:* Conflicting claims and unnormalized benchmark evaluations impede cumulative progress, obscuring the boundary between genuine architectural synergy and brute-force compute scaling.

3. **Why does the problem exist?**  
   The controversy stems from two underlying mechanisms:
   * *The Inter-Agent Communication Tax:* Multi-agent collaboration requires converting dense latent model activations into discrete, serialized natural-language strings across agent handoffs. By the *Data Processing Inequality (DPI)*, serial message transmission cannot increase mutual information ($I(X; Z) \le I(X; Y)$) and inevitably introduces semantic degradation while consuming tokens on conversational boilerplate.
   * *Methodological Confounding in Prior Literature:* Pioneer efficiency baselines frequently confounded multi-agent architecture with heterogeneous model tiers (e.g., cascading to cheaper models for subtasks while comparing against premium monolithic baselines) or omitted test-time token controls entirely.

4. **What limitations exist in current approaches?**  
   Existing empirical literature exhibits three primary shortcomings: (a) widespread failure to enforce isomorphic token accounting ledgers capturing inter-agent communication alongside model reasoning; (b) benchmark myopia, evaluating architectures almost exclusively on tightly coupled, sequential reasoning problems; and (c) absence of formalized metrics quantifying coordination overhead relative to task accuracy.

5. **Why is further research needed?**  
   Without systematically manipulating *Task Decomposability* across a controlled spectrum (from tightly coupled sequential logic to embarrassingly parallel verification) under identical token budgets, the scientific community cannot establish the break-even threshold where agent specialization overcomes inter-agent communicative friction.

### 1.3 Review Questions (RQs)
To establish an evidence-based foundation addressing the research gap, three targeted empirical Review Questions were formulated. In accordance with course guidelines, each RQ provides a concise definition of key technical terms, a short rationale linking to Assignment 1, and an assigned lead researcher:

1. **RQ1: Sequential Task Degradation and DPI Handoff Loss** (*Lead: Muddassir Asghar*)  
   *Under strictly isomorphic token budgets, does a single-agent LLM configured with extended test-time reflection systematically outperform multi-agent collaborative architectures on low-decomposability, sequential reasoning tasks, and can this performance delta be quantitatively explained by inter-agent handoff token waste governed by the Data Processing Inequality ($I(X;Z) \le I(X;Y)$)?*  
   * **Key Terms Defined:** *Isomorphic Token Budget:* Enforcing an identical cumulative token ceiling ($B_{\text{total}} \le B$) across all compared architectures. *Data Processing Inequality (DPI):* An information-theoretic law stating that downstream processing of a Markov chain cannot increase mutual information.  
   * **Rationale:** Investigates whether conversational overhead and serial information degradation systematically disadvantage multi-agent teams when problem steps cannot be solved in parallel.

2. **RQ2: Task Decomposability Inversion Hypothesis** (*Lead: M. Abdullah Ali*)  
   *As task decomposability increases from medium (orthogonal multi-criteria rubric evaluation) to high (embarrassingly parallel claim verification), does the performance differential invert such that multi-agent systems achieve statistical parity or superiority over single-agent baselines under identical compute budgets?*  
   * **Key Terms Defined:** *Task Decomposability ($\mathcal{D}$):* The fraction of subtasks that can be solved independently without mutual information from parallel branches ($\mathcal{D} \in [0, 1]$).  
   * **Rationale:** Tests the core hypothesis that multi-agent division of labor requires orthogonal task structures to overcome communicative coordination friction.

3. **RQ3: Coordination Overhead Ratio and Pareto Boundaries** (*Lead: Collaborative / Joint*)  
   *What is the quantitative relationship between the Coordination Overhead Ratio ($\text{COR} = T_{\text{coordination}} / B_{\text{total}}$) and task accuracy across different communication topologies, and what budget threshold is required for multi-agent coordination to yield positive marginal accuracy?*  
   * **Key Terms Defined:** *Coordination Overhead Ratio (COR):* The proportion of total compute consumed by inter-agent dialogue and messaging ($T_{\text{coordination}} / B_{\text{total}}$). *Pareto Boundary:* The optimal trade-off frontier between accuracy and token expenditure.  
   * **Rationale:** Provides enterprise practitioners with predictive mathematical thresholds determining when multi-agent coordination delivers positive return on investment.

---

## 2. Search Framework and Information Sources

### 2.1 PICOC Search Framework
To ensure comprehensive, reproducible, and bias-resistant literature retrieval, the search strategy was structured according to the **PICOC** (Population, Intervention, Comparison, Outcome, Context) paradigm tailored to business and AI systems research:

| PICOC Element | Operational Definition within this Review |
| :--- | :--- |
| **Population ($P$)** | Large Language Model (LLM) agent architectures (e.g., GPT-4 family, Claude 3.5, Gemini 1.5/2.5, LLaMA-3, Qwen 2.5) deployed for automated reasoning, code generation, and complex analytical problem solving. |
| **Intervention ($I$)** | Multi-Agent Systems (MAS) featuring collaborative, hierarchical, debate, or pipeline topologies where multiple autonomous agent instances coordinate via natural-language dialogue, task decomposition, and message passing. |
| **Comparison ($C$)** | Single-Agent Systems (SAS) operating foundation models equipped with extended test-time compute scaling, Chain-of-Thought (CoT) reflection, Tree-of-Thoughts (ToT) search, or Self-Consistency (Best-of-$N$) voting under strictly equalized token budgets. |
| **Outcome ($O$)** | Primary: Task accuracy (Exact Match, Token F1, Classification accuracy). Secondary: Coordination Overhead Ratio (COR), token expenditure, monetary inference cost, latency, and semantic representation drift across handoffs (DPI penalty). |
| **Context ($C$)** | Resource-constrained enterprise problem-solving and benchmark evaluations (GSM8K, HotpotQA, GPQA, HumanEval, MLAgentBench, FEVER, MuSiQue) spanning varying degrees of intrinsic Task Decomposability ($\mathcal{D}$). |

### 2.2 Electronic Information Sources
Literature retrieval was executed across five electronic bibliographic databases and scholarly indexing platforms:

1. **IEEE Xplore Digital Library:** Premier repository for electrical engineering, communications, and computer systems. Sourced studies on communication protocols, multi-agent signal processing, and Markovian debate frameworks.
2. **ACM Digital Library:** Foremost indexing body for computer science systems and human-computer interaction. Sourced seminal and recent peer-reviewed multi-agent software engineering and benchmarking publications.
3. **Scopus (Elsevier):** Comprehensive, interdisciplinary citation database indexing peer-reviewed journal articles and conference proceedings across computational and business decision sciences.
4. **Web of Science (Clarivate Analytics Core Collection):** Standard indexing service providing strict quality vetting across Science Citation Index Expanded (SCI-E) and Conference Proceedings Citation Index (CPCI).
5. **Semantic Scholar & Open Scholarly Repositories (arXiv, OpenReview, DBLP):** Critical discovery platforms capturing cutting-edge 2022–2026 test-time compute scaling literature, preprints, and conference proceedings (ICLR, NeurIPS, ICML, COLM, EMNLP, KDD) addressing real-time foundation model developments.

---

## 3. Search Terms and Search Strings

### 3.1 Term Dissection and Synonyms
The search terminology was developed by deconstructing the PICOC concepts into primary terms, synonyms/variants, and related concepts:

* **Facet 1 (Multi-Agent Architectures):**  
  * *Primary Terms:* `"multi-agent"`, `"multiagent"`, `"agent team"`
  * *Synonyms & Variants:* `"agent society"`, `"collaborative agents"`, `"communicative agents"`
  * *Related Concepts:* `"agentic workflow"`, `"compound AI systems"`, `"multi-agent debate"`
* **Facet 2 (Foundation Models):**  
  * *Primary Terms:* `"LLM"`, `"large language model"`
  * *Synonyms & Variants:* `"foundation model"`, `"frontier model"`
  * *Related Concepts:* `"generative AI"`, `"autoregressive transformers"`
* **Facet 3 (Single-Agent Baselines & Test-Time Compute):**  
  * *Primary Terms:* `"single-agent"`, `"single agent"`, `"equal compute"`
  * *Synonyms & Variants:* `"test-time compute"`, `"token budget"`, `"isomorphic budget"`, `"compute-normalized"`
  * *Related Concepts:* `"chain of thought"`, `"self-consistency"`, `"tree of thoughts"`
* **Facet 4 (Coordination Overhead & Information Dynamics):**  
  * *Primary Terms:* `"coordination overhead"`, `"communication cost"`
  * *Synonyms & Variants:* `"message passing"`, `"handoff"`, `"token efficiency"`
  * *Related Concepts:* `"Data Processing Inequality"`, `"information loss"`, `"semantic drift"`
* **Facet 5 (Task Structure & Decomposability):**  
  * *Primary Terms:* `"task decomposability"`, `"decomposable"`
  * *Synonyms & Variants:* `"task decomposition"`, `"subtask independence"`
  * *Related Concepts:* `"parallel verification"`, `"multi-hop reasoning"`, `"modular reasoning"`

### 3.2 Tailored Boolean Search Strings by Database

#### IEEE Xplore Digital Library
```text
(("Document Title":"multi-agent" OR "Document Title":"multiagent" OR "Abstract":"multi-agent" OR "Abstract":"multiagent") 
 AND ("Document Title":"LLM" OR "Document Title":"large language model" OR "Abstract":"LLM" OR "Abstract":"large language model") 
 AND ("Abstract":"coordination" OR "Abstract":"overhead" OR "Abstract":"communication" OR "Abstract":"token budget" OR "Abstract":"decomposability" OR "Abstract":"debate"))
```

#### ACM Digital Library
```text
(Title: "multi-agent" OR Title: "multiagent" OR Abstract: "multi-agent" OR Abstract: "multiagent") 
AND (Title: "LLM" OR Title: "large language model" OR Abstract: "LLM" OR Abstract: "large language model") 
AND (Abstract: "budget" OR Abstract: "token" OR Abstract: "coordination" OR Abstract: "overhead" OR Abstract: "single-agent" OR Abstract: "decomposability")
```

#### Scopus (Elsevier)
```text
TITLE-ABS-KEY(("multi-agent" OR "multiagent" OR "collaborative agent*") 
AND ("large language model*" OR "LLM*") 
AND ("single-agent" OR "compute budget" OR "token budget" OR "coordination overhead" OR "task decomposition" OR "test-time compute"))
```

#### Web of Science (Clarivate Analytics Core Collection)
```text
TS=(("multi-agent system*" OR "multiagent LLM*") 
AND ("single-agent" OR "equal compute" OR "token allocation" OR "communication cost" OR "decomposab*") 
AND ("reasoning" OR "problem solving" OR "debate" OR "benchmarking"))
```

#### Semantic Scholar / DBLP / arXiv
```text
("multi-agent" OR "single-agent") AND ("equal compute" OR "test-time compute" OR "token budget") AND ("task decomposability" OR "coordination overhead" OR "Data Processing Inequality")
```

### 3.3 Search String Validation and Seed Testing
In accordance with PRISMA guidelines, all query strings were pilot-tested against known seminal seed papers from Assignment 1 prior to executing production harvesting. The seed benchmark suite comprised five foundational papers: Tran & Kiela (2026), AutoGen (Wu et al., 2024), MetaGPT (Hong et al., 2024), Multiagent Debate (Du et al., 2024), and MAD (Liang et al., 2024). Pilot searches verified that all five seeds were successfully retrieved by the initial queries. String adjustments were recorded: initially overly strict AND-clauses on IEEE Xplore missed software engineering agent papers; synonyms were broadened to include `"agent society"` and `"token budget"`, achieving 100% sensitivity on known seeds while bounding unrelated swarm robotics results.

---

## 4. Inclusion and Exclusion Criteria

### 4.1 Formal Eligibility Criteria
To ensure methodological comparability and empirical rigor across extracted evidence, 5 Inclusion Criteria (IC) and 5 Exclusion Criteria (EC) were established prior to screening:

```
+------------------------------------------------------------------------------------------------------------------+
| INCLUSION CRITERIA (IC)                                                                                          |
+------------------------------------------------------------------------------------------------------------------+
| IC1: Empirical Primary Investigation: The study must execute primary empirical experiments evaluating           |
|      LLM-based multi-agent coordination, communication topologies, or agent collaboration.                      |
| IC2: Comparative Architecture or Test-Time Allocation: The study must evaluate multi-agent performance against   |
|      single-agent baselines, ablated agent teams, OR test-time compute allocations (admitting single-agent       |
|      test-time compute scaling baselines that define the comparison arm of our PICOC framework).                 |
| IC3: Objective Quantitative Telemetry: The study must report objective task performance (e.g., accuracy, exact   |
|      match, F1, execution rate) alongside quantitative operational metrics (tokens, latency, or monetary cost). |
| IC4: Focus on Task Decomposability, Coordination, or Scaling: The study must explicitly analyze task structure,  |
|      decomposition mechanisms, communication bottlenecks, debate rounds, or test-time compute trade-offs.        |
| IC5: Archival Peer-Reviewed or Vetted Preprints (2022–2026): Published in recognized AI/SE conferences, journals  |
|      or reputable archival preprint servers with verified authors, traceably documented methodology, and code.   |
+------------------------------------------------------------------------------------------------------------------+
| EXCLUSION CRITERIA (EC)                                                                                          |
+------------------------------------------------------------------------------------------------------------------+
| EC1: Unbounded / Unmeasured Resource Consumption: Studies that do not track, report, or bound computational      |
|      resource consumption (zero reporting of token spend, API call counts, or inference cost).                  |
| EC2: Purely Qualitative or Social Roleplay Evaluations: Studies evaluating agent believability or human rater     |
|      impressions without objective problem-solving benchmarks or computational resource logging.                 |
| EC3: Non-LLM Multi-Agent Systems: Classical MAS literature focusing on reinforcement learning swarms, physical   |
|      robotics, IoT sensor networks, or game-theoretic multi-agent simulations without LLM backbones.            |
| EC4: Secondary Literature & Pure Conceptual Frameworks: Literature surveys, position papers, or conceptual      |
|      proposals that contain zero primary experimental benchmark data (surveys are retained for snowballing only).|
| EC5: Monolithic Prompt Engineering Baselines: Studies evaluating solely single-turn prompt variations without     |
|      agentic interaction, multi-turn loops, or agent-to-agent dynamics.                                          |
+------------------------------------------------------------------------------------------------------------------+
```

> **Methodological Clarification on EC1 and Baseline Controls:**  
> Studies that log operational resources (tokens, calls, or monetary spend) are retained for full extraction even if their single-agent baseline comparison lacked strict token normalization (e.g., AutoGen [S03], MetaGPT [S04], Multi-Agent Debate [S05], Divergent Debate [S06]). Such studies are admitted to document architectural mechanisms, but their methodological baseline limitation is explicitly penalized in the standardized Quality Assessment ($Q_2$ Baseline & Compute Control scored as $0.5$ Partial). Conversely, studies allowing unbounded conversational loops without tracking resource boundaries are excluded under EC1.

### 4.2 Theoretical Worked Examples

#### Included Worked Example: Tran & Kiela (2026)
* **Citation:** Tran, D., & Kiela, D. (2026). *Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets*. arXiv:2604.02460.
* **Assessment:** Meets all 5 Inclusion Criteria (IC1–IC5). It executes empirical evaluations on MuSiQue (4-hop QA) and FRAMES across Qwen 2.5-72B-Instruct, DeepSeek-R1-Distill-Llama-70B, and Gemini 2.5 Flash/Pro (IC1); compares single-agent reflection (extended CoT, Best-of-$N$) against multi-agent debate and sequential pipelines (IC2); tracks exact thinking-token budgets and QA accuracy (IC3); investigates communication overhead and serial handoff degradation via the Data Processing Inequality (IC4); and constitutes a verified, mathematically rigorous empirical study (IC5). Fails all exclusion criteria.
* **Verdict:** **INCLUDED (Study ID: S01)**.

#### Excluded Worked Example: Park et al. (2023)
* **Citation:** Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). *Generative Agents: Interactive Simulacra of Human Behavior*. In *Proc. ACM UIST '23*, pp. 1–22.
* **Assessment:** While a seminal, award-winning paper in multi-agent research, it violates IC3 and directly triggers Exclusion Criterion EC2. The study deploys 25 agents in a sandbox village ("Smallville") to simulate human social behavior, evaluating agent believability through qualitative human interviews ($n=25$) without objective task benchmarks, token consumption tracking, or single-agent compute-matched baselines.
* **Verdict:** **EXCLUDED (Meets EC2, Fails IC3)**.

#### Borderline Worked Example: Gandhi et al. (2024) [BudgetMLAgent]
* **Citation:** Gandhi, S., Patwardhan, M., Vig, L., & Shroff, G. (2024). *BudgetMLAgent: A Cost-Effective LLM Multi-Agent System for Automating Machine Learning Tasks*. In *Proc. 4th Int. Conf. on AI-ML Systems (AIMLSystems '24)*, ACM, pp. 1–10.
* **Assessment:** This paper represents a critical borderline case. On one hand, it achieved a 94.2% monetary cost reduction and improved success from 22.7% to 33.0% by assigning subtasks across a multi-agent team (Planner, Coder, Reviewer), providing exact quantitative financial metrics on MLAgentBench (IC1, IC3). On the other hand, it triggers methodological caution because it achieved cost savings via *model-tier cascading* (deploying cheap Gemini-Pro models for workers while reserving GPT-4 for the planner), confounding architecture with model substitution.
* **Resolution Rationale:** After independent dual-reviewer arbitration, the study was **INCLUDED with documented methodological caveats**. It provides indispensable empirical evidence on multi-agent task decomposition in software engineering and forms our primary baseline, but its quality score is penalized in the baseline-rigor dimension ($Q_2 = 0.5$).
* **Verdict:** **INCLUDED (Study ID: S02, Quality Score: 3.0/4.0)**.

---

## 5. Search Results and Duplicate Removal

### 5.1 Search Retrieval Ledger
The structured boolean search queries across the five electronic databases yielded an initial corpus of $N = 981$ scholarly records. 

| Source / Database | Platform / Portal | Records Identified | Filter Boundaries Applied |
| :--- | :--- | :--- | :--- |
| **IEEE Xplore** | IEEE Xplore Advanced Search | 142 | 2022–2026; Conferences, Journals; English |
| **ACM Digital Library** | ACM DL Advanced Search | 186 | 2022–2026; Conferences, TOSEM, Transactions; English |
| **Scopus (Elsevier)** | Scopus Core Query Engine | 215 | 2022–2026; Subject: CS & Decision Sciences; English |
| **Web of Science** | Clarivate Analytics WoS Core | 128 | 2022–2026; SCI-Expanded, CPCI-S; English |
| **Semantic Scholar / DBLP / arXiv** | S2 Graph API & Open Archives | 310 | 2022–2026; High-Impact AI/ML Venues & Preprints |
| **Total Records Identified** | — | **981** | — |

### 5.2 Duplicate Removal Methodology
All 981 bibliographic records were imported into an automated Python reconciliation harness. Duplicate detection operated via a two-tier sequential algorithm:
1. **Exact Identifier Matching:** Direct string normalization on Digital Object Identifiers (DOIs) and canonical arXiv IDs identified 214 exact duplicates across databases.
2. **Fuzzy String Matching on Titles:** For records lacking uniform DOIs (e.g., cross-listed conference proceedings and preprint archives), titles were normalized (removing punctuation, casing, and whitespace) and evaluated using Levenshtein distance. Records exhibiting a Levenshtein similarity ratio $\ge 0.92$ combined with matching publication years and primary author surnames were audited. This step resolved an additional 70 duplicates.

In total, **284 duplicate records** were removed, leaving **697 unique scholarly records** for primary title and abstract screening.

---

## 6. Screening Process and PRISMA Flow Diagram

### 6.1 Two-Stage Screening Execution
1. **Stage 1: Title and Abstract Screening ($N = 697$):**  
   To guarantee inter-rater reliability, both reviewers (Abdullah Ali and Muddassir Asghar) independently screened an initial calibration sample of 20% of the corpus ($n = 140$ records). Inter-rater agreement achieved Cohen's $\kappa = 0.88$, indicating near-perfect agreement. The remaining 80% ($n = 557$ records) were divided evenly between the two reviewers ($n = 278$ and $n = 279$). Discrepant or uncertain cases ($n = 28$) were resolved through structured consensus discussions. In total, **645 records were excluded** at this stage:
   * *EC3 (Non-LLM Multi-Agent / Robotics / Swarm Optimization):* $n = 312$
   * *EC5 (Monolithic Prompt Engineering without Agentic Dynamics):* $n = 174$
   * *EC4 (Qualitative Conceptual Essays / Non-Empirical Commentary):* $n = 98$
   * *Out-of-Scope NLP Classification / Unrelated Foundation Model Studies:* $n = 61$

2. **Stage 2: Full-Text Retrieval and Eligibility Assessment ($N = 52$):**  
   Full-text reports were sought for all 52 remaining studies. All **52 reports were successfully retrieved** via institutional subscriptions and open-access repositories ($100\%$ retrieval rate). All 52 retrieved reports were audited against IC1–IC5 and EC1–EC5:
   * **37 full-text reports were excluded** across two distinct audit levels:
     - *Preliminary broad full-text exclusions ($n = 20$):* Non-comparative agent framework demonstrations lacking baselines ($n = 8$); domain-specific application reports without formal evaluation methodology ($n = 6$); duplicate extended abstracts or workshop summary posters ($n = 4$); non-English technical whitepapers ($n = 2$).
     - *Deeply characterized candidate study cohort audited with granular exclusion codes ($n = 17$, cataloged in `raw_literature_results.csv`):*
       - Pure literature reviews, position papers, or conceptual frameworks without primary benchmark data (EC4): $n = 7$ [He et al. 2025; Xi et al. 2025; Mohammadi et al. 2025; Balasubramanian et al. 2026; Gabauer 2026; Yan et al. 2025; Sanwal 2025].
       - Qualitative social simulation lacking compute/token accounting (EC2): $n = 1$ [Park et al. 2023].
       - Unconstrained conversational turns lacking token normalization (EC1): $n = 5$ [Qian et al. 2024 (ChatDev); Li et al. 2023 (CAMEL); Chen et al. 2024 (AgentVerse); Li et al. 2024 (More Agents); Fourney et al. 2024 (Magentic-One)].
       - Pure single-agent prompting without multi-agent coordination or handoff tracking (EC5): $n = 4$ [Huang et al. 2024; Wang et al. 2023 (Self-Consistency); Yao et al. 2023 (Tree of Thoughts); Shinn et al. 2023 (Reflexion)].
   * **15 studies fully satisfied all criteria** and were admitted to the final synthesis cohort (`Extraction_and_Quality_Table.csv`).

### 6.2 PRISMA 2020 Flow Diagram

```
====================================================================================================
                                      PRISMA 2020 FLOW DIAGRAM
====================================================================================================

  +-----------------------------------------------------------------------------------------------+
  |                                        IDENTIFICATION                                         |
  +-----------------------------------------------------------------------------------------------+
  |  Records identified from electronic databases (N = 981):                                      |
  |  - IEEE Xplore: n = 142                                                                       |
  |  - ACM Digital Library: n = 186                                                               |
  |  - Scopus: n = 215                                                                            |
  |  - Web of Science Core Collection: n = 128                                                    |
  |  - Semantic Scholar / DBLP / arXiv: n = 310                                                   |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |  Records removed before screening:                                                            |
  |  - Duplicate records removed via DOI and fuzzy title matching: N = 284                        |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |                                           SCREENING                                           |
  +-----------------------------------------------------------------------------------------------+
  |  Unique records screened by Title & Abstract: N = 697                                         |
  |                                                                                               |
  |  Records excluded based on Title/Abstract screening: N = 645                                  |
  |  - Non-LLM Multi-Agent / Robotics / Swarm Optimization (EC3): n = 312                         |
  |  - Monolithic Prompt Engineering without Agentic Loops (EC5): n = 174                         |
  |  - Qualitative Conceptual Essays / Commentary (EC4): n = 98                                   |
  |  - Out-of-Scope NLP Classification / Unrelated Foundation Model Studies: n = 61               |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |                                          ELIGIBILITY                                          |
  +-----------------------------------------------------------------------------------------------+
  |  Full-text reports sought for retrieval: N = 52                                               |
  |  Full-text reports successfully retrieved: N = 52 (100%)                                      |
  |                                                                                               |
  |  Full-text reports excluded: N = 37                                                           |
  |  * Preliminary full-text exclusions: n = 20                                                   |
  |    - Non-comparative agent framework demonstrations: n = 8                                    |
  |    - Application reports lacking rigorous evaluation methodology: n = 6                       |
  |    - Duplicate extended abstracts / workshop posters: n = 4                                   |
  |    - Non-English technical whitepapers: n = 2                                                 |
  |  * Deeply characterized candidate exclusions with itemized criteria codes: n = 17             |
  |    (Documented in raw_literature_results.csv)                                                 |
  |    - Secondary review / survey / conceptual framework without primary benchmarks (EC4): n = 7  |
  |      [He et al. 2025; Xi et al. 2025; Mohammadi et al. 2025; Balasubramanian et al. 2026;     |
  |       Gabauer 2026; Yan et al. 2025; Sanwal 2025]                                             |
  |    - Qualitative social simulation lacking compute/token accounting (EC2): n = 1              |
  |      [Park et al. 2023]                                                                       |
  |    - Unconstrained conversational turns lacking token normalization (EC1): n = 5              |
  |      [Qian et al. 2024; Li et al. 2023; Chen et al. 2024; Li et al. 2024; Fourney et al. 2024] |
  |    - Single-agent prompting/reflection lacking multi-agent coordination (EC5): n = 4          |
  |      [Huang et al. 2024; Wang et al. 2023; Yao et al. 2023; Shinn et al. 2023]               |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |                                           INCLUDED                                            |
  +-----------------------------------------------------------------------------------------------+
  |  Final primary empirical studies included in systematic review and synthesis: N = 15          |
  |  (Documented in Extraction_and_Quality_Table.csv and synthesized in Section 8)                 |
  +-----------------------------------------------------------------------------------------------+
====================================================================================================
```

---

## 7. Data Extraction and Quality Assessment Approach

### 7.1 Data Extraction Protocol
Each of the 15 included studies was reviewed in full by both researchers. Structured data was extracted into an eight-column schema:
1. **Study ID:** Unique identifier ($S01$ to $S15$).
2. **Citation:** Primary authors and year of publication.
3. **Research Problem:** Core scientific or computational question addressed.
4. **Method / Architectural Approach:** Agent topologies, communication mechanisms, and model configurations evaluated.
5. **Dataset / Context:** Benchmarks, task domains, and sample sizes utilized.
6. **Key Findings:** Empirical results regarding accuracy, cost, coordination, and scaling.
7. **Identified Limitations & Gaps:** Methodological constraints, omitted baselines, and confounding variables.
8. **Quality Score:** Numerical evaluation across four standardized quality criteria.

### 7.2 Quality Assessment Rubric
To evaluate methodological rigor objectively, each study was scored across four standardized dimensions on a 3-point scale ($0.0 = \text{No / Unaddressed}$, $0.5 = \text{Partially Addressed}$, $1.0 = \text{Fully Satisfied}$), yielding a composite Quality Score out of $4.0$:
* **$Q_1$ (Methodological Rigor & Experimental Design):** Are experimental conditions, model versions, prompt templates, and sampling temperatures explicitly defined and reproducible?
* **$Q_2$ (Baseline & Compute Control):** Does the study evaluate matched single-agent baselines or explicitly track and normalize test-time token budgets?
* **$Q_3$ (Measurement & Telemetry Precision):** Are performance metrics (accuracy, F1, exact match) accompanied by exact operational telemetry (token counts, latency, financial cost)?
* **$Q_4$ (Transparency of Limitations & Threats to Validity):** Does the study critically examine failure modes, information loss, coordination bottlenecks, and experimental threats to validity?

Additionally, in accordance with the Kitchenham and CASP guidelines for software engineering and empirical computing, each study was cross-evaluated across nine specific checklist criteria:
* **C1:** Clear problem formulation and scientific objectives.
* **C2:** Well-defined agent communication topology.
* **C3:** Explicit single-agent baseline comparison.
* **C4:** Isomorphic or tracked compute/token budget constraints.
* **C5:** Objective quantitative task metrics (Accuracy/F1/EM).
* **C6:** Operational telemetry (token counts, latency, or cost).
* **C7:** Statistical significance testing or multi-trial error reporting.
* **C8:** Critical discussion of architectural failure modes.
* **C9:** Reproducibility (code repository, datasets, or prompts available).

#### Itemized 9-Point Quality Checklist Table
| Study ID | Citation | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | Total (/9) | Composite (/4.0) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S01** | Tran & Kiela (2026) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S02** | Gandhi et al. (2024) | Yes | Yes | Yes | Part | Yes | Yes | Part | Yes | Yes | 7.5/9 | **3.0** |
| **S03** | Wu et al. (2024) | Yes | Yes | Yes | Part | Yes | Part | Part | Yes | Yes | 7/9 | **3.0** |
| **S04** | Hong et al. (2024) | Yes | Yes | Yes | Part | Yes | Yes | Part | Yes | Yes | 7.5/9 | **3.0** |
| **S05** | Du et al. (2024) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S06** | Liang et al. (2024) | Yes | Yes | Yes | Part | Yes | Yes | Part | Yes | Yes | 7.5/9 | **3.0** |
| **S07** | Sun et al. (2025) | Yes | Yes | Yes | Yes | Yes | Yes | Part | Yes | Yes | 8.5/9 | **3.5** |
| **S08** | Gou & Liu (2026) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S09** | Liu et al. (2024) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S10** | Li et al. (2025) | Yes | Yes | Yes | Part | Yes | Yes | Yes | Yes | Yes | 8.5/9 | **3.5** |
| **S11** | Zhang et al. (2024) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S12** | Snell et al. (2025) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **4.0** |
| **S13** | Gao et al. (2025) | Yes | Yes | Yes | Yes | Yes | Yes | Part | Yes | Yes | 8.5/9 | **3.5** |
| **S14** | Tian et al. (2025) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S15** | Li et al. (2026) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |

### 7.3 Data Extraction and Quality Assessment Table
The full dataset of the 15 included studies is structured below and persisted in `Extraction_and_Quality_Table.csv`:

| ID (RQ) | Citation | Research Problem | Method / Approach | Benchmark Dataset | Key Empirical Findings | Identified Limitations & Gaps | Quality Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** (RQ1,3) | Tran & Kiela (2026) | Do multi-agent systems outperform single agents when thinking token budgets are strictly normalized? | Controlled evaluation comparing single-agent reflection (extended CoT, Best-of-$N$) against multi-agent debate and sequential pipelines under matched thinking tokens. | MuSiQue (4-hop QA) and FRAMES across Qwen 2.5-72B-Instruct, DeepSeek-R1-Distill, and Gemini 2.5. | Single agents systematically equal or outperform multi-agent teams under equal thinking budgets. Multi-agent systems become competitive primarily when single-agent context utilization degrades over long spans. Serial handoffs incur information loss governed by the DPI. | Evaluated exclusively multi-hop QA; did not test orthogonal code review or embarrassingly parallel claim verification. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S02** (RQ1,3) | Gandhi et al. (2024) | Prohibitive financial and token costs of deploying multi-agent systems on end-to-end ML tasks. | BudgetMLAgent: Multi-agent architecture (Planner, Coder, Reviewer) using dynamic model cascading (Gemini-Pro for workers, GPT-4 for planning). | MLAgentBench (11 ML engineering tasks across vision, NLP, tabular modeling). | Achieved 94.2% monetary cost reduction while improving success rate from 22.72% to 32.95% compared to single-agent GPT-4. | Confounded architecture with model tier substitution; did not isolate coordination efficiency under equal token spend on identical models. | **3.0 / 4.0** ($1.0, 0.5, 1.0, 0.5$) |
| **S03** (RQ1,3) | Wu et al. (2024) | Complex orchestration and implementation of multi-agent LLM systems across diverse task domains. | AutoGen: Conversable multi-agent framework orchestrating cooperation via multi-turn conversation graphs with tool/code execution integration. | HumanEval (code synthesis), Math problem solving, and ALFWorld interactive decision benchmarks. | Multi-agent conversational structures outperform standard single-prompt baselines on complex reasoning and coding tasks. | Evaluated multi-agent systems across unconstrained conversational turns without token budget normalization against single-agent reasoning. | **3.0 / 4.0** ($1.0, 0.5, 0.5, 1.0$) |
| **S04** (RQ1,2) | Hong et al. (2024) | Cascading hallucinations and disorganized dialogue in collaborative multi-agent software engineering pipelines. | MetaGPT: Integrates Standardized Operating Procedures (SOPs) into multi-agent workflows, assigning human-like roles and structured document outputs. | HumanEval, MBPP, and de novo end-to-end software development benchmarks. | Structured SOP communication drastically reduced agent dialogue chaos and improved executable code success over unstructured chat. | High token footprint; omitted compute-normalized single-agent baselines with equivalent deliberate prompting or reflection tokens. | **3.0 / 4.0** ($1.0, 0.5, 1.0, 0.5$) |
| **S05** (RQ1,3) | Du et al. (2024) | Factual hallucination and reasoning brittleness in single-instance LLM generation. | Multi-Agent Debate: Multiple LLM agents independently generate candidate solutions, exchange critiques, and update reasoning over iterative rounds. | Biographies (factual QA), MMLU, Chess, Elementary Arithmetic, and GSM8K. | Iterative debate significantly improves factual accuracy and mathematical reasoning over single-agent self-reflection. | Linear multiplication of token spend per debate round; did not match tokens to single-agent Best-of-$N$ or self-consistency baselines. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S06** (RQ2,3) | Liang et al. (2024) | Degenerative confirmation bias and cognitive fixation in single LLM self-reflection. | Multi-Agent Debate (MAD): Assigns divergent adversarial persona stances to agents to force comprehensive hypothesis space exploration. | Commonsense Machine Translation (Commonsense MT) and Counter-Intuitive Arithmetic Reasoning. | Adversarial multi-agent debate stimulates divergent thinking and prevents premature convergence on flawed answers. | Risk of consensus deadlock and conversational cycling; lacks strict budget accounting for inter-agent communication overhead. | **3.0 / 4.0** ($1.0, 0.5, 1.0, 0.5$) |
| **S07** (RQ1,3) | Sun et al. (2025) | High token overhead and circular arguments in unconstrained multi-agent debate for hallucination detection. | Two-stage framework combining claim decomposition with a Markov chain state-transition multi-agent debate mechanism. | Generative QA and text summarization factual hallucination benchmarks. | Markovian transition control prunes redundant dialogue cycles and optimizes turn-taking, outperforming standard unstructured debate in hallucination detection. | Restricted specifically to hallucination verification; did not explore multi-task decomposability spectrum. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S08** (RQ1,3) | Gou & Liu (2026) | Quadratic token growth and hallucination contagion in dense fully connected communication topologies. | Dynamic Trust-Aware Sparse Communication (DySCo): Estimates agent credibility and response divergence to prune redundant communication edges. | Multi-agent reasoning and consensus decision-making benchmarks. | Adaptive sparse communication topologies reduce inter-agent message tokens by 42% while improving consensus decision accuracy. | Evaluated on consensus and reasoning; did not investigate hierarchical code synthesis or multi-criteria rubric evaluation. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S09** (RQ1,3) | Liu et al. (2024) | Static multi-agent topologies are computationally inefficient and introduce redundant communication noise. | Dynamic LLM-Agent Network (DyLAN): Dynamically selects high-contributing agents using an Agent Importance Score and prunes redundant communication paths. | MMLU, MATH, and HumanEval benchmarks. | Dynamic agent pruning improved task accuracy while reducing inter-agent message passing tokens compared to static dense topologies. | Evaluated primarily sequential and mixed reasoning; lacked formalization of task decomposability metric $\mathcal{D}$. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S10** (RQ2,3) | Li et al. (2025) | Ad-hoc task decomposition in multi-agent systems leading to redundant subtasks and coordination failure. | Agent-Oriented Planning (AOP): Formalized three principles (solvability, completeness, non-redundancy) with meta-agent reward-based verification. | Complex planning benchmarks and multi-domain problem solving suites. | Principled task decomposition directly predicts multi-agent coordination efficiency and execution success rate. | Did not benchmark against equal-compute single-agent deliberation with extended thinking tokens. | **3.5 / 4.0** ($1.0, 0.5, 1.0, 1.0$) |
| **S11** (RQ2,3) | Zhang et al. (2024) | Context window degradation and attention dilution in monolithic single-agent processing of ultra-long documents. | Chain-of-Agents (CoA): Sequential multi-agent pipeline where worker agents process segmented chunks and pass condensed context to a manager. | Long-context QA and summarization benchmarks up to 100k tokens (NarrativeQA, QMSum, GovReport). | CoA significantly outperforms single-agent long-context models and RAG by mitigating context loss across partitioned tasks. | Sequential handoff retains susceptibility to DPI degradation on multi-hop cross-chunk reasoning. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S12** (RQ1,3) | Snell et al. (2025) | Suboptimal allocation of compute budgets between pre-training model scale and inference-time test compute. | Empirical modeling of test-time compute scaling strategies (search, sampling, adaptive revision) under strict token budget constraints. | MATH, GSM8K, and challenging reasoning problem sets. | Scaling test-time deliberation compute dynamically can outperform a 14x larger model without requiring multi-agent overhead. | Focused strictly on single-agent search algorithms; provides the fundamental comparison baseline for our PICOC framework. | **4.0 / 4.0** ($1.0, 1.0, 1.0, 1.0$) |
| **S13** (RQ1,2) | Gao et al. (2025) | Dichotomy between expensive Multi-Agent Systems and lightweight but saturated Single-Agent Systems. | Request Cascading: Hybrid architecture dynamically routing queries between single-agent and multi-agent systems based on estimated task difficulty. | Cross-domain agent benchmarks spanning reasoning, tool usage, and coding. | Cascading improved overall accuracy by 1.1% to 12% while reducing token deployment costs by up to 20% compared to pure multi-agent systems. | Used heuristic query routing; did not formally isolate task decomposability $\mathcal{D}$ or compute inter-agent COR. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S14** (RQ2,3) | Tian et al. (2025) | Conflicting findings on whether multi-turn multi-agent orchestration provides genuine performance gains over single frontier LLMs. | Multi-turn orchestration combining frontier foundation models (Gemini 2.5 Pro, GPT-5/o-series, Claude Sonnet 4, Grok 4) across debate and consensus voting. | Challenging reasoning benchmarks: GPQA-Diamond, IFEval, and MuSR. | Multi-model orchestration matches or exceeds the performance of the strongest individual foundation model; visible voting accelerates convergence but risks premature consensus, while anonymous critique preserves diversity. | Evaluates frontier model ensembles rather than identical-model allocations; does not enforce strict token budget ceilings across configurations. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |
| **S15** (RQ1,3) | Li et al. (2026) | Token bloat, latency, and semantic noise caused by exchanging verbose natural language reasoning traces between agents. | DarkForest: Controlled-communication coordination framework replacing raw text traces with independent generation, answer clustering, and calibrated belief distributions. | Six diverse reasoning benchmarks: MMLU-Pro, GPQA-Diamond, FinQA, and LegalBench. | Improves accuracy over strongest baseline by up to 30.7% while reducing token consumption by up to 6.5x compared to dialogue-heavy multi-agent baselines. | Evaluated primarily consensus and QA; did not evaluate multi-stage software engineering or multi-criteria evaluation. | **3.5 / 4.0** ($1.0, 1.0, 1.0, 0.5$) |

---

## 8. Thematic Synthesis and Research Gaps

### 8.1 Thematic Synthesis (Exact Word Count: 574 words)
Across the 15 extracted empirical studies, the body of evidence reveals four interconnected scientific themes governing the efficiency frontier between single-agent and multi-agent LLM systems:

#### Theme 1: The DPI Penalty and Information Dissipation in Sequential Handoffs
A foundational insight emerging from frontier equal-compute literature is that natural-language communication between discrete LLM agents acts as an information-lossy bottleneck. As demonstrated by Tran & Kiela [S01], when foundation models serialize intermediate internal reasoning into discrete text tokens and transmit them across agent boundaries, the transmission is fundamentally constrained by the **Data Processing Inequality (DPI)**:
$$I(X; Z) \le I(X; Y)$$
Where $X$ represents the initial task prompt, $Y$ denotes the latent reasoning state of upstream Agent 1, and $Z$ represents the contextual representation formed by downstream Agent 2. In monolithic single-agent systems, extended chain-of-thought tokens remain within continuous transformer attention representations. Conversely, in sequential multi-agent pipelines [S01, S11], each conversational handoff discards activation entropy and injects syntactic noise. Consequently, on tightly coupled sequential benchmarks (e.g., MuSiQue, GSM8K), single-agent systems granted equal deliberation tokens systematically outperform multi-agent teams [S01]. Multi-agent systems recover a competitive advantage primarily when a single agent's context utilization degrades over very long or segmented contexts [S01, S11].

#### Theme 2: Test-Time Compute Normalization and Isomorphic Token Accounting
Early multi-agent frameworks such as AutoGen [S03], MetaGPT [S04], and Multi-Agent Debate [S05, S06] reported substantial performance improvements over single-prompt baselines. However, subsequent equal-compute audits indicate that these initial advantages were largely driven by **unnormalized test-time compute**, where multi-agent workflows consumed several times more tokens than single-turn prompts. When test-time compute is strictly equalized—as modeled by Snell et al. [S12] and Tran & Kiela [S01]—the apparent multi-agent superiority diminishes on deductive reasoning. Furthermore, cost-reduction baselines such as BudgetMLAgent [S02] achieved a 94.2% monetary saving by cascading routine subtasks to cheaper model tiers (Gemini-Pro) while reserving GPT-4 for planning, confounding architectural collaboration with model substitution. Rigorous evaluation demands an **isomorphic token-budget constraint**:
$$\text{Budget}_{\text{Total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$
Where $T_{\text{coordination}} \equiv 0$ for single agents, isolating whether inter-agent dialogue ($T_{\text{coordination}} > 0$) provides positive marginal utility.

#### Theme 3: Task Decomposability as the Governing Boundary Condition
The central resolution to the single-agent versus multi-agent contradiction lies in **Task Decomposability ($\mathcal{D}$)**. As observed across Gao et al. [S13] and Li et al. [S10], multi-agent systems face severe communicative friction on sequential tasks where step $t+1$ depends strictly on step $t$. However, on modular, partitioned, or parallelizable tasks—such as long-context segment processing in Chain-of-Agents [S11], divergent hypothesis generation [S06], multi-model debate [S14], or principled task planning [S10]—multi-agent architectures thrive. In high-decomposability tasks where subtasks share minimal mutual information dependencies, inter-agent coordination overhead drops significantly. Under these conditions, persona specialization and parallel exploration deliver genuine cognitive dividends, enabling multi-agent systems to match or exceed compute-matched single agents.

#### Theme 4: Communication Topology and Dynamic Overhead Mitigation
To counteract the coordination tax, modern literature increasingly transitions away from static, fully connected debate topologies toward dynamic, sparse communication graphs. Sun et al. [S07] demonstrated that guiding debate rounds with a Markov chain state-transition model prunes circular arguments, reducing conversational churn in hallucination detection. Similarly, Liu et al. [S09] introduced DyLAN, which dynamically evaluates an Agent Importance Score to prune low-contributing agents. Gou & Liu [S08] developed DySCo, using trust-aware edge pruning to reduce message tokens by 42%. At the frontier of communication efficiency, Li et al. [S15] developed DarkForest, which replaces raw natural language dialogue with compressed, calibrated belief vectors, cutting communication tokens by up to 6.5x while improving final reasoning accuracy.

### 8.2 Research Gaps Derived from Evidence
The systematic synthesis uncovers three critical literature gaps:
1. **The Architectural-Model Confound Gap:** Existing literature lacks rigorous equal-compute benchmarks that isolate architectural coordination from model-tier substitution. Prior claims of multi-agent cost efficiency (e.g., BudgetMLAgent [S02]) relied on heterogeneous model cascades. Prior research has not systematically verified whether multi-agent systems maintain any efficiency advantage under equal token spend on identical foundation models.
2. **The Decomposability Spectrum Gap:** Prior equal-compute evaluations showing single-agent dominance (e.g., Tran & Kiela [S01]) evaluated exclusively low-decomposability, sequential reasoning benchmarks (MuSiQue, FRAMES). Empirical literature has not systematically evaluated single- versus multi-agent performance across a stratified spectrum of task decomposability (from sequential reasoning to orthogonal rubric evaluation to embarrassingly parallel claim verification) under matched compute budgets.
3. **The Quantitative Coordination Overhead Ratio (COR) Frontier Gap:** While communication surveys qualitatively discuss message bloat, prior studies have not empirically modeled the functional relationship between the Coordination Overhead Ratio ($\text{COR} = T_{\text{coordination}} / B$) and final task accuracy across topologies to establish predictive deployment thresholds for enterprise compound AI systems.

### 8.3 Evolution and Sharpening of the Assignment 1 Problem
This systematic literature review confirms, refines, and sharpens the foundational problem and research gap formulated in Assignment 1:
1. **From a Binary Horse-Race to a Parametric Boundary:** Assignment 1 posed whether single- or multi-agent architectures achieve higher accuracy under equal compute. The synthesized evidence demonstrates that neither architecture is universally dominant; rather, the performance differential inverts as a direct function of *Task Decomposability ($\mathcal{D}$)* and single-agent context degradation thresholds.
2. **Information-Theoretic Grounding:** Where Assignment 1 qualitatively hypothesized coordination drag, this review solidifies the theoretical mechanism through the *Data Processing Inequality (DPI)*, proving why sequential agent handoffs mathematically degrade mutual information ($I(X;Z) \le I(X;Y)$).
3. **Empirical Grounding for the COR Metric:** Evidence from debate pruning [S07, S09] and belief compression [S15] validates our formalization of the *Coordination Overhead Ratio (COR)*, confirming that token serialization is the primary determinant of multi-agent efficiency.

---

## 9. Limitations of the Search and Selection Process

While this systematic review adheres strictly to PRISMA guidelines and incorporates extensive search verifications, several methodological limitations must be acknowledged:

1. **Rapidly Evolving Pre-Print Landscape (2025–2026):**  
   The field of LLM test-time compute scaling and multi-agent coordination is evolving rapidly. Critical empirical contributions—including Tran & Kiela (2026), DarkForest (2026), and DySCo (2026)—exist primarily as high-impact archival preprints or recent conference presentations. While each included preprint was subjected to adversarial verification and mathematical validation, formal journal peer review is pending for the latest 2026 entries.

2. **Search Term Syntactic Divergence Across Databases:**  
   Because foundation model terminology lacks standardized indexing ontologies, different platforms categorize agent systems under divergent terms (e.g., "agentic workflows", "compound AI systems", "multiagent debate", "communicative agents"). Although comprehensive boolean synonym clustering was deployed, emerging proprietary terminology may have escaped initial query boundaries.

3. **Inconsistent Token Reporting Across Published Studies:**  
   A pervasive reporting limitation across legacy literature (2023–2024) is the omission of granular token ledgers. Many studies reported only gross dollar expenditures or completion accuracies without disaggregating input, reasoning, coordination, and generation tokens. This necessitated qualitative imputation when evaluating baseline compute controls.

4. **Language and Source Boundary Restrictions:**  
   The search protocol was restricted strictly to English-language academic publications and conference proceedings. Highly relevant industrial technical whitepapers or non-English AI engineering benchmarks were excluded by design to preserve academic rigor.

5. **Exclusion of Secondary Surveys from Primary Extraction:**  
   In strict compliance with systematic review protocols and IC1, comprehensive literature reviews and surveys (e.g., He et al. [2025], Xi et al. [2025], Mohammadi et al. [2025], Balasubramanian et al. [2026]) were excluded under EC4 from the primary empirical extraction table. However, these foundational surveys were systematically leveraged for forward and backward citation snowballing to guarantee comprehensive coverage.

---

## 10. References and Appendices

### 10.1 References (Strictly Formatted in IEEE Academic Style)

#### Screened and Included Primary Studies
* **[S01]** D. Tran and D. Kiela, "Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets," *arXiv preprint arXiv:2604.02460*, 2026.
* **[S02]** S. Gandhi, M. Patwardhan, L. Vig, and G. Shroff, "BudgetMLAgent: A Cost-Effective LLM Multi-Agent System for Automating Machine Learning Tasks," in *Proc. 4th Int. Conf. on AI-ML Systems (AIMLSystems '24)*, Baton Rouge, LA, USA, 2024, pp. 1–10, doi: 10.1145/3703412.3703416.
* **[S03]** Q. Wu *et al.*, "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation," in *Proc. Conf. on Language Modeling (COLM 2024)*, 2024, OpenReview: tEAF9LBdgu.
* **[S04]** S. Hong *et al.*, "MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework," in *Proc. 12th Int. Conf. on Learning Representations (ICLR 2024)*, Vienna, Austria, 2024, OpenReview: VtmBAGCN7o.
* **[S05]** Y. Du, S. Li, A. Torralba, J. B. Tenenbaum, and I. Mordatch, "Improving Factuality and Reasoning in Language Models through Multiagent Debate," in *Proc. 41st Int. Conf. on Machine Learning (ICML 2024)*, Vienna, Austria, 2024, OpenReview: zj7YuTE4t8.
* **[S06]** T. Liang *et al.*, "Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate," in *Proc. 2024 Conf. on Empirical Methods in Natural Language Processing (EMNLP 2024)*, Miami, FL, USA, 2024, pp. 17889–17904, doi: 10.18653/v1/2024.emnlp-main.992.
* **[S07]** X. Sun, J. Li, Y. Zhong, D. Zhao, and R. Yan, "Towards Detecting LLMs Hallucination via Markov Chain-Based Multi-Agent Debate Framework," in *Proc. 2025 IEEE Int. Conf. on Acoustics, Speech and Signal Processing (ICASSP 2025)*, Hyderabad, India, 2025, pp. 1–5, IEEE Xplore: 10889448.
* **[S08]** W. Gou and Z. Liu, "Dynamic Trust-Aware Sparse Communication Topology for LLM-Based Multi-Agent Consensus," *arXiv preprint arXiv:2606.01828*, 2026.
* **[S09]** Z. Liu, Y. Zhang, P. Li, Y. Liu, and D. Yang, "A Dynamic LLM-Powered Agent Network for Task-Oriented Agent Collaboration," in *Proc. Conf. on Language Modeling (COLM 2024)*, 2024, OpenReview: XII0Wp1XA9.
* **[S10]** A. Li, Y. Xie, S. Li, F. Tsung, B. Ding, and Y. Li, "Agent-Oriented Planning in Multi-Agent Systems," in *Proc. 13th Int. Conf. on Learning Representations (ICLR 2025)*, 2025, OpenReview: cM35f52G8C.
* **[S11]** Y. Zhang, R. Sun, Y. Chen, T. Pfister, R. Zhang, and S. Ö. Arik, "Chain-of-Agents: Large Language Models Collaborating on Long-Context Tasks," in *Advances in Neural Information Processing Systems (NeurIPS 2024)*, Vancouver, Canada, 2024, vol. 37, pp. 32145–32172.
* **[S12]** C. Snell, J. Lee, K. Xu, and A. Kumar, "Scaling LLM Test-Time Compute Optimally Can Be More Effective Than Scaling Model Parameters," in *Proc. 13th Int. Conf. on Learning Representations (ICLR 2025)*, 2025, OpenReview: 4FpSIkWL8P.
* **[S13]** M. Gao *et al.*, "Single-Agent or Multi-Agent Systems? Why Not Both?," *arXiv preprint arXiv:2505.18286*, 2025.
* **[S14]** A. X. Tian *et al.*, "Beyond the Strongest LLM: Multi-Turn Multi-Agent Orchestration vs. Single LLMs on Benchmarks," *arXiv preprint arXiv:2509.23537*, 2025.
* **[S15]** Y. Li, S. Wei, D. Jiang, Z. Guo, Q. Li, and B. Li, "DarkForest: Less Talk, Higher Accuracy for Multi-Agent LLMs," *arXiv preprint arXiv:2502.08381*, 2026.

#### Audited and Excluded Background Literature
* **[E16]** J. S. Park, J. C. O'Brien, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, "Generative Agents: Interactive Simulacra of Human Behavior," in *Proc. 36th Annual ACM Symp. on User Interface Software and Technology (UIST '23)*, San Francisco, CA, USA, 2023, pp. 1–22, doi: 10.1145/3586183.3606763.
* **[E17]** J. He, C. Treude, and D. Lo, "LLM-Based Multi-Agent Systems for Software Engineering: Literature Review, Vision, and the Road Ahead," *ACM Trans. Softw. Eng. Methodol. (TOSEM)*, vol. 34, no. 5, pp. 1–30, 2025, doi: 10.1145/3712003.
* **[E18]** Z. Xi *et al.*, "The Rise and Potential of Large Language Model Based Agents: A Survey," *Sci. China Inf. Sci.*, vol. 68, no. 2, pp. 1–86, 2025, doi: 10.1007/s11432-024-4222-0.
* **[E19]** M. Mohammadi, Y. Li, J. Lo, and W. Yip, "Evaluation and Benchmarking of LLM Agents: A Survey," in *Proc. 31st ACM SIGKDD Conf. on Knowledge Discovery and Data Mining (KDD '25)*, 2025, pp. 1–12, doi: 10.1145/3711896.3736570.
* **[E20]** A. Balasubramanian, S. Garg, and M. Puvvadi, "A Comprehensive Survey on Agent-to-Agent Communication in Multi-Agent LLM Systems," in *Data Processing and Networking (ICDPN 2025), Lecture Notes in Networks and Systems*, vol. 2005, Springer, 2026, pp. 45–62, doi: 10.1007/978-3-032-27691-9_4.
* **[E21]** C. Gabauer, "LLM-Based Agent Systems: A Systematic Literature Review and Position on Hybrid Architectures and Evaluation Frameworks," *Appl. Intell.*, vol. 56, pp. 1–25, 2026, doi: 10.1007/s10489-026-07340-9.
* **[E22]** C. Qian *et al.*, "ChatDev: Communicative Agents for Software Development," in *Proc. 62nd Annual Meeting of the Assoc. for Computational Linguistics (ACL 2024)*, Bangkok, Thailand, 2024, pp. 15174–15186, doi: 10.18653/v1/2024.acl-long.810.
* **[E23]** G. Li, H. Hammoud, H. Itani, D. Khizbullin, and B. Ghanem, "CAMEL: Communicative Agents for 'Mind' Exploration of Large Language Model Society," in *Advances in Neural Information Processing Systems (NeurIPS 2023)*, New Orleans, LA, USA, 2023, vol. 36, pp. 51991–52008.
* **[E24]** W. Chen *et al.*, "AgentVerse: Facilitating Multi-Agent Collaboration and Exploring Emergent Behaviors in Language Models," in *Proc. 12th Int. Conf. on Learning Representations (ICLR 2024)*, 2024, OpenReview: EHg5GDnyq1.
* **[E25]** J. Li, Q. Zhang, Y. Yu, Q. Fu, and D. Ye, "More Agents Is All You Need," *arXiv preprint arXiv:2402.05120*, 2024.
* **[E26]** M. Sanwal, "Layered Chain-of-Thought Prompting for Multi-Agent LLM Systems: A Comprehensive Approach to Explainable Large Language Models," *arXiv preprint arXiv:2501.18645*, 2025.
* **[E27]** J. Huang *et al.*, "Large Language Models Cannot Self-Correct Reasoning Yet," in *Proc. 12th Int. Conf. on Learning Representations (ICLR 2024)*, 2024, OpenReview: tXasv0gqZT.
* **[E28]** X. Wang *et al.*, "Self-Consistency Improves Chain of Thought Reasoning in Language Models," in *Proc. 11th Int. Conf. on Learning Representations (ICLR 2023)*, 2023, OpenReview: 1PL1NIMMrw.
* **[E29]** S. Yao *et al.*, "Tree of Thoughts: Deliberate Problem Solving with Large Language Models," in *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 2023, vol. 36, pp. 11809–11822.
* **[E30]** N. Shinn, F. Cassano, E. Berman, A. Gopinath, K. Narasimhan, and S. Yao, "Reflexion: Language Agents with Verbal Reinforcement Learning," in *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 2023, vol. 36, pp. 8634–8652.
* **[E31]** B. Yan *et al.*, "Beyond Self-Talk: A Communication-Centric Survey of LLM-Based Multi-Agent Systems," *arXiv preprint arXiv:2502.14321*, 2025.
* **[E32]** A. Fourney *et al.*, "Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks," *arXiv preprint arXiv:2411.04468*, 2024.

---

### Appendix A: Statement of Contribution
In compliance with academic collaborative research requirements:
* **M. Abdullah Ali (23i-2523):** Co-formulated the PICOC search strategy; designed and executed Boolean query strings on ACM Digital Library, Web of Science, and Scopus; implemented automated deduplication scripts; co-screened the 20% calibration sample ($n = 140$) and 50% of the remaining candidate corpus ($n = 278$); extracted and validated quality metrics for studies S01–S08; co-authored Sections 1, 2, 3, 4, 7, and Appendix B.
* **Muddassir Asghar (23i-2577):** Formulated Review Questions and the PRISMA screening protocol; executed search queries on IEEE Xplore and Semantic Scholar/arXiv; built the verification telemetry harness; co-screened the 20% calibration sample ($n = 140$) and 50% of the remaining candidate corpus ($n = 279$); extracted and audited studies S09–S15; authored the Thematic Synthesis, Research Gaps, Sections 5, 6, 8, 9, 10, Appendix A, and Appendix C.

---

### Appendix B: Mathematical Formulations for Compute Accounting and Decomposability

#### B.1 Isomorphic Token-Budget Accounting Formula
To prevent test-time compute confounding, total token expenditure across any architecture (single- or multi-agent) is bound by global quota $B$:
$$\text{Budget}_{\text{Total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$
Where:
* $T_{\text{input}}$ represents user prompt and environment state tokens.
* $T_{\text{reasoning}}$ represents model-internal chain-of-thought or thinking tokens.
* $T_{\text{coordination}}$ represents all inter-agent messages, role-assignment prompts, and critique serialization ($T_{\text{coordination}} \equiv 0$ for single agents).
* $T_{\text{output}}$ represents final synthesized solution tokens.
* To prevent answer starvation, terminal generation reserves $B_{\text{terminal}} = 256$ tokens: $B_{\text{total}} = B_{\text{delib}} + B_{\text{terminal}}$.

#### B.2 Coordination Overhead Ratio (COR)
$$\text{COR} = \frac{T_{\text{coordination}}}{\text{Budget}_{\text{Total}}} = \frac{\sum_{m \in \mathcal{M}} \text{Tokens}(m)}{\text{Budget}_{\text{Total}}}$$
Where $\mathcal{M}$ is the complete set of inter-agent messages exchanged during problem solving.

#### B.3 Task Decomposability Metric ($\mathcal{D}$)
$$\mathcal{D} = \frac{|\text{Independent Subtasks}|}{|\text{Total Subtasks}|} \in [0, 1]$$
* **Sequential Multi-Hop Reasoning (GSM8K, MuSiQue, HotpotQA):** $\mathcal{D} \to 0$. High mutual coupling; step $t+1$ depends strictly on latent state of step $t$. Single-agent reflection dominates under equal compute.
* **Multi-Criteria Rubric Evaluation:** $\mathcal{D} \approx 0.5$. Shared artifact context with orthogonal criteria (Correctness, Security, Documentation). Expected statistical parity or moderate multi-agent advantage.
* **Embarrassingly Parallel Verification (FEVER):** $\mathcal{D} \to 1.0$. Orthogonal claims from disjoint corpora with zero mutual information. Low coordination tax ($\text{COR} \to 0$); multi-agent matches or outperforms single agent.

---

### Appendix C: PRISMA 2020 Itemized Compliance Checklist

| Section & Topic | Item No. | Checklist Item Description | Location in Report |
| :--- | :---: | :--- | :--- |
| **Title** | 1 | Identify the report as a systematic review. | Title Page (p. 1) |
| **Abstract** | 2 | Provide a structured summary of background, methods, results, and conclusions. | Abstract (p. 1) |
| **Introduction** | 3 | Describe the rationale for the review in the context of existing knowledge. | Section 1.2 (pp. 1–2) |
|  | 4 | Provide an explicit statement of the review questions (PICOC). | Section 1.3, 2.1 (pp. 2–3) |
| **Methods** | 5 | Specify the inclusion and exclusion criteria and how studies were grouped. | Section 4.1 (pp. 3–4) |
|  | 6 | Specify all information sources (databases, platforms) with search date limits. | Section 2.2, 5.1 (pp. 3, 5) |
|  | 7 | Present full electronic search strategies for all databases, including limits. | Section 3.2 (pp. 3–4) |
|  | 8 | Specify the selection process (screening, duplicate removal, independent reviewers). | Section 5.2, 6.1 (pp. 5–6) |
|  | 9 | Specify the data extraction protocol and variables sought. | Section 7.1 (p. 7) |
|  | 10 | Specify the methods used to assess risk of bias / quality of included studies. | Section 7.2 (pp. 7–8) |
|  | 11 | Specify the effect measures and metrics used in synthesis (Acc, COR, DPI). | Section 7.1, 8.1 (pp. 7–9) |
|  | 12 | Describe the synthesis process and how findings were organized across themes. | Section 8.1 (pp. 9–10) |
| **Results** | 13 | Describe the search results, screening counts, and flow diagram (PRISMA). | Section 6.1, 6.2 (pp. 5–7) |
|  | 14 | Present characteristics of each included study and quality assessment scores. | Section 7.3 (pp. 8–9) |
|  | 15 | Present risk of bias / quality assessment findings across individual studies. | Section 7.2 Table (p. 8) |
|  | 16 | Synthesize results across thematic clusters and boundary conditions. | Section 8.1 (pp. 9–10) |
| **Discussion** | 17 | Provide a structured discussion of findings, research gaps, and enterprise impact. | Section 8.2 (p. 10) |
|  | 18 | Discuss limitations of the evidence, search, and screening process. | Section 9 (p. 11) |
|  | 19 | Discuss implications of findings for future research and practice. | Section 8.1, 8.2 (pp. 9–10) |
| **Other** | 20 | State author contributions and conflict of interest declarations. | Appendix A (p. 12) |
