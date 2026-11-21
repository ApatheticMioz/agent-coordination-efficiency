# When Does Teamwork Help? Task Decomposability and Two-Boundary Model-Capability Gating of Multi-Agent LLM Coordination Under Equal Compute Budgets

**Authors:** Muddassir Asghar (`23i-2577`) and M. Abdullah Ali (`23i-2523`)  
**Affiliation:** Department of Artificial Intelligence & Data Science, School of Computing, National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad, Pakistan  
**Course:** Methods in Business Research (`MG 3010`), Fall 2026 — Dr. Qurat Ul Ain, Ms. Zonera Anjum, Ms. Maryam Sana  

---

## Folder Inventory

- `main.tex` — Complete IEEEtran conference manuscript (`\documentclass[conference]{IEEEtran}`).
- `references.bib` — BibTeX bibliography containing all 32 cited studies and benchmarks (`[1]`–`[32]`).
- `main.pdf` — Compiled 12-page IEEE conference paper covering all three model scales (`Llama3.2-3B`, `Qwen2.5-Coder-7B`, `Qwen3.8-27B-AWQ`; `10,800` Trial-0 paired runs + `620` Trial-1 stability runs = `11,420` total zero-error executions).
- `reproduce_paper_assets.py` — Standalone Python script reading raw `EqualCompute-Bench` JSONL logs (`results/llama3.2_eqbench/run_trial0.jsonl`, `results/qwen2.5-coder_eqbench/run.jsonl`, `results/qwen3.8-27b_eqbench/run.jsonl`, `results/llama3.2_eqbench/run.jsonl`, and `results/combined_analysis_3models/tables/*`) to regenerate every table, regression (`M1`–`M5`), robustness check (`R1`–`R5`), semantic drift table, enterprise case study, and figure.
- `make_fig5_heatmap.py` — Standalone generator for Fig. 5 (cross-fitted MAS-vs-best-single heatmaps). Reads `results/combined_analysis_3models/tables/crossfit.csv`, validates all 144 cells, and writes `figures/fig5_heatmap_deltas.{pdf,png}` (400 DPI). Called automatically by `reproduce_paper_assets.py`; run alone with `python3 "reports/final paper/make_fig5_heatmap.py"`.
- `requirements.txt` — Python package dependencies (`numpy`, `pandas`, `scipy`, `statsmodels`, `matplotlib`).
- `data/` — Machine-readable CSV/JSON exports:
  - `paper_numbers.json`
  - `tables_summary.csv` (216 cells across 3B/7B/27B)
  - `tables_crossfit.csv` (cross-fitted deltas & TOST equivalence)
  - `tables_regressions.csv` (`M1`–`M4` across 3B, 7B, 27B, and Pooled-3M)
  - `tables_robustness.csv` (`R1`–`R3`, rank-full 3-scale `M5`, and `M5` sensitivity under the starvation filter and with B=1k dropped)
  - `paper_numbers.json` also stores the non-starved cell-level Spearman ρ(COR, accuracy) per model and tier
  - `tables_low_split.csv` (GSM8K vs. HotpotQA disaggregation)
  - `tables_drift.csv` (empirical semantic compression drift & fallback rates)
  - `tables_trial_sensitivity.csv` (Llama-3B Trial-0 vs. Trial-1 stability)
  - `tables_case_study.csv` (150-task enterprise workload policies across 3B/7B/27B)
- `figures/` — Vector `.pdf` and 400 DPI `.png` plots for all 8 figures (`fig1_conceptual_model` through `fig8_case_study`).

---

## Reproducing All Numbers, CSVs, JSON, and Figures

From the repository root (`/home/muddassir/fast/br/agent-coordination-efficiency`):

```bash
pip install -r "reports/final paper/requirements.txt"
python3 "reports/final paper/reproduce_paper_assets.py"
```

---

## Compiling the LaTeX Manuscript to PDF

From inside `reports/final paper/`:

```bash
cd "reports/final paper"
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

Requirements: `IEEEtran.cls`, `IEEEtran.bst`, `cite`, `amsmath`, `amssymb`, `amsfonts`, `graphicx`, `booktabs`, `array`, `xcolor`, `url`, `hyperref`.
