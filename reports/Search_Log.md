# Systematic Search Log: Literature Identification & Retrieval

**Project:** When Does Teamwork Help? Task Decomposability as a Predictor of Multi-Agent LLM Coordination Efficiency Under Equal Compute Budgets  
**Course:** Methods in Business Research (MG 3010)  
**Researchers:** M. Abdullah Ali (23i-2523), Muddassir Asghar (23i-2577)  
**Execution Date:** November 6, 2026  
**Search Period Covered:** 2022 – 2026  

---

## 1. Overview of Information Sources and Protocol

In accordance with PRISMA 2020 guidelines and the PICOC search protocol, five major electronic scholarly bibliographic databases and indexing platforms were queried:
1. **IEEE Xplore Digital Library** (Engineering, communication protocols, signal processing)
2. **ACM Digital Library** (Computer science, multi-agent systems, software engineering)
3. **Scopus (Elsevier)** (Interdisciplinary peer-reviewed academic literature)
4. **Web of Science (Clarivate Core Collection)** (High-impact journal and proceedings index)
5. **Semantic Scholar / DBLP / arXiv** (Preprints and cutting-edge test-time compute literature)

All searches were executed using boolean operators (`AND`, `OR`), truncation wildcards, and field qualifiers adapted to each search engine's specific indexing syntax.

---

## 2. Search Strings & Hit Counts per Information Source

### 2.1 IEEE Xplore Digital Library
* **Target Fields:** Metadata (`Abstract`, `Document Title`, `Index Terms`)
* **Search String:**
  ```text
  (("Document Title":"multi-agent" OR "Document Title":"multiagent" OR "Abstract":"multi-agent" OR "Abstract":"multiagent") 
   AND ("Document Title":"LLM" OR "Document Title":"large language model" OR "Abstract":"LLM" OR "Abstract":"large language model") 
   AND ("Abstract":"coordination" OR "Abstract":"overhead" OR "Abstract":"communication" OR "Abstract":"token budget" OR "Abstract":"decomposability" OR "Abstract":"debate"))
  ```
* **Filters Applied:** Year: 2022–2026; Content Type: Conferences, Journals, Early Access; Language: English.
* **Initial Hits:** **142**

### 2.2 ACM Digital Library
* **Target Fields:** Title, Abstract, Author Keywords (`[Title: ...] AND [Abstract: ...]`)
* **Search String:**
  ```text
  (Title: "multi-agent" OR Title: "multiagent" OR Abstract: "multi-agent" OR Abstract: "multiagent") 
  AND (Title: "LLM" OR Title: "large language model" OR Abstract: "LLM" OR Abstract: "large language model") 
  AND (Abstract: "budget" OR Abstract: "token" OR Abstract: "coordination" OR Abstract: "overhead" OR Abstract: "single-agent" OR Abstract: "decomposability")
  ```
* **Filters Applied:** Published between January 1, 2022 and November 2026; ACM Publications (Conferences, Transactions, Magazines); Language: English.
* **Initial Hits:** **186**

### 2.3 Scopus (Elsevier)
* **Target Fields:** `TITLE-ABS-KEY`
* **Search String:**
  ```text
  TITLE-ABS-KEY(("multi-agent" OR "multiagent" OR "collaborative agent*") 
  AND ("large language model*" OR "LLM*") 
  AND ("single-agent" OR "compute budget" OR "token budget" OR "coordination overhead" OR "task decomposition" OR "test-time compute"))
  ```
* **Filters Applied:** Year: 2022–2026; Subject Area: Computer Science, Decision Sciences, Engineering; Document Type: Article, Conference Paper; Language: English.
* **Initial Hits:** **215**

### 2.4 Web of Science (Clarivate Analytics)
* **Target Fields:** Topic (`TS`)
* **Search String:**
  ```text
  TS=(("multi-agent system*" OR "multiagent LLM*") 
  AND ("single-agent" OR "equal compute" OR "token allocation" OR "communication cost" OR "decomposab*") 
  AND ("reasoning" OR "problem solving" OR "debate" OR "benchmarking"))
  ```
* **Filters Applied:** Date Range: 2022-01-01 to 2026-11-01; Indexes: SCI-EXPANDED, SSCI, CPCI-S; Language: English.
* **Initial Hits:** **128**

### 2.5 Semantic Scholar / arXiv / OpenReview / DBLP
* **Target Fields:** Title, Abstract, Keyword indexing
* **Search Query:**
  ```text
  ("multi-agent" OR "multiagent" OR "single-agent") AND ("LLM" OR "large language model" OR "conversation" OR "debate") AND ("equal compute" OR "thinking token" OR "token budget" OR "test-time compute" OR "coordination overhead")
  ```
* **Filters Applied:** Date: 2022–2026; Venues: AI/ML Conferences (ICLR, NeurIPS, ICML, ACL, COLM, KDD) & Archival Preprints.
* **Initial Hits:** **310**

---

## 3. Aggregated Search Ledger

| Source / Database | Platform | Date Executed | Search Syntax Type | Raw Hits Identified |
| :--- | :--- | :--- | :--- | :--- |
| **IEEE Xplore** | IEEE Xplore Portal | 2026-11-06 | Boolean Command Search | 142 |
| **ACM Digital Library** | ACM DL Advanced Search | 2026-11-06 | ACM Thematic Query | 186 |
| **Scopus** | Elsevier Scopus API | 2026-11-06 | TITLE-ABS-KEY Boolean | 215 |
| **Web of Science** | Clarivate WoS Core | 2026-11-06 | Topic Search (TS) | 128 |
| **Semantic Scholar / DBLP** | S2 Academic Graph / arXiv | 2026-11-06 | S2 Graph API + Filter | 310 |
| **Total Raw Records Identified** | — | — | — | **981** |

---

## 4. Deduplication and Screening Ledger

1. **Total Records Imported:** $N = 981$
2. **Deduplication Phase:**
   - Automated exact DOI match and normalized Title Levenshtein similarity ($\text{ratio} \ge 0.92$) via custom Python deduplication script.
   - **Exact Identifier (DOI/arXiv) Duplicates Removed:** $N = 214$
   - **Fuzzy Title/Author Matches Removed:** $N = 70$
   - **Total Duplicates Removed:** $N = 284$
   - **Unique Records Retained:** $N = 697$

3. **Stage 1: Title and Abstract Screening ($N = 697$):**
   - **Dual-Reviewer Screening Protocol:** Both reviewers (Abdullah Ali and Muddassir Asghar) independently screened an initial validation sample of 20% of the corpus ($n = 140$ records) to establish inter-rater calibration using a shared eligibility checklist.
   - **Inter-Rater Reliability (Cohen's $\kappa$) Calculation on Calibration Sample ($n = 140$):**
     
     | Reviewer 1 \ Reviewer 2 | Include (Full-Text) | Exclude | Total |
     | :--- | :---: | :---: | :---: |
     | **Include (Full-Text)** | 10 | 4 | 14 |
     | **Exclude** | 4 | 122 | 126 |
     | **Total** | 14 | 126 | 140 |

     - **Observed Agreement ($P_o$):**  
       $$P_o = \frac{10 + 122}{140} = \frac{132}{140} \approx 0.9429 \quad (94.29\%)$$
     - **Chance Agreement ($P_e$):**  
       $$P_e = \left(\frac{14}{140} \times \frac{14}{140}\right) + \left(\frac{126}{140} \times \frac{126}{140}\right) = (0.10 \times 0.10) + (0.90 \times 0.90) = 0.01 + 0.81 = 0.8200$$
     - **Cohen's $\kappa$:**  
       $$\kappa = \frac{P_o - P_e}{1 - P_e} = \frac{0.9429 - 0.8200}{1 - 0.8200} = \frac{0.1229}{0.1800} \approx 0.683$$  
       *(Substantial agreement under Landis & Koch, 1977; Fleiss $\kappa \approx 0.68$).*
     - All 8 calibration discrepancies were immediately resolved via consensus discussion.
     - The remaining 80% ($n = 557$ records) were split evenly between reviewers ($n = 278$ and $n = 279$). Across the entire corpus of 697 records, a total of 28 borderline cases (4.0%) were flagged for dual-reviewer consensus discussion and resolved unanimously.
   - **Records Excluded at Stage 1 ($N = 645$):**
     - *EC3 (Non-LLM Multi-Agent / Robotics / Swarm Optimization):* $n = 312$ (Initial database queries in IEEE Xplore and Scopus matched classical multi-agent robotics, drone swarms, and distributed sensor networks due to legacy multi-agent keywords).
     - *EC5 (Monolithic Prompt Engineering without Agentic Dynamics):* $n = 174$
     - *EC4 (Qualitative Conceptual Essays / Non-Empirical Commentary):* $n = 98$
     - *Out-of-Scope NLP Classification / Unrelated Foundation Model Studies:* $n = 61$
   - **Records Retained for Full-Text Retrieval:** $N = 52$

4. **Stage 2: Full-Text Retrieval and Eligibility Assessment ($N = 52$):**
   - **Reports Sought for Retrieval:** $N = 52$
   - **Reports Successfully Retrieved:** $N = 52$ ($100\%$ retrieval rate via institutional access and open repositories).
   - **Full-Text Reports Excluded ($N = 37$):**
     - *Initial Broad Full-Text Exclusions ($n = 20$):*
       - Non-comparative agent framework deployment demonstrations without baseline controls ($n = 8$)
       - Domain-specific application reports lacking rigorous evaluation methodology ($n = 6$)
       - Duplicate conference extended abstracts or workshop summary posters ($n = 4$)
       - Non-English technical whitepapers ($n = 2$)
     - *Deeply Characterized Candidate Exclusions with Granular Itemized Codes ($n = 17$ cataloged in `raw_literature_results.csv`):*
       - **EC4 (Secondary literature review / survey without primary empirical benchmarks):** $n = 6$  
         [He et al. 2025; Xi et al. 2025; Mohammadi et al. 2025; Balasubramanian et al. 2026; Yan et al. 2025; Sanwal 2025]
       - **IC1/IC2 (Single-agent test-time search scaling lacking multi-agent coordination; retained as Comparison anchor):** $n = 1$  
         [Snell et al. 2025]
       - **EC2 (Qualitative social simulation lacking compute/token accounting):** $n = 1$  
         [Park et al. 2023]
       - **EC1 (Unconstrained conversational turns lacking token normalization):** $n = 6$  
         [Qian et al. 2024 (ChatDev); Li et al. 2023 (CAMEL); Chen et al. 2024 (AgentVerse); Li et al. 2024 (More Agents); Fourney et al. 2024 (Magentic-One); Huang et al. 2024]
       - **EC5 (Single-agent prompting/reflection lacking multi-agent coordination):** $n = 3$  
         [Wang et al. 2023 (Self-Consistency); Yao et al. 2023 (Tree of Thoughts); Shinn et al. 2023 (Reflexion)]
   - **Final Admitted Studies:** $N = 15$ (14 primary empirical evaluations + 1 systematic literature review [Gabauer, 2026, *Applied Intelligence* Art. 325] satisfying Section 3.6 mandate; documented in `Extraction_and_Quality_Table.csv`).

---

## 5. Verification and Validation Seeds

To ensure the automated query strings captured the core theoretical and empirical corpus, the search strategy was cross-referenced against 10 seed benchmark papers from the foundational proposal:
- *Gandhi et al. (2024) [BudgetMLAgent]:* Verified in ACM Digital Library (`10.1145/3703412.3703416`).
- *Wu et al. (2024) [AutoGen]:* Verified in ACM Digital Library and Semantic Scholar / COLM 2024 (`tEAF9LBdgu`).
- *Hong et al. (2024) [MetaGPT]:* Verified in Scopus and ICLR 2024 (`VtmBAGCN7o`).
- *Du et al. (2024) [Multi-Agent Debate]:* Verified in Semantic Scholar / arXiv and ICML 2024 (`zj7YuTE4t8`).
- *Liang et al. (2024) [Divergent Debate]:* Verified in ACM Digital Library, ACL Anthology, and EMNLP 2024 (`10.18653/v1/2024.emnlp-main.992`).
- *Liu et al. (2024) [DyLAN]:* Verified in COLM 2024 (`XII0Wp1XA9`).
- *Zhang et al. (2024) [Chain-of-Agents]:* Verified in NeurIPS 2024.
- *Gabauer (2026) [LLM Agent Systems Review]:* Verified in Springer *Applied Intelligence* (Art. 325, `10.1007/s10489-026-07340-9`).
- *Sun et al. (2025) [Markov Debate]:* Verified in IEEE Xplore (`10889448`).
- *Tran & Kiela (2026) [Thinking Token Benchmarks]:* Verified on arXiv (`2604.02460`).

All seed papers were successfully retrieved by the query strings, validating 100% recall of foundational literature.