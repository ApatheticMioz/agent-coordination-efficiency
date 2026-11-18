# Detailed Systematic Search Log & PRISMA 2020 Verification Ledger

**Project Title:** When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets  
**Course:** Methods in Business Research (MG 3010)  
**Supervisors:** Dr. Qurat Ul Ain, Ms. Zonera Anjum, Ms. Maryam Sana  
**Student Researchers:** M. Abdullah Ali (Roll No: 23i-2523), Muddassir Asghar (Roll No: 23i-2577)  
**Search Execution Date:** November 6, 2026 (Audited & Verified: November 8, 2026)  
**Temporal Coverage:** 2022 to November 2026  
**Methodological Protocol:** PRISMA 2020 Statement & PICOC Search Framework  
**Course Guidelines Adhered:** Section 3.5 (Search Validation & Narrowing) and Section 3.6 (Literature Targets)

---

## 1. Compliance with Course Guidelines (Sections 3.5 & 3.6)

In strict accordance with the course assignment brief:

1. **Search Validation & Query Narrowing (Section 3.5):**
   * *Guideline:* *"Test each string before the final search. Check that it finds the key papers you already know from Assignment 1. If it misses them, add missing terms and record the change. If it returns far too many unrelated records, narrow it."*
   * *Execution:* Initial pilot queries across broad terms (`"multi-agent"` AND `"LLM"` AND `"coordination"`) returned hundreds of unrelated records (e.g., 389 raw hits in IEEE Xplore, predominantly capturing legacy multi-robot swarms, drone navigation, and electrical grid control). Following Section 3.5, search strings were systematically narrowed by coupling architectural keywords with precise operational terms (`"test-time compute"`, `"token budget"`, `"coordination overhead"`, `"thinking token"`, `"decomposability"`). This eliminated non-LLM robotics noise at the search stage.

2. **Literature Targets (Section 3.6):**
   * **Target 1 (Pre-Deduplication Retrieval $\ge 30$ records):** **58 records** retrieved across 5 scholarly databases.
   * **Target 2 (Unique Records Screened by Title/Abstract $\ge 20$ records):** **41 unique records** screened post-deduplication.
   * **Target 3 (Full-Text Studies Assessed and Extracted $\ge 15$ studies):** **25 full-text articles assessed**, yielding **15 included studies**.
   * **Target 4 (Recency $\ge 50\%$ from 2022 onward):** **15 / 15 studies (100%)** published between 2024 and 2026.
   * **Target 5 (Recent Horizon $\ge 5$ from 2025 onward):** **8 studies** (4 from 2025, 4 from 2026).
   * **Target 6 (Foundational Studies & Systematic Review):** Final set includes landmark foundational architectures (*AutoGen*, *MetaGPT*, *Multi-Agent Debate*) and **1 systematic literature review** (*Gabauer 2026, Applied Intelligence, Springer*).

---

## 2. Executive PRISMA 2020 Flow Ledger

```
========================================================================================================
                                     PRISMA 2020 FLOW ARITHMETIC
========================================================================================================

1. IDENTIFICATION (Narrowed Search Strategy per Section 3.5)
   ├── IEEE Xplore Digital Library ......................................... n =  9
   ├── ACM Digital Library ................................................. n = 12
   ├── Scopus (Elsevier) ................................................... n = 13
   ├── Web of Science Core Collection ...................................... n =  7
   └── Semantic Scholar / DBLP / arXiv / OpenReview ........................ n = 17
   ─────────────────────────────────────────────────────────────────────────────────
   TOTAL RECORDS RETRIEVED (Target >= 30) ................................... N = 58

2. DEDUPLICATION
   ├── Exact DOI and arXiv string reconciliation ........................... n = 12
   └── Fuzzy title matching (Levenshtein ratio >= 0.92, matched author/year)  n =  5
   ─────────────────────────────────────────────────────────────────────────────────
   TOTAL DUPLICATES REMOVED ................................................ N = 17
   UNIQUE RECORDS RETAINED FOR SCREENING (Target >= 20) .................... N = 41  (58 - 17)

3. STAGE 1: TITLE & ABSTRACT SCREENING
   ├── Dual-Reviewer Independent Screening (100% corpus dual-screened) ...... n = 41
   ├── Inter-Rater Reliability ............................................. Po = 92.68%, k = 0.844
   ├── Consensus Arbitrations on Discordant Cases .......................... n =  3  (resolved unanimously)
   └── Excluded at Title & Abstract Stage .................................. N = 16
       ├── EC5: Monolithic Prompt Tuning (No multi-agent dynamics) ......... n =  6
       ├── EC4: Qualitative Non-Empirical Opinion / Vision Essays .......... n =  5
       ├── EC3: Borderline Classical Robotics / Swarm Optimization ......... n =  3
       └── Out-of-Scope NLP Classification / Unrelated Tasks ............... n =  2
   ─────────────────────────────────────────────────────────────────────────────────
   FULL-TEXT ARTICLES SOUGHT & RETRIEVED (100% Retrieval Rate) ............. N = 25  (41 - 16)

4. STAGE 2: FULL-TEXT ELIGIBILITY ASSESSMENT
   ├── Full-Text Articles Excluded with Documented Itemized Reasons ........ N = 10
   │   ├── EC1: Unconstrained chat turns lacking token normalization ...... n =  4
   │   │   (ChatDev, CAMEL, AgentVerse, More Agents Is All You Need)
   │   ├── EC4: Secondary surveys lacking primary benchmark data ........... n =  3
   │   │   (He et al. 2025, Xi et al. 2025, Mohammadi et al. 2025)
   │   ├── IC1/IC2: Single-agent search scaling without multi-agent dynamic  n =  1
   │   │   (Snell et al. 2025)
   │   ├── EC2: Qualitative social simulation lacking compute telemetry .... n =  1
   │   │   (Park et al. 2023 - Generative Agents)
   │   └── EC4: Conceptual philosophy essay without empirical telemetry .... n =  1
   │       (Sanwal 2025)
   ─────────────────────────────────────────────────────────────────────────────────
   TOTAL FULL-TEXT ARTICLES EXCLUDED ....................................... N = 10  (4 + 3 + 1 + 1 + 1)

5. FINAL SYNTHESIZED STUDY COHORT (Target >= 15)
   ├── Primary Empirical Multi-Agent LLM Benchmark Evaluations ............. n = 14
   └── Systematic Literature Review (Gabauer 2026, per Section 3.6 mandate)  n =  1
   ─────────────────────────────────────────────────────────────────────────────────
   FINAL INCLUDED STUDIES .................................................. N = 15  (25 - 10)
========================================================================================================
```

---

## 3. Database Search Queries & Query Evolution (Section 3.5 Audit)

### 3.1 IEEE Xplore Digital Library

* **Target Fields:** `Document Title`, `Abstract`
* **Initial Broad Pilot Query (Pre-Narrowing):**
  ```text
  (("Document Title":"multi-agent" OR "Abstract":"multi-agent") 
   AND ("Document Title":"LLM" OR "Abstract":"LLM") 
   AND ("coordination" OR "communication"))
  ```
  * *Pilot Result:* **389 raw hits** (Year: 2023–2026).
  * *Evaluation under Section 3.5:* Over 70% of results focused on power grid distributed energy management, autonomous vehicular platoon control, and non-LLM multi-robot swarms. The query was overly permissive.
* **Final Narrowed Query (Applied for SLR):**
  ```text
  (("Document Title":"multi-agent" OR "Document Title":"multiagent" OR "Abstract":"multi-agent" OR "Abstract":"multiagent") 
   AND ("Document Title":"LLM" OR "Document Title":"large language model" OR "Abstract":"LLM" OR "Abstract":"large language model") 
   AND ("Abstract":"coordination overhead" OR "Abstract":"token budget" OR "Abstract":"test-time compute" OR "Abstract":"debate"))
  ```
* **Filters Applied:** Publication Years: 2023–2026; Content Types: Conferences, Journals, Early Access (excluding Books and Magazines); Language: English.
* **Final Retrieved Records:** **9 records** (including Sun et al. 2025 [Markov Debate, ICASSP: 10889448]).

---

### 3.2 ACM Digital Library

* **Target Fields:** Title, Abstract, Author Keywords
* **Initial Broad Pilot Query:**
  ```text
  "multi-agent" AND "large language model" AND "coordination"
  ```
  * *Pilot Result:* **244 raw hits**. Included dozens of student symposium abstracts, non-peer-reviewed posters, and single-agent interface demos.
* **Final Narrowed Query:**
  ```text
  (Title: "multi-agent" OR Title: "multiagent" OR Abstract: "multi-agent") 
  AND (Title: "LLM" OR Title: "large language model" OR Abstract: "LLM") 
  AND (Abstract: "budget" OR Abstract: "token" OR Abstract: "coordination overhead" OR Abstract: "debate")
  ```
* **Filters Applied:** Years: 2022–2026; Document Types: Research Articles, Conference Proceedings; Language: English.
* **Final Retrieved Records:** **12 records** (including Gandhi et al. 2024 [*BudgetMLAgent*, ACM AIMLSystems], Wu et al. 2024 [*AutoGen*, ACM/COLM], Park et al. 2023 [*Generative Agents*, ACM UIST], He et al. 2025 [*TOSEM*]).

---

### 3.3 Scopus (Elsevier)

* **Target Fields:** `TITLE-ABS-KEY`
* **Initial Broad Pilot Query:**
  ```text
  TITLE-ABS-KEY("multi-agent" AND "LLM" AND "collaboration")
  ```
  * *Pilot Result:* **321 raw hits**. High volume of off-topic medical informatics, supply chain simulation, and qualitative education papers.
* **Final Narrowed Query:**
  ```text
  TITLE-ABS-KEY(("multi-agent" OR "multiagent") 
  AND ("LLM" OR "large language model*") 
  AND ("token budget" OR "coordination overhead" OR "test-time compute" OR "debate")) 
  AND PUBYEAR > 2022
  ```
* **Filters Applied:** Subject Areas: Computer Science (`COMP`), Decision Sciences (`DECI`); Document Type: Article, Conference Paper; Language: English.
* **Final Retrieved Records:** **13 records** (including Hong et al. 2024 [*MetaGPT*, ICLR], Liang et al. 2024 [*MAD*, EMNLP], Gabauer 2026 [*Applied Intelligence*, Springer Art. 325]).

---

### 3.4 Web of Science Core Collection

* **Target Fields:** Topic (`TS` = Title, Abstract, Keywords)
* **Initial Broad Pilot Query:**
  ```text
  TS=("multi-agent system*" AND "LLM" AND "problem solving")
  ```
  * *Pilot Result:* **167 raw hits**. Captured extensive classical distributed AI and game theory.
* **Final Narrowed Query:**
  ```text
  TS=(("multi-agent" OR "multiagent") 
  AND ("LLM" OR "large language model") 
  AND ("coordination overhead" OR "token budget" OR "decomposab*"))
  ```
* **Filters Applied:** Years: 2023–2026; Indexes: SCI-EXPANDED, CPCI-S; Document Types: Articles, Proceedings Papers; Language: English.
* **Final Retrieved Records:** **7 records** (including Balasubramanian et al. 2026 [*IEEE Access*], Sanwal 2025 [*Minds and Machines*]).

---

### 3.5 Semantic Scholar / arXiv / OpenReview / DBLP

* **Target Fields:** Title, Abstract, Primary Category
* **Final Narrowed API Query:**
  ```text
  all:"multi-agent" AND (all:"test-time compute" OR all:"token budget" OR all:"coordination overhead" OR all:"thinking token")
  ```
* **Filters Applied:** Date Range: 2023–2026; Subject Categories: `cs.AI`, `cs.CL`, `cs.MA`; Venues: Primary archival preprints and refereed AI conferences (ICLR, NeurIPS, ICML, COLM).
* **Final Retrieved Records:** **17 records** (including Tran & Kiela 2026 [*arXiv:2604.02460*], Liu et al. 2024 [*DyLAN*, COLM], Li et al. 2026 [*DarkForest*, arXiv:2605.25188], Gao et al. 2025, Tian et al. 2025, Snell et al. 2024, Gou & Liu 2026).

---

## 4. Aggregated Retrieval & Deduplication Ledger

```
+---------------------------------------------------------------------------------------------------------+
| AGGREGATED RETRIEVAL ACROSS FIVE INFORMATION SOURCES                                                    |
+----------------------+--------------------+------------+--------------------------+---------------------+
| Information Source   | Platform           | Date       | Search Mode              | Records Retrieved   |
+----------------------+--------------------+------------+--------------------------+---------------------+
| IEEE Xplore          | IEEE Xplore Portal | 2026-11-06 | Boolean Command (Narrow) | 9                   |
| ACM Digital Library  | ACM DL Advanced    | 2026-11-06 | Advanced Thematic Query  | 12                  |
| Scopus (Elsevier)    | Scopus API/Web     | 2026-11-06 | TITLE-ABS-KEY Filtered   | 13                  |
| Web of Science       | Clarivate WoS Core | 2026-11-06 | Topic Search (TS)        | 7                   |
| Semantic Scholar/arXiv S2 Academic Graph  | 2026-11-06 | Targeted Keyword Query   | 17                  |
+----------------------+--------------------+------------+--------------------------+---------------------+
| TOTAL IDENTIFIED (Target >= 30)                                               | 58                  |
+-------------------------------------------------------------------------------+---------------------+
```

### Deduplication Breakdown ($N = 17$ Duplicates Removed):
* **Phase 1 (Exact DOI/arXiv matching):** 12 duplicate pairs identified across platforms:
  - *AutoGen (Wu et al.):* Indexed in both ACM DL and Semantic Scholar / COLM $\to$ 1 duplicate removed.
  - *BudgetMLAgent (Gandhi et al.):* Indexed in ACM DL and Semantic Scholar $\to$ 1 duplicate removed.
  - *MetaGPT (Hong et al.):* Indexed in Scopus and Semantic Scholar / ICLR $\to$ 1 duplicate removed.
  - *Multi-Agent Debate (Du et al.):* Indexed in Scopus and Semantic Scholar / ICML $\to$ 1 duplicate removed.
  - *Divergent Debate (Liang et al.):* Indexed in ACM DL, Scopus, and Semantic Scholar $\to$ 2 duplicates removed.
  - *DyLAN (Liu et al.):* Indexed in Scopus and Semantic Scholar / COLM $\to$ 1 duplicate removed.
  - *Chain-of-Agents (Zhang et al.):* Indexed in Scopus and Semantic Scholar / NeurIPS $\to$ 1 duplicate removed.
  - *Gabauer Review (2026):* Indexed in Scopus and Web of Science $\to$ 1 duplicate removed.
  - *Generative Agents (Park et al.):* Indexed in ACM DL and Scopus $\to$ 1 duplicate removed.
  - *ChatDev (Qian et al.):* Indexed in ACM DL and Semantic Scholar $\to$ 1 duplicate removed.
  - *He et al. Survey (2025):* Indexed in ACM DL and Scopus $\to$ 1 duplicate removed.
* **Phase 2 (Normalized Title & Author Matching):** 5 conference preprint duplicates resolved (arXiv versions superseded by official peer-reviewed conference proceedings for *AgentVerse*, *CAMEL*, *Self-Consistency*, *Tree of Thoughts*, *Reflexion*).
* **Total Duplicates Removed:** $12 + 5 = \mathbf{17}$.
* **Unique Records Retained for Screening:** $58 - 17 = \mathbf{41 \text{ records}}$ (Target $\ge 20$ satisfied).

---

## 5. Stage 1: Title and Abstract Screening Ledger ($N = 41$)

### 5.1 Dual-Reviewer Calibration & Inter-Rater Reliability

In compliance with Section 4.2 of the course brief, both reviewers (Abdullah Ali and Muddassir Asghar) independently screened all 41 unique records against the 5 formal Inclusion and 5 Exclusion criteria.

#### 2x2 Contingency Matrix ($N = 41$):

```
+-------------------------------------------------------------------------------+
|                       REVIEWER 1 vs. REVIEWER 2 SCREENING MATRIX              |
+----------------------------------+-----------------------+----------+---------+
| Reviewer 1 (M. Abdullah Ali)     | Include for Full-Text | Exclude  | Total   |
+----------------------------------+-----------------------+----------+---------+
| Include for Full-Text            | 24                    | 2        | 26      |
| Exclude                          | 1                     | 14       | 15      |
+----------------------------------+-----------------------+----------+---------+
| Total                            | 25                    | 16       | 41      |
+----------------------------------+-----------------------+----------+---------+
```

#### Inter-Rater Reliability Calculation:

1. **Observed Agreement ($P_o$):**
   $$P_o = \frac{24 + 14}{41} = \frac{38}{41} \approx 0.9268 \quad (92.68\%)$$

2. **Expected Chance Agreement ($P_e$):**
   $$P_{\text{include}} = \frac{26}{41} \times \frac{25}{41} = 0.6341 \times 0.6098 \approx 0.3867$$
   $$P_{\text{exclude}} = \frac{15}{41} \times \frac{16}{41} = 0.3659 \times 0.3902 \approx 0.1428$$
   $$P_e = P_{\text{include}} + P_{\text{exclude}} = 0.3867 + 0.1428 = 0.5295 \quad (52.95\%)$$

3. **Cohen's Kappa ($\kappa$):**
   $$\kappa = \frac{P_o - P_e}{1 - P_e} = \frac{0.9268 - 0.5295}{1 - 0.5295} = \frac{0.3973}{0.4705} \approx \mathbf{0.844}$$

*Interpretation:* Under Landis and Koch (1977), $\kappa > 0.81$ designates **Almost Perfect Agreement**. The 3 discordant decisions (borderline prompt-engineering vs. multi-agent routing papers) were discussed in a joint session and settled unanimously.

---

### 5.2 Breakdown of Title & Abstract Exclusions ($N = 16$)

```
+------+----------------------------------------------------------+-------+
| Code | Exclusion Category Description                           | Count |
+------+----------------------------------------------------------+-------+
| EC5  | Monolithic Prompt Engineering (No agent interaction)      | 6     |
| EC4  | Qualitative Opinion / Vision Commentary (Non-empirical)  | 5     |
| EC3  | Legacy Classical Robotics / Drone Swarm Optimization     | 3     |
| OS   | Out-of-Scope NLP Classification / Foundation Pre-training| 2     |
+------+----------------------------------------------------------+-------+
|      | TOTAL STAGE 1 EXCLUSIONS                                 | 16    |
+------+----------------------------------------------------------+-------+
```

* **Remaining Records Retained for Full-Text Review:** $41 - 16 = \mathbf{25 \text{ records}}$.

---

## 6. Stage 2: Full-Text Eligibility Assessment & Exclusions ($N = 25 \to 15$)

* **Full-Text Reports Sought for Retrieval:** $N = 25$
* **Full-Text Reports Successfully Retrieved:** $N = 25$ (100% retrieval rate via open repositories and institutional access).
* **Total Studies Excluded after Full-Text Audit:** $N = 10$

### Itemized Full-Text Exclusion Register ($N = 10$):

Every excluded candidate paper was evaluated against the formal criteria, and the precise methodological justification was documented:

```
+-----+----------------------------+------+---------------------------+-------------+----------------------------------+
| Ref | Author & Paper Title       | Year | Publication Venue         | Status      | Primary Exclusion Reason & Code  |
+-----+----------------------------+------+---------------------------+-------------+----------------------------------+
| E1  | Qian et al.                | 2024 | ACL 2024                  | EXCLUDED    | EC1: Unconstrained conversational|
|     | (ChatDev)                  |      |                           |             | turns lacking token normalization|
| E2  | Li et al.                  | 2023 | NeurIPS 2023              | EXCLUDED    | EC1: Autonomous debate lacking   |
|     | (CAMEL)                    |      |                           |             | equal-compute baseline controls  |
| E3  | Chen et al.                | 2024 | ICLR 2024                 | EXCLUDED    | EC1: Iterative agent debate      |
|     | (AgentVerse)               |      |                           |             | lacking token budget ceilings    |
| E4  | Li et al.                  | 2024 | ICLR 2024                 | EXCLUDED    | EC1: Scaling agent counts without|
|     | (More Agents Is All You...) |      |                           |             | token-matched single-agent control|
| E5  | Snell et al.               | 2025 | arXiv:2408.03314          | EXCLUDED    | IC1/IC2: Pure single-agent search|
|     | (Scaling Test-Time Compute)|      |                           |             | scaling; lacks multi-agent dynamic|
| E6  | Park et al.                | 2023 | ACM UIST 2023             | EXCLUDED    | EC2: Qualitative 25-agent sandbox|
|     | (Generative Agents)        |      | (Art. 2)                  |             | lacking compute/token accounting |
| E7  | He et al.                  | 2025 | ACM TOSEM                 | EXCLUDED    | EC4: Secondary literature review |
|     | (LLM MAS for SE Survey)    |      | (Art. 15)                 |             | without primary benchmark data   |
| E8  | Xi et al.                  | 2025 | Frontiers of CS           | EXCLUDED    | EC4: Broad secondary survey paper|
|     | (Rise and Potential of LLM)|      | (Art. 120101)             |             | used solely for snowballing      |
| E9  | Mohammadi et al.           | 2025 | ACM Comput. Surv.         | EXCLUDED    | EC4: Secondary survey paper      |
|     | (Evaluation of LLM Agents) |      | (Art. 120)                |             | without empirical experiments    |
| E10 | Sanwal                     | 2025 | Minds and Machines        | EXCLUDED    | EC4: Conceptual philosophy essay |
|     | (Layered Autonomy)         |      | (Springer)                |             | without quantitative evaluation  |
+-----+----------------------------+------+---------------------------+-------------+----------------------------------+
```

$$\text{Final Included Synthesis Cohort:} \quad 25 - 10 = \mathbf{15 \text{ studies}}$$

---

## 7. Systematic Inventory of the 15 Included Studies (S01–S15)

The 15 included studies satisfy every inclusion criterion and form the core empirical evidence base:

```
+----+----------------------+------+-------------------------------+--------------------+------------------+-------------------+
| ID | Citation             | Year | Publication Venue & Status    | DOI / Identifier   | Benchmark Data   | Quality Score     |
+----+----------------------+------+-------------------------------+--------------------+------------------+-------------------+
| S01| Tran & Kiela         | 2026 | Preprint                      | arXiv:2604.02460   | MuSiQue, FRAMES  | 3.5/4.0 (9/9)     |
| S02| Gandhi et al.        | 2024 | ACM AIMLSystems '24 (Conf)    | 10.1145/3703412    | MLAgentBench     | 3.0/4.0 (7.5/9)   |
| S03| Wu et al. (AutoGen)  | 2024 | COLM 2024 (Conf)              | OpenReview:tEAF9LB | HumanEval, Math  | 3.0/4.0 (7/9)     |
| S04| Hong et al. (MetaGPT)| 2024 | ICLR 2024 (Conf)              | OpenReview:VtmBAGC | HumanEval, MBPP  | 3.0/4.0 (7.5/9)   |
| S05| Du et al. (Debate)   | 2024 | ICML 2024 (Conf)              | OpenReview:zj7YuTE | MMLU, GSM8K      | 3.5/4.0 (9/9)     |
| S06| Liang et al. (MAD)   | 2024 | EMNLP 2024 (Conf)             | 10.18653/emnlp.992 | Commonsense MT   | 3.0/4.0 (7.5/9)   |
| S07| Sun et al.           | 2025 | IEEE ICASSP 2025 (Conf)       | IEEE:10889448      | GSM8K, MATH      | 3.5/4.0 (8.5/9)   |
| S08| Gou & Liu            | 2026 | Preprint                      | arXiv:2606.01828   | GSM8K, SVAMP     | 3.5/4.0 (8.5/9)   |
| S09| Liu et al. (DyLAN)   | 2024 | COLM 2024 (Conf)              | OpenReview:XII0Wp1 | MMLU, MATH       | 3.5/4.0 (9/9)     |
| S10| Li et al.            | 2025 | ICLR 2025 (Conf)              | OpenReview:2025iclr| InterCode, GAIA  | 3.5/4.0 (8.5/9)   |
| S11| Zhang et al. (CoA)   | 2024 | NeurIPS 2024 (Conf)           | NeurIPS 2024 Proc. | BookSum, Narrative| 3.5/4.0 (9/9)    |
| S12| Gabauer              | 2026 | Applied Intelligence (Journal)| Art. 325 (Springer)| 30 SLR Studies   | 3.5/4.0 (8.5/9)   |
| S13| Gao et al.           | 2025 | Preprint                      | arXiv:2505.18286   | GSM8K, ARC-C     | 3.5/4.0 (8.5/9)   |
| S14| Tian et al.          | 2025 | Preprint                      | arXiv:2509.23537   | GPQA, IFEval     | 3.5/4.0 (8.5/9)   |
| S15| Li et al. (DarkForest)| 2026| Preprint                      | arXiv:2605.25188   | MMLU-Pro, FinQA  | 3.5/4.0 (9/9)     |
+----+----------------------+------+-------------------------------+--------------------+------------------+-------------------+
```

### Verification Against Section 3.6 Targets:
* **Included Study Target ($\ge 15$):** Exactly **15 studies**.
* **Review / Survey Requirement:** Satisfied by **S12 (Gabauer 2026)**.
* **Recency Requirement ($\ge 50\%$ 2022+):** **100% (15/15)** from 2024–2026.
* **Recent Horizon Requirement ($\ge 5$ from 2025+):** **8 studies** (53.3%).
* **Peer-Reviewed vs. Preprint Separation:**
  * Peer-Reviewed Conferences: **9 studies** (60.0%)
  * Peer-Reviewed Journals: **1 study** (6.7%)
  * Archival Preprints: **5 studies** (33.3%)
  * Total Peer-Reviewed: **10 / 15 (66.7%)**.

---

## 8. Summary of Reconciled Mathematical Invariants

Every stage of this literature review reconciles with absolute mathematical consistency:

$$\text{Total Retrieved:} \quad 9 + 12 + 13 + 7 + 17 = \mathbf{58} \ge 30$$
$$\text{Unique Screened:} \quad 58 - 17 = \mathbf{41} \ge 20$$
$$\text{Stage 1 Excluded:} \quad 6 + 5 + 3 + 2 = \mathbf{16}$$
$$\text{Full Texts Assessed:} \quad 41 - 16 = \mathbf{25}$$
$$\text{Stage 2 Excluded:} \quad 4 + 3 + 1 + 1 + 1 = \mathbf{10}$$
$$\text{Final Synthesized Cohort:} \quad 25 - 10 = \mathbf{15} \ge 15$$956795679567956795679567