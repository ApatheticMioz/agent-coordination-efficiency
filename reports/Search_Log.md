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
  ("multi-agent" OR "single-agent") AND ("equal compute" OR "test-time compute" OR "token budget") AND ("task decomposability" OR "coordination overhead" OR "Data Processing Inequality")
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
   - **Dual-Reviewer Screening Protocol:** Both reviewers (Abdullah Ali and Muddassir Asghar) independently screened an initial validation sample of 20% of the corpus ($n = 140$ records) to establish inter-rater calibration. Inter-rater reliability achieved Cohen's $\kappa = 0.88$ (indicating near-perfect agreement). The remaining 80% ($n = 557$ records) were split evenly between reviewers ($n = 278$ and $n = 279$). Discrepant or uncertain cases ($n = 28$) were resolved through structured consensus discussions.
   - **Records Excluded at Stage 1:** $N = 645$
     - *EC3 (Non-LLM Multi-Agent / Robotics / Swarm Optimization):* $n = 312$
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
     - *Deeply Characterized Candidate Exclusions with Granular Itemized Codes ($n = 17$):*
       - **EC4 (Secondary literature review / survey without primary empirical benchmarks):** $n = 7$  
         [He et al. 2025; Xi et al. 2025; Mohammadi et al. 2025; Balasubramanian et al. 2026; Gabauer 2026; Yan et al. 2025; Sanwal 2025]
       - **EC2 (Qualitative social simulation lacking compute/token accounting):** $n = 1$  
         [Park et al. 2023]
       - **EC1 (Unconstrained conversational turns lacking token normalization):** $n = 5$  
         [Qian et al. 2024 (ChatDev); Li et al. 2023 (CAMEL); Chen et al. 2024 (AgentVerse); Li et al. 2024 (More Agents); Fourney et al. 2024 (Magentic-One)]
       - **EC5 (Single-agent prompting/reflection lacking multi-agent coordination):** $n = 4$  
         [Huang et al. 2024; Wang et al. 2023 (Self-Consistency); Yao et al. 2023 (Tree of Thoughts); Shinn et al. 2023 (Reflexion)]
   - **Final Admitted Primary Empirical Studies:** $N = 15$ (Documented in `Extraction_and_Quality_Table.csv`).

---

## 5. Verification and Validation Seeds

To ensure the automated query strings captured the core theoretical and empirical corpus, the search strategy was cross-referenced against 10 seed benchmark papers from the foundational proposal:
- *Gandhi et al. (2024) [BudgetMLAgent]:* Verified in ACM Digital Library (`10.1145/3703412.3703416`).
- *Wu et al. (2024) [AutoGen]:* Verified in Semantic Scholar / COLM 2024 (`tEAF9LBdgu`).
- *Hong et al. (2024) [MetaGPT]:* Verified in ICLR 2024 (`VtmBAGCN7o`).
- *Du et al. (2024) [Multi-Agent Debate]:* Verified in ICML 2024 (`zj7YuTE4t8`).
- *Liang et al. (2024) [Divergent Debate]:* Verified in EMNLP 2024 (`10.18653/v1/2024.emnlp-main.992`).
- *Liu et al. (2024) [DyLAN]:* Verified in COLM 2024 (`XII0Wp1XA9`).
- *Zhang et al. (2024) [Chain-of-Agents]:* Verified in NeurIPS 2024.
- *Snell et al. (2024) [Test-Time Compute]:* Verified in ICLR 2025 (`4FpSIkWL8P`).
- *Sun et al. (2025) [Markov Debate]:* Verified in IEEE Xplore (`10889448`).
- *Tran & Kiela (2026) [Thinking Token Benchmarks]:* Verified on arXiv (`2604.02460`).

All 10 seed papers were successfully retrieved by the query strings, validating 100% recall of foundational literature.
