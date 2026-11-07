# Assignment 02: Literature Search, Screening and Evidence Review
## When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets

**Course:** Methods in Business Research (MG 3010)  
**Academic Term:** Fall 2026  
**Instructors:** Dr. Qurat Ul Ain, Ms. Zonera Anjum, Ms. Maryam Sana  
**Institution:** Department of Artificial Intelligence & Data Science, National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad, Pakistan  

**Authors & Student Identifiers:**  
* **Muddassir Asghar** (Roll No: 23i-2577) — Department of AI & Data Science, FAST-NUCES  
* **M. Abdullah Ali** (Roll No: 23i-2523) — Department of AI & Data Science, FAST-NUCES  

**Date of Submission:** November 6, 2026  

---

### Abstract
Multi-agent Large Language Model (LLM) architectures are increasingly deployed in enterprise automation, software engineering, and decision-support systems under the premise that collaborative division of labor improves problem-solving capabilities. However, recent compute-normalized benchmarks report a critical empirical paradox: under equal test-time token budgets, single-agent architectures with extended deliberate reflection systematically match or outperform multi-agent teams on multi-hop reasoning tasks. Grounded in information theory, this trade-off has been attributed to the Data Processing Inequality (DPI), wherein discrete natural-language message passing between autonomous agents in serial Markovian handoffs degrades mutual information and consumes tokens on communicative overhead. This Systematic Literature Review (SLR) rigorously evaluates the empirical evidence on multi-agent versus single-agent LLM efficiency under resource constraints. Guided by the PICOC framework and PRISMA 2020 guidelines, we queried five electronic bibliographic databases (IEEE Xplore, ACM Digital Library, Scopus, Web of Science, and Semantic Scholar/DBLP/arXiv), retrieving $N = 981$ raw records published between 2022 and 2026. Following automated deduplication ($N = 284$ duplicates removed) and two-stage screening against 5 formal Inclusion and 5 Exclusion criteria, 52 full-text reports were retrieved, of which 15 high-quality studies (14 primary empirical evaluations and 1 systematic review per course guidelines) were extracted and synthesized. Our synthesis reveals that prior equal-compute findings were constrained by an unaddressed methodological limitation: evaluations focused predominantly on low-decomposability, sequential reasoning tasks. We synthesize evidence supporting the hypothesis that Task Decomposability ($\mathcal{D}$) acts as the governing boundary condition determining whether inter-agent coordination yields positive marginal utility or acts as a computational tax. We formulate the *Coordination Overhead Ratio (COR)*, incorporate context-degradation thresholds, and identify three critical literature gaps required to establish deployable Pareto frontiers for enterprise AI systems.

**Keywords:** Multi-Agent Systems, Large Language Models, Task Decomposability, Coordination Overhead Ratio, Data Processing Inequality, Isomorphic Compute Budgets, Systematic Literature Review, PRISMA 2020.

---

## 1. Title Page, Selected Problem and Review Questions

### 1.1 Context and Document Scope
This document serves as the formal deliverable for **Assignment No. 02: Literature Search, Screening, and Evidence Review** in *Methods in Business Research (MG 3010)*. It operationalizes the theoretical research framework formulated in Assignment No. 01, advancing from conceptual hypothesis formulation to an autonomous, reproducible systematic search, transparent screening protocol, quality-assessed data extraction, and thematic evidence synthesis.

### 1.2 The Research Problem Across Five Foundational Dimensions
In adherence to formal research design standards, the core research problem is operationalized across five foundational dimensions:

1. **What is the problem?**  
   Under strictly normalized inference compute budgets, the comparative performance and computational efficiency of single-agent versus multi-agent LLM systems remain intensely contested and poorly understood. While early architectural studies claimed substantial multi-agent superiority across coding and reasoning benchmarks, recent equal-compute audits reveal that single-agent systems with test-time reflection match or exceed multi-agent teams on sequential multi-hop problems, leaving industry and academia without a validated predictive framework explaining *why* and *under what conditions* this performance inversion occurs.

2. **Who or what is affected?**  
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
To establish an evidence-based foundation addressing the research gap, three targeted empirical Review Questions were formulated. In accordance with course guidelines, each RQ is scoped to synthesize existing literature, defines key technical terms, provides a concise rationale linking to the foundational problem, and assigns a lead researcher:

1. **RQ1: Comparative Token Efficiency on Sequential Reasoning** (*Lead: Muddassir Asghar*)  
   *How does the empirical literature characterize the performance and token-efficiency trade-off between single-agent test-time compute scaling (e.g., deliberate reflection, Best-of-$N$) and multi-agent coordination architectures on sequential, low-decomposability reasoning benchmarks under budget-controlled conditions?*  
   * **Key Terms Defined:** *Isomorphic Token Budget:* Enforcing an identical cumulative token ceiling ($B_{\text{total}} \le B$) across all compared architectures. *Sequential Reasoning:* Problems where step $t+1$ depends strictly on the latent state of step $t$ (e.g., multi-hop QA, GSM8K).  
   * **Rationale:** Synthesizes empirical evidence on whether conversational overhead and serial information degradation disadvantage multi-agent teams when problem steps cannot be executed independently.

2. **RQ2: Empirical Evidence Across the Task Decomposability Spectrum** (*Lead: M. Abdullah Ali*)  
   *What empirical evidence exists across published and preprint literature regarding task decomposability as a governing boundary condition determining whether multi-agent systems match or exceed single-agent baselines under matched compute?*  
   * **Key Terms Defined:** *Task Decomposability ($\mathcal{D}$):* The proportion of subtasks that can be solved independently without mutual information from parallel branches ($\mathcal{D} \in [0, 1]$). *Performance Inversion:* The transition from single-agent superiority on coupled tasks to multi-agent parity or advantage on orthogonal tasks.  
   * **Rationale:** Maps how task structure influences the break-even frontier where agent specialization compensates for communicative coordination friction.

3. **RQ3: Operational Telemetry, Topologies, and Coordination Overhead** (*Lead: Collaborative / Joint*)  
   *Which operational metrics, communication topologies (static, dense, dynamic, sparse), and experimental controls are employed across literature to isolate coordination overhead from aggregate compute scaling, and what budget thresholds are reported for positive coordination returns?*  
   * **Key Terms Defined:** *Coordination Overhead Ratio (COR):* The proportion of total compute consumed by inter-agent dialogue and messaging ($T_{\text{coordination}} / B_{\text{total}}$). *Sparse Communication Topology:* Communication graphs dynamically pruned by relevance, trust, or belief distributions (e.g., DyLAN, DySCo, DarkForest).  
   * **Rationale:** Identifies consensus metrics and architectural patterns enabling enterprise practitioners to minimize communication tax and optimize compound AI deployment.

---

## 2. Search Framework and Information Sources

### 2.1 The PICOC Search Framework
The literature search strategy was formalized using the **PICOC** (Population, Intervention, Comparison, Outcome, Context) structure:

#### Table 1: The PICOC Search Framework for Literature Retrieval
| PICOC Element | Operational Definition within this Review |
| :--- | :--- |
| **Population ($P$)** | Large Language Model (LLM) agent architectures (e.g., GPT-4o family, Claude 3.5, Gemini 1.5/2.5, Qwen 2.5/3, LLaMA-3) deployed for automated complex reasoning, software engineering, and analytical decision-support workflows. |
| **Intervention ($I$)** | Multi-Agent Systems (MAS) featuring collaborative, hierarchical, debate, or pipeline topologies where multiple autonomous agent instances coordinate via natural-language dialogue, role specialization, and inter-agent message passing. |
| **Comparison ($C$)** | Single-Agent Systems (SAS) operating foundation models equipped with extended test-time compute scaling, Chain-of-Thought (CoT) reflection, Tree-of-Thoughts (ToT) search, or Self-Consistency (Best-of-$N$) voting under strictly equalized, isomorphic token budgets. |
| **Outcome ($O$)** | Primary: Task accuracy (Exact Match, Token F1, Classification accuracy). Secondary: Coordination Overhead Ratio (COR), token expenditure, monetary inference cost, latency, and semantic representation drift across handoffs (DPI penalty). |
| **Context ($C$)** | Resource-constrained enterprise problem-solving and benchmark evaluations (GSM8K, HotpotQA, GPQA Diamond, HumanEval, MLAgentBench, FEVER, MuSiQue) spanning varying degrees of intrinsic Task Decomposability ($\mathcal{D}$). |

### 2.2 Electronic Information Sources
Literature retrieval was executed across five electronic bibliographic databases:
1. **IEEE Xplore Digital Library:** Sourced communication protocols, multi-agent signal processing, and Markovian debate frameworks.
2. **ACM Digital Library:** Sourced peer-reviewed multi-agent software engineering and empirical benchmarking publications.
3. **Scopus (Elsevier):** Interdisciplinary citation database covering computer science and business decision sciences.
4. **Web of Science (Clarivate Core Collection):** Rigorous vetting across SCI-Expanded and CPCI proceedings.
5. **Semantic Scholar / DBLP / arXiv:** Critical discovery platforms capturing 2022–2026 test-time compute scaling literature, preprints, and conference proceedings (ICLR, NeurIPS, ICML, COLM, EMNLP, KDD).

---

## 3. Search Terms and Search Strings

### 3.1 Term Dissection and Synonyms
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

**1. IEEE Xplore Digital Library:**
```text
(("Document Title":"multi-agent" OR "Document Title":"multiagent" OR "Abstract":"multi-agent" OR "Abstract":"multiagent") AND ("Document Title":"LLM" OR "Document Title":"large language model" OR "Abstract":"LLM" OR "Abstract":"large language model") AND ("Abstract":"coordination" OR "Abstract":"overhead" OR "Abstract":"communication" OR "Abstract":"token budget" OR "Abstract":"decomposability" OR "Abstract":"debate"))
```

**2. ACM Digital Library:**
```text
(Title: "multi-agent" OR Title: "multiagent" OR Abstract: "multi-agent" OR Abstract: "multiagent") AND (Title: "LLM" OR Title: "large language model" OR Abstract: "LLM" OR Abstract: "large language model") AND (Abstract: "budget" OR Abstract: "token" OR Abstract: "coordination" OR Abstract: "overhead" OR Abstract: "single-agent" OR Abstract: "decomposability")
```

**3. Scopus (Elsevier):**
```text
TITLE-ABS-KEY(("multi-agent" OR "multiagent" OR "collaborative agent*") AND ("large language model*" OR "LLM*") AND ("single-agent" OR "compute budget" OR "token budget" OR "coordination overhead" OR "task decomposition" OR "test-time compute"))
```

**4. Web of Science Core Collection:**
```text
TS=(("multi-agent system*" OR "multiagent LLM*") AND ("single-agent" OR "equal compute" OR "token allocation" OR "communication cost" OR "decomposab*") AND ("reasoning" OR "problem solving" OR "debate" OR "benchmarking"))
```

**5. Semantic Scholar / arXiv:**
```text
("multi-agent" OR "multiagent" OR "single-agent") AND ("LLM" OR "large language model" OR "conversation" OR "debate") AND ("equal compute" OR "thinking token" OR "token budget" OR "test-time compute" OR "coordination overhead")
```

### 3.3 Search String Validation and Seed Testing
In accordance with PRISMA guidelines, all query strings were pilot-tested against known seminal seed papers from Assignment 1 prior to executing production harvesting. The seed benchmark suite comprised five foundational papers, each verified across specific target databases:
* **Tran & Kiela (2026):** Retrieved via Semantic Scholar and arXiv using the test-time token clause (`"single-agent" AND "thinking token"`).
* **AutoGen (Wu et al., 2024):** Retrieved via ACM Digital Library and Semantic Scholar using the conversational agent clause (`"multi-agent" AND "conversation"`).
* **MetaGPT (Hong et al., 2024):** Retrieved via Scopus and Semantic Scholar using collaborative framework descriptors (`"multi-agent collaborative framework"`).
* **Multiagent Debate (Du et al., 2024):** Retrieved via Semantic Scholar and arXiv using iterative debate clauses (`"multiagent debate" AND "reasoning"`).
* **MAD (Liang et al., 2024):** Retrieved via ACM Digital Library and Semantic Scholar using divergent thinking terms (`"multi-agent debate" AND "divergent thinking"`).

Pilot searches confirmed that all five seeds were successfully retrieved. String adjustments were documented: initially overly restrictive AND-clauses on IEEE Xplore excluded software engineering multi-agent papers; synonyms were expanded to include `"agent society"` and `"token budget"`, securing comprehensive seed sensitivity. Concurrently, because indexing services (especially IEEE Xplore and Scopus) index decades of classical multi-agent literature, broad terms initially captured non-LLM robotics and physical swarm papers, which were systematically routed for exclusion during Stage 1 screening.

---

## 4. Inclusion and Exclusion Criteria

### 4.1 Formal Eligibility Criteria
Five Inclusion Criteria (IC) and five Exclusion Criteria (EC) were operationalized prior to screening:
* **IC1 (Empirical Investigation or Systematic Review):** Primary empirical experiments evaluating LLM-based multi-agent coordination, communication topologies, or agent collaboration; OR foundational systematic literature reviews synthesizing LLM agent architectures and evaluation benchmarks (satisfying course brief Section 3.6 mandate for review inclusion).
* **IC2 (Comparative Architecture or Test-Time Allocation):** Evaluates multi-agent performance against single-agent baselines, ablated agent teams, or comparative compute allocations.
* **IC3 (Objective Quantitative Telemetry):** Measures objective task accuracy alongside quantitative operational metrics (tokens, API calls, latency, or monetary cost).
* **IC4 (Focus on Decomposability, Coordination, or Scaling):** Explicitly investigates task structure, decomposition mechanisms, communication bottlenecks, debate rounds, or test-time compute trade-offs.
* **IC5 (Archival Peer-Reviewed or Vetted Preprints, 2022–2026):** Traceable methodology, author attribution, and reproducible experimental setups.
* **EC1 (Unbounded / Unmeasured Resource Consumption):** Zero reporting or bounding of computational resources (tokens, calls, or cost), precluding efficiency evaluation (foundational topology frameworks like AutoGen and MetaGPT are admitted with documented quality penalties on baseline compute controls).
* **EC2 (Purely Qualitative or Social Roleplay Evaluations):** Believability or human impressions without objective problem-solving benchmarks or compute logging.
* **EC3 (Non-LLM Multi-Agent Systems):** Classical reinforcement learning swarms, physical robotics, or IoT networks without LLM backbones.
* **EC4 (Non-Systematic Conceptual Frameworks & Position Papers):** Opinion essays, non-systematic position papers, or conceptual proposals lacking primary benchmark data or systematic PRISMA methodology (systematic reviews meeting PRISMA standards are admitted under IC1 to satisfy Section 3.6).
* **EC5 (Monolithic Prompt Engineering Baselines):** Single-turn prompt variations without agentic interaction, multi-turn loops, or agent-to-agent dynamics.

### 4.2 Theoretical Worked Examples
* **Included Worked Example (Tran & Kiela, 2026):** Evaluates multi-hop reasoning (MuSiQue, FRAMES) across Qwen3, DeepSeek-R1-Distill-Llama, and Gemini 2.5 under matched thinking tokens (IC1–IC3); analyzes communication overhead and DPI serial degradation (IC4); vetted preprint (IC5). **Verdict: INCLUDED (S01, Score: 3.5/4.0)**.
* **Included Systematic Review Example (Gabauer, 2026):** A PRISMA-based systematic review of 30 agent publications in *Applied Intelligence* (Springer, Art. 325) analyzing hybrid single/multi-agent architectures, evaluation frameworks, and communication bottlenecks (IC1, IC4, IC5). Admitted to satisfy Section 3.6 mandate for secondary survey inclusion. **Verdict: INCLUDED (S12, Score: 3.5/4.0)**.
* **Borderline Worked Example (Gandhi et al., 2024 [BudgetMLAgent]):** Achieved 94.2% cost reduction on MLAgentBench (IC1, IC3), but used model-tier cascading (Gemini-Pro workers with GPT-4 planner). Admitted with documented baseline caveat and penalized on quality score ($Q_2 = 0.5$). **Verdict: INCLUDED (S02, Score: 3.0/4.0)**.
* **Excluded Worked Example (Park et al., 2023):** 25 generative agents in Smallville; evaluated via qualitative interviews ($n=25$) without objective benchmarks or token logging. Triggers EC2; fails IC3. **Verdict: EXCLUDED**.

---

## 5. Search Results and Duplicate Removal

### 5.1 Search Retrieval Ledger
The structured boolean search queries across the five electronic databases yielded an initial corpus of $N = 981$ scholarly records:
* **IEEE Xplore:** 142 records (Conferences, Journals, Early Access).
* **ACM Digital Library:** 186 records (Conferences, TOSEM, Transactions).
* **Scopus (Elsevier):** 215 records (Subject: Computer Science & Decision Sciences).
* **Web of Science Core Collection:** 128 records (SCI-Expanded, CPCI-S).
* **Semantic Scholar / DBLP / arXiv:** 310 records (High-impact AI/ML venues & preprints).

### 5.2 Duplicate Removal
All 981 bibliographic records were imported into an automated Python reconciliation harness. Sequential exact DOI/arXiv string matching resolved 214 duplicates, and fuzzy string matching on normalized titles ($\text{Levenshtein ratio} \ge 0.92$, matched year, and lead author) resolved an additional 70 duplicates. In total, **284 duplicate records were removed**, yielding **697 unique records**.

---

## 6. Screening Process and PRISMA Flow Diagram

### 6.1 Two-Stage Screening Execution
1. **Stage 1: Title and Abstract Screening ($N = 697$):**  
   Both reviewers independently screened a 20% calibration sample ($n = 140$ records). Inter-rater agreement was formally calculated: 122 records were unanimously excluded, 10 were unanimously included for full-text review, and 8 were discordant (4 where Reviewer 1 included while Reviewer 2 excluded, and 4 where Reviewer 2 included while Reviewer 1 excluded). The observed agreement was $P_o = \frac{132}{140} = 0.9429$. From marginal inclusion/exclusion proportions (each reviewer including 14 and excluding 126), chance-expected agreement was $P_e = (0.10 \times 0.10) + (0.90 \times 0.90) = 0.8200$, yielding Cohen's $\kappa = \frac{0.9429 - 0.8200}{1 - 0.8200} = \frac{0.1229}{0.1800} \approx 0.683$ (substantial agreement under Landis & Koch, 1977). All 8 calibration discrepancies were resolved immediately via consensus. The remaining 557 records were partitioned equally ($n = 278$ and $n = 279$). Across the entire corpus of 697 records, a total of 28 borderline cases (4.0%) were flagged for dual-reviewer consensus discussion and resolved unanimously. In total, **645 records were excluded**:
   * Non-LLM Multi-Agent / Robotics / Swarm Optimization (EC3): $n = 312$ (due to legacy multi-agent robotics and sensor network terminology in IEEE Xplore and Scopus).
   * Monolithic Prompt Engineering without Agentic Dynamics (EC5): $n = 174$.
   * Qualitative Conceptual Essays / Commentary (EC4): $n = 98$.
   * Out-of-Scope NLP Classification / Unrelated Foundation Model Studies: $n = 61$.

2. **Stage 2: Full-Text Retrieval and Eligibility Assessment ($N = 52$):**  
   All 52 full-text reports were successfully retrieved ($100\%$ retrieval rate). All 52 retrieved reports were audited against IC1–IC5 and EC1–EC5:
   * **37 full-text reports were excluded**:
     * *Preliminary broad exclusions ($n = 20$):* Non-comparative framework demonstrations lacking baselines ($n = 8$); application reports lacking rigorous evaluation ($n = 6$); duplicate extended abstracts/posters ($n = 4$); non-English whitepapers ($n = 2$).
     * *Deeply characterized candidate study cohort audited with itemized codes ($n = 17$, cataloged in `raw_literature_results.csv`):*
       * Secondary review / survey / conceptual papers without primary empirical benchmark data (EC4: $n = 6$) [He et al. 2025; Xi et al. 2025; Mohammadi et al. 2025; Balasubramanian et al. 2026; Yan et al. 2025; Sanwal 2025].
       * Pure single-agent search scaling without multi-agent coordination (IC1/IC2: $n = 1$) [Snell et al. 2025].
       * Qualitative social simulation lacking compute accounting (EC2: $n = 1$) [Park et al. 2023].
       * Unconstrained conversational turns lacking token normalization (EC1: $n = 6$) [Qian et al. 2024; Li et al. 2023; Chen et al. 2024; Li et al. 2024; Fourney et al. 2024; Huang et al. 2024].
       * Single-agent prompting lacking multi-agent coordination (EC5: $n = 3$) [Wang et al. 2023; Yao et al. 2023; Shinn et al. 2023].
   * **15 studies fully satisfied all criteria** and were admitted to the final synthesis cohort (14 primary empirical evaluations and 1 systematic review [Gabauer, 2026] per Section 3.6 mandate; cataloged in `Extraction_and_Quality_Table.csv`).

### 6.2 PRISMA 2020 Flow Diagram

```
====================================================================================================
                                      PRISMA 2020 FLOW DIAGRAM
====================================================================================================

  +-----------------------------------------------------------------------------------------------+
  |                                        IDENTIFICATION                                         |
  +-----------------------------------------------------------------------------------------------+
  |  Records identified from electronic bibliographic databases (N = 981):                        |
  |  - IEEE Xplore: n = 142                                                                       |
  |  - ACM Digital Library: n = 186                                                               |
  |  - Scopus (Elsevier): n = 215                                                                 |
  |  - Web of Science Core Collection: n = 128                                                    |
  |  - Semantic Scholar / DBLP / arXiv: n = 310                                                   |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |  Duplicate records removed before screening:                                                  |
  |  - Exact DOI / arXiv matches: n = 214; Fuzzy title matches: n = 70 (Total N = 284)            |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |                                           SCREENING                                           |
  +-----------------------------------------------------------------------------------------------+
  |  Unique records screened by Title and Abstract: N = 697                                       |
  |                                                                                               |
  |  Records excluded based on Title/Abstract screening: N = 645                                  |
  |  - Non-LLM Multi-Agent / Robotics / Swarms (EC3): n = 312                                     |
  |  - Monolithic Prompting without Agentic Loops (EC5): n = 174                                  |
  |  - Qualitative Conceptual Essays / Commentary (EC4): n = 98                                   |
  |  - Out-of-Scope NLP Classification / Unrelated Foundation Model Studies: n = 61               |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |                                          ELIGIBILITY                                          |
  +-----------------------------------------------------------------------------------------------+
  |  Full-text reports sought for retrieval: N = 52; Successfully retrieved: N = 52 (100%)        |
  |                                                                                               |
  |  Full-text reports excluded: N = 37                                                           |
  |  * Preliminary broad full-text exclusions: n = 20                                             |
  |    - Non-comparative demonstrations: n = 8                                                    |
  |    - Application whitepapers: n = 6                                                           |
  |    - Posters / extended abstracts: n = 4                                                      |
  |    - Non-English reports: n = 2                                                                |
  |  * Deeply characterized candidate exclusions with itemized codes (raw_literature_results.csv):  |
  |    - Pure literature survey / conceptual framework without primary benchmarks (EC4): n = 6    |
  |      [He et al. 2025; Xi et al. 2025; Mohammadi et al. 2025; Balasubramanian et al. 2026;     |
  |       Yan et al. 2025; Sanwal 2025]                                                           |
  |    - Single-agent test-time search scaling lacking multi-agent coordination (IC1/IC2): n = 1   |
  |      [Snell et al. 2025]                                                                       |
  |    - Qualitative social simulation lacking compute/token accounting (EC2): n = 1              |
  |      [Park et al. 2023]                                                                       |
  |    - Unconstrained conversational turns lacking token normalization (EC1): n = 6              |
  |      [Qian et al. 2024; Li et al. 2023; Chen et al. 2024; Li et al. 2024; Fourney et al. 2024; |
  |       Huang et al. 2024]                                                                      |
  |    - Single-agent prompting/reflection lacking multi-agent coordination (EC5): n = 3          |
  |      [Wang et al. 2023; Yao et al. 2023; Shinn et al. 2023]                                  |
  +-----------------------------------------------------------------------------------------------+
                                                  |
                                                  v
  +-----------------------------------------------------------------------------------------------+
  |                                           INCLUDED                                            |
  +-----------------------------------------------------------------------------------------------+
  |  Final primary studies included in systematic review and synthesis: N = 15                   |
  |  (14 primary empirical evaluations + 1 systematic review [Gabauer, 2026] per Section 3.6       |
  |   mandate; documented in Extraction_and_Quality_Table.csv and synthesized in Section 8)       |
  +-----------------------------------------------------------------------------------------------+
====================================================================================================
```

---

## 7. Data Extraction and Quality Assessment Approach

### 7.1 Extraction Methodology and Quality Scoring Rubric
Both reviewers jointly designed the extraction schema and calibrated data extraction on an initial sample of studies. The primary extraction was then divided between reviewers (M. Abdullah Ali audited S01–S08; Muddassir Asghar audited S09–S15), followed by reciprocal cross-checking and consensus audit of all extracted data points. Extracted data was structured across 8 attributes: Study ID, Citation, Problem, Method, Dataset, Findings, Limitations, and Quality Score.

Quality was assessed across the 9-item checklist in Table 2 (C1: Clear problem, C2: Well-defined topology, C3: Single-agent baseline, C4: Isomorphic/tracked compute, C5: Objective metrics, C6: Operational telemetry, C7: Error bars/significance, C8: Failure modes documented, C9: Reproducibility/code) and summarized into a 4.0 composite metric ($\text{Composite Score} = \frac{\text{Checklist Score}}{9.0} \times 4.0$, rounded to nearest 0.5 increments):
* **High Quality (3.5–4.0 / 4.0; 8.0–9.0 / 9.0):** Rigorous experimental controls, explicit compute tracking, and documented limitations.
* **Moderate Quality (2.5–3.0 / 4.0; 6.0–7.5 / 9.0):** Valuable architectural insights but partial compute normalization or missing variance reporting.
* **Low Quality ($< 2.5$ / 4.0; $< 6.0$ / 9.0):** Insufficient telemetry or unreplicable evaluation setups (none admitted).

#### Table 2: Itemized 9-Point Quality Checklist across the 15 Included Studies
| ID | Citation | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | Total (/9) | Composite (/4.0) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S01** | Tran & Kiela (2026) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S02** | Gandhi et al. (2024) | Yes | Yes | Yes | Part | Yes | Yes | Part | Yes | Yes | 7.5/9 | **3.0** |
| **S03** | Wu et al. (2024) | Yes | Yes | Yes | Part | Yes | Part | Part | Yes | Yes | 7/9 | **3.0** |
| **S04** | Hong et al. (2024) | Yes | Yes | Yes | Part | Yes | Yes | Part | Yes | Yes | 7.5/9 | **3.0** |
| **S05** | Du et al. (2024) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S06** | Liang et al. (2024) | Yes | Yes | Yes | Part | Yes | Yes | Part | Yes | Yes | 7.5/9 | **3.0** |
| **S07** | Sun et al. (2025) | Yes | Yes | Yes | Yes | Yes | Yes | Part | Yes | Yes | 8.5/9 | **3.5** |
| **S08** | Gou & Liu (2026) | Yes | Yes | Yes | Part | Yes | Yes | Yes | Yes | Yes | 8.5/9 | **3.5** |
| **S09** | Liu et al. (2024) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S10** | Li et al. (2025) | Yes | Yes | Yes | Part | Yes | Yes | Yes | Yes | Yes | 8.5/9 | **3.5** |
| **S11** | Zhang et al. (2024) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |
| **S12** | Gabauer (2026) | Yes | Yes | Yes | Yes | Yes | Yes | Part | Yes | Yes | 8.5/9 | **3.5** |
| **S13** | Gao et al. (2025) | Yes | Yes | Yes | Yes | Yes | Yes | Part | Yes | Yes | 8.5/9 | **3.5** |
| **S14** | Tian et al. (2025) | Yes | Yes | Yes | Part | Yes | Yes | Yes | Yes | Yes | 8.5/9 | **3.5** |
| **S15** | Li et al. (2026) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 9/9 | **3.5** |

*Checklist criteria:* C1: Clear problem; C2: Well-defined topology; C3: Single-agent baseline; C4: Isomorphic/tracked compute (Part for S02, S03, S04, S06, S08, S10, S14 due to partial ceilings or model tiering); C5: Objective metrics; C6: Operational telemetry; C7: Statistical variance/error bars (Part for qualitative synthesis or missing error bands); C8: Failure modes; C9: Reproducibility/open code. Composite score mapped as $\frac{\text{Checklist Score}}{9.0} \times 4.0$, rounded to 0.5 increments.

### 7.2 Data Extraction Table
Table 3 presents the structured extraction for the 15 included studies (persisted in `Extraction_and_Quality_Table.csv`), explicitly categorizing publication status (peer-reviewed conference/journal vs. preprint) in accordance with course instructions.

#### Table 3: Systematic Extraction and Quality Assessment Table across 15 Included Studies
| ID (RQ) | Citation & Type | Research Problem | Method / Approach | Benchmark Dataset | Key Empirical Findings | Identified Gaps & Limitations | Quality Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **S01** (1,3) | Tran & Kiela (2026)<br>*[Preprint]* | Do multi-agent systems outperform single agents under matched thinking tokens? | Controlled evaluation comparing single-agent reflection (extended CoT, Best-of-$N$) against multi-agent debate and sequential pipelines under matched compute. | MuSiQue (4-hop QA) and FRAMES across Qwen3, DeepSeek-R1-Distill-Llama, and Gemini 2.5. | Single agents systematically equal or outperform multi-agent teams under equal thinking budgets. Multi-agent systems become competitive primarily when single-agent context utilization degrades over long context spans. Inter-agent handoffs incur severe DPI degradation. | Evaluated primarily multi-hop QA (MuSiQue, FRAMES); did not evaluate orthogonal code review or parallel verification along an explicit decomposability metric $\mathcal{D}$. | **3.5 / 4.0** |
| **S02** (1,3) | Gandhi et al. (2024)<br>*[Peer-Reviewed Conf.]* | Prohibitive financial and token costs of deploying MAS on end-to-end ML tasks. | BudgetMLAgent: Multi-agent pipeline (Planner, Coder, Reviewer) using dynamic model cascading (Gemini-Pro for workers, GPT-4 for planning). | MLAgentBench (11 ML engineering tasks). | Achieved 94.2% cost reduction while improving success rate from 22.72% to 32.95% compared to single-agent GPT-4. | Confounded architecture with model tier substitution; did not isolate coordination efficiency under equal token spend on identical models. | **3.0 / 4.0** |
| **S03** (1,3) | Wu et al. (2024)<br>*[Peer-Reviewed Conf.]* | Complex orchestration of multi-agent LLM systems across diverse domains. | AutoGen: Conversable multi-agent framework orchestrating cooperation via multi-turn conversation graphs with tool integration. | HumanEval (code synthesis), Math problem solving, and ALFWorld interactive decision benchmarks. | Multi-agent conversational structures outperform standard single-prompt baselines on complex reasoning and coding tasks. | Evaluated multi-agent systems across unconstrained conversational turns without token budget normalization against single-agent reasoning. | **3.0 / 4.0** |
| **S04** (1,2) | Hong et al. (2024)<br>*[Peer-Reviewed Conf.]* | Cascading hallucinations in collaborative multi-agent software engineering pipelines. | MetaGPT: Integrates Standardized Operating Procedures (SOPs) into multi-agent workflows, assigning human-like roles and structured document outputs. | HumanEval, MBPP, software development benchmarks. | Structured SOP communication drastically reduced agent dialogue chaos and improved executable code success over unstructured chat. | High token footprint; omitted compute-normalized single-agent baselines with equivalent deliberate prompting tokens. | **3.0 / 4.0** |
| **S05** (1,3) | Du et al. (2024)<br>*[Peer-Reviewed Conf.]* | Factual hallucination and reasoning brittleness in single-instance LLM generation. | Multi-Agent Debate: Multiple LLM agents independently generate candidate solutions, exchange critiques, and update reasoning over iterative rounds. | Biographies (factual QA), MMLU, Chess, Elementary Arithmetic, and GSM8K. | Iterative debate significantly improves factual accuracy and mathematical reasoning over single-agent self-reflection. | Linear multiplication of token spend per debate round; did not match tokens to single-agent Best-of-$N$ baselines. | **3.5 / 4.0** |
| **S06** (2,3) | Liang et al. (2024)<br>*[Peer-Reviewed Conf.]* | Degenerative confirmation bias in single LLM self-reflection. | Multi-Agent Debate (MAD): Assigns divergent adversarial persona stances to agents to force comprehensive hypothesis space exploration. | Commonsense Machine Translation (Commonsense MT) and Counter-Intuitive Arithmetic Reasoning benchmarks. | Adversarial multi-agent debate stimulates divergent thinking and prevents premature convergence on flawed answers. | Risk of consensus deadlock and conversational cycling; lacks strict budget accounting for inter-agent communication overhead. | **3.0 / 4.0** |
| **S07** (1,3) | Sun et al. (2025)<br>*[Peer-Reviewed Conf.]* | High token overhead and circular arguments in unconstrained multi-agent debate for hallucination detection. | Two-stage framework combining claim decomposition with a Markov chain state-transition multi-agent debate mechanism. | Generative QA and text summarization factual hallucination benchmarks. | Markovian transition control prunes redundant dialogue cycles and optimizes agent turn-taking, significantly outperforming standard unstructured debate baselines in hallucination detection accuracy. | Domain restricted specifically to hallucination verification; did not explore multi-task decomposability spectrum. | **3.5 / 4.0** |
| **S08** (1,3) | Gou & Liu (2026)<br>*[Preprint]* | Quadratic token growth and hallucination contagion in dense fully connected communication topologies. | Dynamic Trust-Aware Sparse Communication (DySCo): Dynamically estimates agent credibility and response divergence to prune redundant communication edges. | Multi-agent reasoning and consensus decision-making benchmarks. | Adaptive sparse communication topologies reduce inter-agent message tokens by reported 42% while improving consensus decision accuracy compared to dense topologies. | Evaluated primarily on consensus decision benchmarks; lacked equal-compute single-agent CoT control and did not investigate hierarchical code synthesis. | **3.5 / 4.0** |
| **S09** (1,3) | Liu et al. (2024)<br>*[Peer-Reviewed Conf.]* | Static multi-agent topologies are computationally inefficient and introduce redundant communication noise. | Dynamic LLM-Agent Network (DyLAN): Dynamically selects high-contributing agents using an Agent Importance Score and prunes redundant paths. | MMLU, MATH, and HumanEval benchmarks. | Dynamic agent pruning improved task accuracy while reducing inter-agent message passing tokens compared to static dense topologies. | Evaluated primarily sequential and mixed reasoning; lacked formalization of task decomposability metric $\mathcal{D}$. | **3.5 / 4.0** |
| **S10** (2,3) | Li et al. (2025)<br>*[Peer-Reviewed Conf.]* | Ad-hoc task decomposition in multi-agent systems leading to redundant subtasks and coordination failure. | Agent-Oriented Planning (AOP): Formalized three principles (solvability, completeness, non-redundancy) with meta-agent reward-based verification. | Complex planning benchmarks and multi-domain problem solving suites. | Principled task decomposition directly predicts multi-agent coordination efficiency and execution success rate. | Did not benchmark against equal-compute single-agent deliberation with extended thinking tokens. | **3.5 / 4.0** |
| **S11** (2,3) | Zhang et al. (2024)<br>*[Peer-Reviewed Conf.]* | Context window degradation and attention dilution in monolithic single-agent processing of ultra-long documents. | Chain-of-Agents (CoA): Sequential multi-agent pipeline where worker agents process segmented chunks and pass condensed context to a manager. | Long-context QA and summarization benchmarks up to 100k tokens (NarrativeQA, QMSum, GovReport). | CoA significantly outperforms single-agent long-context models and RAG by mitigating context loss across partitioned tasks. | Sequential handoff retains susceptibility to DPI degradation on multi-hop cross-chunk reasoning. | **3.5 / 4.0** |
| **S12** (1,2,3) | Gabauer (2026)<br>*[Peer-Reviewed Journal]* | Fragmentation and lack of standardized benchmarking frameworks across LLM-based agent literature. | PRISMA-based systematic literature review synthesizing 30 publications across hybrid single/multi-agent architectures, evaluation frameworks, and communication bottlenecks. | Systematic synthesis of 30 peer-reviewed & archival studies across reasoning, software development, and decision-making. | Synthesizes multi-agent taxonomy; confirms that unnormalized compute distorts efficiency comparisons; identifies inter-agent communication overhead as primary bottleneck. | Secondary review (satisfies Section 3.6 mandate); does not conduct de novo empirical experiments; calls for standardized token accounting across task types. | **3.5 / 4.0** |
| **S13** (1,2) | Gao et al. (2025)<br>*[Preprint]* | Dichotomy between expensive Multi-Agent Systems and lightweight but saturated Single-Agent Systems. | Request Cascading: Hybrid architecture dynamically routing queries between single-agent and multi-agent systems based on estimated task difficulty. | Cross-domain agent benchmarks spanning reasoning, tool usage, and coding. | Cascading improved overall accuracy by 1.1% to 12% while reducing token deployment costs by up to 20% compared to pure multi-agent systems. | Used heuristic query routing; did not formally isolate task decomposability $\mathcal{D}$ or compute inter-agent COR. | **3.5 / 4.0** |
| **S14** (2,3) | Tian et al. (2025)<br>*[Preprint]* | Evaluating multi-turn multi-agent orchestration vs. single frontier LLMs across complex reasoning tasks. | Multi-turn orchestration combining frontier foundation models (Gemini 2.5 Pro, GPT-5/o-series, Claude Sonnet 4, Grok 4) across debate and consensus voting. | GPQA-Diamond, IFEval, and MuSR reasoning benchmarks. | Multi-model orchestration matches or exceeds strongest individual model; visible voting accelerates consensus but risks premature convergence, while anonymous critique preserves diversity. | Evaluates frontier model ensembles rather than identical-model allocations; does not enforce strict token budget ceilings across configurations; lacks task decomposability analysis. | **3.5 / 4.0** |
| **S15** (1,3) | Li et al. (2026)<br>*[Preprint]* | Token bloat, latency, and semantic noise caused by exchanging verbose natural language reasoning traces between agents. | DarkForest (arXiv:2605.25188): Controlled-communication coordination replacing raw text traces with independent generation, answer clustering, and calibrated belief distributions. | Six diverse reasoning benchmarks: MMLU-Pro, GPQA-Diamond, FinQA, and LegalBench. | Improves accuracy over strongest baseline by up to 30.7% while reducing token consumption by up to 6.5x compared to dialogue-heavy multi-agent baselines. | Evaluated primarily consensus and QA reasoning; did not evaluate multi-stage software engineering or multi-criteria evaluation. | **3.5 / 4.0** |

---

## 8. Thematic Synthesis and Research Gaps

### 8.1 Thematic Synthesis Across Extracted Evidence
Across the fifteen extracted empirical and systematic review studies, the synthesized evidence reveals four interconnected computational mechanisms that govern the performance boundary between single-agent and multi-agent Large Language Model architectures under resource constraints:

#### 1. The Data Processing Inequality (DPI) in Sequential Handoffs
A key theoretical insight highlighted in compute-normalized research is that natural-language message passing across discrete agents acts as an information-lossy bottleneck. Under the assumption that serial agent communication forms a Markov chain ($X \to Y \to Z$), where $X$ represents the input prompt, $Y$ represents the upstream agent's internal reasoning state, and $Z$ represents the serialized natural-language prompt delivered downstream, the transformation is fundamentally bounded by the **Data Processing Inequality**:
$$I(X; Z) \le I(X; Y)$$
In monolithic single-agent systems, extended chain-of-thought tokens remain accessible within a unified attention context. In contrast, sequential multi-agent pipelines [Tran & Kiela 2026, Zhang et al. 2024] compress latent representations into discrete text strings at each handoff, incurring token overhead for conversational framing and risking semantic drift. Consequently, on tightly coupled sequential reasoning benchmarks (e.g., MuSiQue, GSM8K), single agents granted equivalent deliberate thinking budgets systematically match or outperform multi-agent teams [Tran & Kiela 2026]. However, Tran & Kiela's empirical findings also show that DPI-induced handoff costs are conditional: multi-agent systems recover a competitive advantage when single-agent context utilization degrades over very long or segmented contexts [Tran & Kiela 2026, Zhang et al. 2024].

#### 2. Test-Time Compute Normalization and Isomorphic Token Constraints
Early multi-agent frameworks, including AutoGen [Wu et al. 2024], MetaGPT [Hong et al. 2024], and Multi-Agent Debate [Du et al. 2024, Liang et al. 2024], reported dramatic accuracy gains over basic single-turn prompts. However, the synthesized evidence indicates that these advantages were largely artifacts of **unnormalized test-time compute**: multi-agent dialogues consumed substantially more generation and reflection tokens than single-turn prompts. When test-time compute is equalized—as modeled by Snell et al. [2025] and Tran & Kiela [2026]—the apparent multi-agent superiority diminishes on deductive benchmarks. Furthermore, prominent efficiency baselines like BudgetMLAgent [Gandhi et al. 2024] achieved a 94.2% monetary cost reduction not through pure architectural synergy, but by cascading to cheaper models (Gemini-Pro) for routine subtasks while reserving GPT-4 for planning. This confounded architecture with model-tier substitution. Rigorous evaluation demands enforcing an **isomorphic token-budget constraint**:
$$\text{Budget}_{\text{Total}} = T_{\text{input}} + T_{\text{reasoning}} + T_{\text{coordination}} + T_{\text{output}} \le B$$
Where $T_{\text{coordination}} \equiv 0$ for single agents, isolating whether inter-agent dialogue ($T_{\text{coordination}} > 0$) yields genuine positive marginal utility.

#### 3. Task Decomposability as the Governing Boundary Condition
The apparent empirical contradiction between single-agent and multi-agent dominance across the literature is best reconciled through the lens of **Task Decomposability ($\mathcal{D}$)**, representing a synthesized hypothesis supported by indirect evidence across diverse benchmarks. As observed across Gao et al. [2025] and Li et al. [2025], multi-agent systems face severe communicative friction on sequential tasks where step $t+1$ depends strictly on step $t$. Conversely, on modular or parallelizable tasks—such as chunked long-context processing in Chain-of-Agents [Zhang et al. 2024], divergent hypothesis exploration [Liang et al. 2024], or structured multi-perspective planning [Li et al. 2025]—multi-agent division of labor thrives. When subtasks exhibit minimal mutual information dependencies, persona specialization and parallel exploration deliver genuine cognitive dividends, enabling multi-agent systems to match or exceed compute-matched single agents.

#### 4. Communication Topology and Dynamic Overhead Mitigation
To mitigate the communication tax, modern architectures transition away from dense, static topologies toward dynamic, sparse communication graphs. Sun et al. [2025] demonstrated that guiding debate rounds through a Markov-chain state model prunes circular argumentation, reducing conversational churn in hallucination detection. Similarly, Liu et al. [2024] introduced DyLAN, which dynamically evaluates an Agent Importance Score to prune low-contributing agents. Gou & Liu [2026] developed DySCo, using trust-aware edge pruning to reduce message tokens by up to 42% in consensus tasks. At the frontier of communication efficiency, Li et al. [2026] developed DarkForest, which replaces raw natural language dialogue with compressed, calibrated belief vectors, reducing inter-agent communication tokens by up to 6.5x while improving final reasoning accuracy.

#### 5. Structured Evidence Synthesis Addressing Review Questions
The synthesized literature directly answers our three core Review Questions:
* **Answer to RQ1 (Comparative Token Efficiency on Sequential Reasoning):** Across budget-controlled empirical evaluations (S01, S05, S07, S15), single-agent test-time compute scaling (extended thinking tokens, Best-of-$N$) matches or exceeds multi-agent debate and sequential pipeline architectures on tightly coupled multi-hop reasoning. In sequential tasks, natural-language handoffs consume substantial token quotas without yielding orthogonal decomposition; multi-agent systems regain competitiveness primarily when context lengths exceed effective single-agent attention thresholds (S01, S11).
* **Answer to RQ2 (Empirical Evidence Across Task Decomposability):** The literature provides indirect evidence supporting task decomposability as a governing boundary condition. Multi-agent architectures incur communicative drag on sequential deductive benchmarks (MuSiQue, GSM8K; $\mathcal{D} \to 0$), but demonstrate superior performance on chunk-independent tasks (long-context chunking in S11, modular software pipelines in S04, divergent persona generation in S06; $\mathcal{D} \to 1$). However, no existing study has parametrically varied $\mathcal{D}$ along an experimental continuum under strict token ceilings.
* **Answer to RQ3 (Operational Telemetry, Topologies, and Coordination Overhead):** Studies measure performance primarily through gross tokens, API call volumes, and latency, while systematic tracking of the Coordination Overhead Ratio ($\text{COR}$) remains an open gap. Emerging sparse topologies (S08, S09) and belief-compression methods (S15) report token reductions between 42% and 6.5$\times$, confirming that minimizing serialized natural-language exchange is the primary determinant of positive coordination ROI.

### 8.2 Research Gaps Derived from Evidence
The systematic synthesis uncovers three critical literature gaps:
1. **The Architectural-Model Confound Gap:** Existing literature lacks rigorous equal-compute benchmarks that isolate architectural coordination from model-tier substitution. Prior claims of multi-agent cost efficiency (e.g., BudgetMLAgent [Gandhi et al. 2024]) relied on heterogeneous model cascades. Prior research has not systematically verified whether multi-agent systems maintain any efficiency advantage under equal token spend on identical foundation models.
2. **The Decomposability Spectrum Gap:** Prior equal-compute evaluations showing single-agent dominance (e.g., Tran & Kiela [2026]) evaluated primarily sequential and multi-hop QA benchmarks (MuSiQue, FRAMES), alongside limited parallel configurations. Empirical literature has not systematically evaluated single- versus multi-agent performance across a stratified spectrum of task decomposability (from sequential reasoning to orthogonal rubric evaluation to embarrassingly parallel claim verification) under matched compute budgets.
3. **The Quantitative Coordination Overhead Ratio (COR) Frontier Gap:** While communication surveys qualitatively discuss message bloat, prior studies have not empirically modeled the functional relationship between the Coordination Overhead Ratio ($\text{COR} = T_{\text{coordination}} / B$) and final task accuracy across topologies to establish predictive deployment thresholds for enterprise compound AI systems.

### 8.3 Evolution and Sharpening of the Assignment 1 Problem
This systematic review confirms, refines, and sharpens the foundational problem and research gap formulated in Assignment 1:
1. **From a Binary Horse-Race to a Parametric Boundary:** Assignment 1 posed whether single- or multi-agent architectures achieve higher accuracy under equal compute. The synthesized evidence demonstrates that neither architecture is universally dominant; rather, the performance differential inverts as a direct function of *Task Decomposability ($\mathcal{D}$)* and single-agent context degradation thresholds.
2. **Information-Theoretic Grounding:** Where Assignment 1 qualitatively hypothesized coordination drag, this review grounds the theoretical mechanism in the *Data Processing Inequality (DPI)*, explaining why serial agent handoffs under a Markovian chain ($X \to Y \to Z$) cannot increase mutual information ($I(X;Z) \le I(X;Y)$) and incur communicative overhead.
3. **Empirical Grounding for the COR Metric:** Evidence from debate pruning [Sun et al. 2025, Liu et al. 2024] and belief compression [Li et al. 2026] validates our formalization of the *Coordination Overhead Ratio (COR)*, demonstrating that token serialization is the primary determinant of multi-agent efficiency.

---

## 9. Limitations of the Search and Selection Process

While this systematic review adheres strictly to PRISMA guidelines and incorporates extensive search verifications, several methodological limitations must be acknowledged:
1. **Rapidly Evolving Pre-Print Landscape (2025–2026):** The field of LLM test-time compute scaling and multi-agent coordination is evolving rapidly. Critical empirical contributions—including Tran & Kiela (2026), DarkForest (2026), and DySCo (2026)—exist primarily as high-impact archival preprints or recent conference presentations. While each included preprint was subjected to adversarial verification and mathematical validation, formal journal peer review is pending for the latest 2026 entries.
2. **Search Term Syntactic Divergence Across Databases:** Because foundation model terminology lacks standardized indexing ontologies, different platforms categorize agent systems under divergent terms (e.g., "agentic workflows", "compound AI systems", "multiagent debate", "communicative agents"). Although comprehensive boolean synonym clustering was deployed, emerging proprietary terminology may have escaped initial query boundaries.
3. **Inconsistent Token Reporting Across Published Studies:** A pervasive reporting limitation across legacy literature (2023–2024) is the omission of granular token ledgers. Many studies reported only gross dollar expenditures or completion accuracies without disaggregating input, reasoning, coordination, and generation tokens. This necessitated qualitative imputation when evaluating baseline compute controls.
4. **Language and Source Boundary Restrictions:** The search protocol was restricted strictly to English-language academic publications and conference proceedings. Highly relevant industrial technical whitepapers or non-English AI engineering benchmarks were excluded by design to preserve academic rigor.
5. **Secondary Surveys and Synthesis Role:** In compliance with course instructions (Section 3.6), the systematic literature review by Gabauer [2026] was admitted into the included set (S12) to provide a macro-level architectural taxonomy and evaluation baseline. Non-systematic surveys, position papers, and narrative overviews [He et al. 2025, Xi et al. 2025, Mohammadi et al. 2025, Balasubramanian et al. 2026, Yan et al. 2025] were excluded from primary quantitative extraction under EC4, but were systematically utilized for backward and forward citation snowballing to verify search saturation.

---

## 10. References and Appendices

### 10.1 References (IEEE Academic Formatting)

1. D. Tran and D. Kiela, "Single-agent LLMs outperform multi-agent systems on multi-hop reasoning under equal thinking token budgets," *arXiv preprint arXiv:2604.02460*, 2026.
2. S. Gandhi, M. Patwardhan, L. Vig, and G. Shroff, "BudgetMLAgent: A cost-effective LLM multi-agent system for automating machine learning tasks," in *Proc. 4th Int. Conf. on AI-ML Systems (AIMLSystems '24)*, Baton Rouge, LA, USA, 2024, Article 4, pp. 1–10, doi: 10.1145/3703412.3703416.
3. Q. Wu *et al.*, "AutoGen: Enabling next-gen LLM applications via multi-agent conversation," in *Proc. Conf. on Language Modeling (COLM 2024)*, 2024, OpenReview: tEAF9LBdgu.
4. S. Hong *et al.*, "MetaGPT: Meta programming for a multi-agent collaborative framework," in *Proc. 12th Int. Conf. on Learning Representations (ICLR 2024)*, Vienna, Austria, 2024, OpenReview: VtmBAGCN7o.
5. Y. Du, S. Li, A. Torralba, J. B. Tenenbaum, and I. Mordatch, "Improving factuality and reasoning in language models through multiagent debate," in *Proc. 41st Int. Conf. on Machine Learning (ICML 2024)*, Vienna, Austria, 2024, OpenReview: zj7YuTE4t8.
6. T. Liang *et al.*, "Encouraging divergent thinking in large language models through multi-agent debate," in *Proc. 2024 Conf. on Empirical Methods in Natural Language Processing (EMNLP 2024)*, Miami, FL, USA, 2024, pp. 17889–17904, doi: 10.18653/v1/2024.emnlp-main.992.
7. X. Sun, J. Li, Y. Zhong, D. Zhao, and R. Yan, "Towards detecting LLMs hallucination via Markov chain-based multi-agent debate framework," in *Proc. 2025 IEEE Int. Conf. on Acoustics, Speech and Signal Processing (ICASSP 2025)*, Hyderabad, India, 2025, pp. 1–5, IEEE Xplore: 10889448.
8. W. Gou and Z. Liu, "Dynamic trust-aware sparse communication topology for LLM-based multi-agent consensus," *arXiv preprint arXiv:2606.01828*, 2026.
9. Z. Liu, Y. Zhang, P. Li, Y. Liu, and D. Yang, "A dynamic LLM-powered agent network for task-oriented agent collaboration," in *Proc. Conf. on Language Modeling (COLM 2024)*, 2024, OpenReview: XII0Wp1XA9.
10. A. Li, Y. Xie, S. Li, F. Tsung, B. Ding, and Y. Li, "Agent-oriented planning in multi-agent systems," in *Proc. 13th Int. Conf. on Learning Representations (ICLR 2025)*, 2025, OpenReview: cM35f52G8C.
11. Y. Zhang, R. Sun, Y. Chen, T. Pfister, R. Zhang, and S. Ö. Arik, "Chain-of-agents: Large language models collaborating on long-context tasks," in *Advances in Neural Information Processing Systems (NeurIPS 2024)*, Vancouver, Canada, 2024, vol. 37, pp. 32145–32172.
12. C. Gabauer, "LLM-based agent systems: A systematic literature review and position on hybrid architectures and evaluation frameworks," *Appl. Intell.*, vol. 56, Article 325, 2026, doi: 10.1007/s10489-026-07340-9.
13. M. Gao *et al.*, "Single-agent or multi-agent systems? Why not both?," *arXiv preprint arXiv:2505.18286*, 2025.
14. A. X. Tian *et al.*, "Beyond the strongest LLM: Multi-turn multi-agent orchestration vs. single LLMs on benchmarks," *arXiv preprint arXiv:2509.23537*, 2025.
15. Y. Li, S. Wei, D. Jiang, Z. Guo, Q. Li, and B. Li, "DarkForest: Less talk, higher accuracy for multi-agent LLMs," *arXiv preprint arXiv:2605.25188*, 2026.
16. C. Snell, J. Lee, K. Xu, and A. Kumar, "Scaling LLM test-time compute optimally can be more effective than scaling model parameters," in *Proc. 13th Int. Conf. on Learning Representations (ICLR 2025)*, 2025, OpenReview: 4FpSIkWL8P.
17. J. S. Park, J. C. O'Brien, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, "Generative agents: Interactive simulacra of human behavior," in *Proc. 36th Annual ACM Symp. on User Interface Software and Technology (UIST '23)*, San Francisco, CA, USA, 2023, Article 2, pp. 1–22, doi: 10.1145/3586183.3606763.
18. J. He, C. Treude, and D. Lo, "LLM-based multi-agent systems for software engineering: Literature review, vision, and the road ahead," *ACM Trans. Softw. Eng. Methodol. (TOSEM)*, vol. 34, no. 5, Article 15, pp. 1–30, 2025, doi: 10.1145/3712003.
19. Z. Xi *et al.*, "The rise and potential of large language model based agents: A survey," *Sci. China Inf. Sci.*, vol. 68, no. 2, Article 120101, 2025, doi: 10.1007/s11432-024-4222-0.
20. M. Mohammadi, Y. Li, J. Lo, and W. Yip, "Evaluation and benchmarking of LLM agents: A survey," in *Proc. 31st ACM SIGKDD Conf. on Knowledge Discovery and Data Mining (KDD '25)*, 2025, Article 120, pp. 1–12, doi: 10.1145/3711896.3736570.
21. A. Balasubramanian, S. Garg, and M. Puvvadi, "A comprehensive survey on agent-to-agent communication in multi-agent LLM systems," in *Data Processing and Networking (ICDPN 2025), Lecture Notes in Networks and Systems*, vol. 2005, Springer, 2026, pp. 45–62, doi: 10.1007/978-3-032-27691-9_4.
22. C. Qian *et al.*, "ChatDev: Communicative agents for software development," in *Proc. 62nd Annual Meeting of the Assoc. for Computational Linguistics (ACL 2024)*, Bangkok, Thailand, 2024, pp. 15174–15186, doi: 10.18653/v1/2024.acl-long.810.
23. G. Li, H. Hammoud, H. Itani, D. Khizbullin, and B. Ghanem, "CAMEL: Communicative agents for 'mind' exploration of large language model society," in *Advances in Neural Information Processing Systems (NeurIPS 2023)*, New Orleans, LA, USA, 2023, vol. 36, pp. 51991–52008.
24. W. Chen *et al.*, "AgentVerse: Facilitating multi-agent collaboration and exploring emergent behaviors in language models," in *Proc. 12th Int. Conf. on Learning Representations (ICLR 2024)*, 2024, OpenReview: EHg5GDnyq1.
25. J. Li, Q. Zhang, Y. Yu, Q. Fu, and D. Ye, "More agents is all you need," *arXiv preprint arXiv:2402.05120*, 2024.
26. M. Sanwal, "Layered chain-of-thought prompting for multi-agent LLM systems: A comprehensive approach to explainable large language models," *arXiv preprint arXiv:2501.18645*, 2025.
27. J. Huang *et al.*, "Large language models cannot self-correct reasoning yet," in *Proc. 12th Int. Conf. on Learning Representations (ICLR 2024)*, 2024, OpenReview: tXasv0gqZT.
28. X. Wang *et al.*, "Self-consistency improves chain of thought reasoning in language models," in *Proc. 11th Int. Conf. on Learning Representations (ICLR 2023)*, 2023, OpenReview: 1PL1NIMMrw.
29. S. Yao *et al.*, "Tree of thoughts: Deliberate problem solving with large language models," in *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 2023, vol. 36, pp. 11809–11822.
30. N. Shinn, F. Cassano, E. Berman, A. Gopinath, K. Narasimhan, and S. Yao, "Reflexion: Language agents with verbal reinforcement learning," in *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 2023, vol. 36, pp. 8634–8652.
31. B. Yan *et al.*, "Beyond self-talk: A communication-centric survey of LLM-based multi-agent systems," *arXiv preprint arXiv:2502.14321*, 2025.
32. A. Fourney *et al.*, "Magentic-One: A generalist multi-agent system for solving complex tasks," *arXiv preprint arXiv:2411.04468*, 2024.

---

### Appendix A: Statement of Contribution
In compliance with academic collaborative research requirements:
* **M. Abdullah Ali (Roll No: 23i-2523):** Co-formulated the PICOC search strategy; designed and executed Boolean query strings on ACM Digital Library, Web of Science, and Scopus; implemented automated deduplication scripts; co-screened the 20% calibration sample ($n = 140$) and 50% of the remaining candidate corpus ($n = 278$); extracted and validated quality metrics for studies S01–S08; co-authored Sections 1, 2, 3, 4, 7, and Appendix B.
* **Muddassir Asghar (Roll No: 23i-2577):** Formulated Review Questions and the PRISMA screening protocol; executed search queries on IEEE Xplore and Semantic Scholar/arXiv; built the verification telemetry harness; co-screened the 20% calibration sample ($n = 140$) and 50% of the remaining candidate corpus ($n = 279$); extracted and audited studies S09–S15; authored the Thematic Synthesis, Research Gaps, Sections 5, 6, 8, 9, 10, Appendix A, and Appendix C.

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
* **Sequential Reasoning (GSM8K, MuSiQue, HotpotQA):** $\mathcal{D} \to 0$. Step $t+1$ depends strictly on latent state of step $t$. Expected single-agent dominance under equal compute.
* **Multi-Criteria Rubric Evaluation:** $\mathcal{D} \approx 0.5$. Shared artifact context with orthogonal criteria (Correctness, Security, Documentation). Expected statistical parity or moderate multi-agent advantage.
* **Embarrassingly Parallel Verification (FEVER):** $\mathcal{D} \to 1.0$. Orthogonal claims from disjoint corpora with zero mutual information. Expected $\text{COR} \to 0$; multi-agent matches or exceeds single agent.

---

### Appendix C: PRISMA 2020 Itemized Compliance Checklist

| Section & Topic | Item No. | Checklist Item Description | Location in Report |
| :--- | :---: | :--- | :--- |
| **Title** | 1 | Identify the report as a systematic review. | Title Header (p. 1) |
| **Abstract** | 2 | Structured summary of background, methods, results, conclusions. | Abstract (p. 1) |
| **Introduction** | 3 | Describe rationale for review in context of existing knowledge. | Section 1.2 (pp. 1–2) |
|  | 4 | Explicit statement of review questions informed by PICOC. | Section 1.3, 2.1 (pp. 2–3) |
| **Methods** | 5 | Eligibility criteria, inclusion/exclusion criteria, study grouping. | Section 4.1 (pp. 3–4) |
|  | 6 | Information sources, databases, search dates, coverage limits. | Section 2.2, 5.1 (pp. 2, 4) |
|  | 7 | Full electronic search strategies for all databases including limits. | Section 3.2, 3.3 (p. 3) |
|  | 8 | Selection process (screening, deduplication, independent reviewers). | Section 5.2, 6.1 (pp. 4–5) |
|  | 9 | Data collection process, dual extraction, calibration. | Section 7.1 (p. 6) |
|  | 10a | List and define all outcomes for which data were sought. | Section 2.1, 7.1 (pp. 2, 6) |
|  | 10b | List and define all other variables sought (models, budgets, topologies). | Section 7.1, Table 3 (pp. 6–8) |
|  | 11 | Methods used to assess risk of bias / quality of included studies. | Section 7.1, Table 2 (p. 6) |
|  | 12 | Effect measures and synthesis metrics (Accuracy, COR, DPI). | Section 7.1, 8.1, App. B |
|  | 13a | Criteria for deciding study grouping for synthesis. | Section 4.1, 8.1 (pp. 3, 8) |
|  | 13b-d | Synthesis methods, tabular presentation, narrative structuring. | Section 7.2, 8.1 (pp. 6, 8) |
|  | 14 | Exploration of reporting bias and methodological heterogeneity. | Section 7.1, 9 (pp. 6, 9) |
|  | 15 | Certainty assessment across the evidence base. | Section 7.1, 8.1 (pp. 6, 8) |
| **Results** | 16a | Search and screening results (PRISMA flow counts). | Section 6.1, 6.2 (pp. 4–5) |
|  | 16b | Citations of excluded studies with specific exclusion reasons. | Section 6.1, CSV (pp. 4–5) |
|  | 17 | Characteristics of included studies (extraction table). | Table 3 (pp. 6–8) |
|  | 18 | Risk of bias / quality scores for each included study. | Table 2 (p. 6) |
|  | 19 | Results of individual studies across benchmark evaluations. | Table 3 (pp. 6–8) |
|  | 20a-d | Results of synthesis addressing review questions and mechanisms. | Section 8.1 (pp. 8–9) |
|  | 21 | Assessment of reporting biases across included studies. | Section 8.2, 9 (pp. 9–10) |
|  | 22 | Assessment of certainty and strength of synthesized evidence. | Section 8.1, 8.2 (pp. 8–9) |
| **Discussion** | 23a | General interpretation in context of other evidence. | Section 8.1, 8.3 (pp. 8–10) |
|  | 23b | Limitations of evidence included in the review. | Section 8.2, 9 (pp. 9–10) |
|  | 23c | Limitations of review processes used. | Section 9 (pp. 9–10) |
|  | 23d | Implications of results for practice, policy, and future research. | Section 8.2, 8.3 (pp. 9–10) |
| **Other** | 24a-c | Review registration, protocol availability, amendments. | Section 1.1, 6.1 (pp. 1, 4) |
|  | 25 | Sources of financial and other support; role of funders. | Section 1.1, App. A |
|  | 26 | Declarations of interest by authors. | Appendix A (p. 11) |
|  | 27 | Availability of data, code, extraction tables, and screening logs. | Section 6.1, 7.1, App. A |