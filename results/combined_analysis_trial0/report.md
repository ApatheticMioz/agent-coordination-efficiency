# EqualCompute-Bench analysis report

Equivalence margin (TOST): +-0.05.  Unit of analysis: instance (trial-averaged).  
Best-vs-best deltas use cross-fitted selection (no winner's curse).

## Model: `llama3.2:latest`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "2/4", "mean_COR_low_MAS": 0.6414, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [1000, 2000, 4000, 8000], "inconclusive_budgets": []} |
| H2_high_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [1000, 2000, 4000], "inconclusive_budgets": [8000]} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.0911, "ci": [-0.0048, 0.187], "p": 0.0625879698381891} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.2781, "p": 4.321563314939703e-06, "cell_spearman_rho": -0.4315} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.304 | [-0.434, -0.178] | 0.0006 | False | -0.314 |
| low | 2000 | -0.133 | [-0.234, -0.034] | 0.0476 | False | -0.134 |
| low | 4000 | -0.146 | [-0.237, -0.060] | 0.0147 | False | -0.136 |
| low | 8000 | +0.016 | [-0.074, +0.107] | 0.73 | False | -0.018 |
| med | 1000 | -0.142 | [-0.230, -0.063] | 0.0084 | False | -0.155 |
| med | 2000 | -0.172 | [-0.247, -0.102] | 0.0006 | False | -0.165 |
| med | 4000 | -0.166 | [-0.232, -0.104] | 0.0006 | False | -0.155 |
| med | 8000 | -0.138 | [-0.196, -0.080] | 0.0006 | False | -0.120 |
| high | 1000 | -0.156 | [-0.224, -0.091] | 0.0006 | False | -0.152 |
| high | 2000 | -0.376 | [-0.450, -0.300] | 0.0006 | False | -0.368 |
| high | 4000 | -0.089 | [-0.166, -0.011] | 0.0907 | False | -0.076 |
| high | 8000 | -0.055 | [-0.135, +0.028] | 0.382 | False | -0.052 |

## Model: `qwen2.5-coder:7b-instruct-q4_K_M`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "1/4", "mean_COR_low_MAS": 0.705, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [2000, 4000, 8000], "inconclusive_budgets": [1000]} |
| H2_high_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [4000, 8000], "equivalent_budgets": [], "inferior_budgets": [2000], "inconclusive_budgets": [1000]} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.0911, "ci": [-0.0048, 0.187], "p": 0.0625879698381891} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.2781, "p": 4.321563314939703e-06, "cell_spearman_rho": -0.1458} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.332 | [-0.498, -0.171] | 0.0009 | False | -0.364 |
| low | 2000 | +0.012 | [-0.038, +0.074] | 1 | False | +0.001 |
| low | 4000 | +0.006 | [-0.046, +0.065] | 1 | False | +0.008 |
| low | 8000 | -0.014 | [-0.082, +0.049] | 1 | False | -0.011 |
| med | 1000 | -0.019 | [-0.075, +0.034] | 1 | False | -0.020 |
| med | 2000 | -0.099 | [-0.162, -0.038] | 0.0224 | False | -0.105 |
| med | 4000 | -0.144 | [-0.188, -0.101] | 0.0006 | False | -0.125 |
| med | 8000 | -0.100 | [-0.141, -0.059] | 0.0006 | False | -0.090 |
| high | 1000 | -0.021 | [-0.093, +0.053] | 1 | False | -0.036 |
| high | 2000 | -0.158 | [-0.229, -0.089] | 0.0006 | False | -0.140 |
| high | 4000 | +0.067 | [+0.021, +0.113] | 0.0522 | False | +0.060 |
| high | 8000 | +0.076 | [+0.028, +0.124] | 0.0252 | False | +0.072 |

## Regressions (task-clustered SEs)

| model_spec                                           | term                                                   |    coef |   ci_lo |   ci_hi |      p |   n_obs |   n_clusters |
|:-----------------------------------------------------|:-------------------------------------------------------|--------:|--------:|--------:|-------:|--------:|-------------:|
| M1 decomposability x arch (tier FE)                  | multi                                                  | -0.3521 | -0.4258 | -0.2784 | 0      |    7200 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D                                                |  0.0911 | -0.0048 |  0.187  | 0.0626 |    7200 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:lb                                               |  0.1145 |  0.0839 |  0.1452 | 0      |    7200 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D:lb                                             | -0.0282 | -0.0669 |  0.0106 | 0.1547 |    7200 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_debate]:D     |  0.1413 |  0.0843 |  0.1983 | 0      |    7200 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_hier]:D       |  0.0293 | -0.0178 |  0.0764 | 0.2231 |    7200 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_seq]:D        |  0.0701 |  0.0266 |  0.1137 | 0.0016 |    7200 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_bon]:D     | -0.0139 | -0.0628 |  0.035  | 0.5777 |    7200 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_cot]:D     |  0.0133 | -0.0311 |  0.0578 | 0.5564 |    7200 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_reflect]:D |  0.0947 |  0.0412 |  0.1483 | 0.0005 |    7200 |          150 |
| M3 COR -> score (MAS runs; tier+budget controls)     | cor                                                    |  0.2781 |  0.1595 |  0.3967 | 0      |    3600 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor                                                    | -0.048  | -0.2876 |  0.1915 | 0.6943 |    3600 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor:D                                                  |  0.6733 |  0.3797 |  0.967  | 0      |    3600 |          150 |

## Break-even budgets

| model                            | tier   | contrast   |   first_B_mas_better |   first_B_single_better |   zero_crossing_B |   delta_at_min_B |   delta_at_max_B |
|:---------------------------------|:-------|:-----------|---------------------:|------------------------:|------------------:|-----------------:|-----------------:|
| llama3.2:latest                  | high   | best_mas   |                  nan |                    1000 |            nan    |        -0.15592  |      -0.0552     |
| llama3.2:latest                  | high   | mas_debate |                  nan |                    1000 |            nan    |        -0.15528  |      -0.13328    |
| llama3.2:latest                  | high   | mas_hier   |                  nan |                    1000 |            nan    |        -0.5296   |      -0.04184    |
| llama3.2:latest                  | high   | mas_seq    |                  nan |                    1000 |            nan    |        -0.13736  |      -0.13712    |
| llama3.2:latest                  | low    | best_mas   |                  nan |                    1000 |           7457.88 |        -0.303747 |       0.0164521  |
| llama3.2:latest                  | low    | mas_debate |                  nan |                    1000 |            nan    |        -0.31545  |      -0.140257   |
| llama3.2:latest                  | low    | mas_hier   |                  nan |                    1000 |           7337.55 |        -0.408053 |       0.0160538  |
| llama3.2:latest                  | low    | mas_seq    |                  nan |                    1000 |            nan    |        -0.264204 |      -0.0993512  |
| llama3.2:latest                  | med    | best_mas   |                  nan |                    1000 |            nan    |        -0.1422   |      -0.1378     |
| llama3.2:latest                  | med    | mas_debate |                  nan |                    1000 |            nan    |        -0.1989   |      -0.1148     |
| llama3.2:latest                  | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.7037   |      -0.1067     |
| llama3.2:latest                  | med    | mas_seq    |                  nan |                    1000 |            nan    |        -0.1464   |      -0.1429     |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | best_mas   |                 4000 |                    2000 |           3250.45 |        -0.0212   |       0.07568    |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_debate |                 8000 |                    2000 |           4441.66 |        -0.0192   |       0.04944    |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_hier   |                 4000 |                    1000 |           3293.93 |        -0.69904  |       0.08632    |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_seq    |                  nan |                    1000 |           3725.68 |        -0.11504  |       0.02488    |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | best_mas   |                  nan |                    1000 |           1951.29 |        -0.331598 |      -0.0143151  |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_debate |                  nan |                    1000 |            nan    |        -0.327021 |      -0.00803156 |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_hier   |                  nan |                    1000 |            nan    |        -0.594629 |      -0.0406154  |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_seq    |                  nan |                    1000 |           1959.94 |        -0.525261 |       0.0185979  |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | best_mas   |                  nan |                    2000 |            nan    |        -0.0188   |      -0.0998     |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_debate |                  nan |                    2000 |            nan    |        -0.0073   |      -0.0827     |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.78     |      -0.0956     |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_seq    |                  nan |                    2000 |            nan    |        -0.0133   |      -0.1264     |

## COR vs accuracy (cell-level Spearman, MAS cells)

| model                            | tier   |   n_cells |   spearman_rho |      p |   mean_cor |
|:---------------------------------|:-------|----------:|---------------:|-------:|-----------:|
| llama3.2:latest                  | ALL    |        36 |        -0.4315 | 0.0086 |     0.6329 |
| llama3.2:latest                  | low    |        12 |        -0.7972 | 0.0019 |     0.6414 |
| llama3.2:latest                  | med    |        12 |        -0.3351 | 0.287  |     0.6344 |
| llama3.2:latest                  | high   |        12 |        -0.2797 | 0.3786 |     0.6229 |
| qwen2.5-coder:7b-instruct-q4_K_M | ALL    |        36 |        -0.1458 | 0.3963 |     0.6782 |
| qwen2.5-coder:7b-instruct-q4_K_M | low    |        12 |        -0.7461 | 0.0053 |     0.705  |
| qwen2.5-coder:7b-instruct-q4_K_M | med    |        12 |        -0.0141 | 0.9654 |     0.6782 |
| qwen2.5-coder:7b-instruct-q4_K_M | high   |        12 |        -0.0979 | 0.7621 |     0.6514 |

## Data quality

| tier   | topology       |   parse_rate |   starve_rate |   prompt_trunc_rate |   utilization |
|:-------|:---------------|-------------:|--------------:|--------------------:|--------------:|
| high   | single_cot     |        0.995 |         0     |               0     |         0.323 |
| high   | single_reflect |        0.992 |         0     |               0     |         0.467 |
| high   | single_bon     |        1     |         0     |               0     |         0.689 |
| high   | mas_seq        |        0.975 |         0     |               0.352 |         0.632 |
| high   | mas_hier       |        0.745 |         0.25  |               0.24  |         0.52  |
| high   | mas_debate     |        0.978 |         0     |               0.505 |         0.776 |
| low    | single_cot     |        1     |         0     |               0     |         0.167 |
| low    | single_reflect |        1     |         0     |               0     |         0.347 |
| low    | single_bon     |        1     |         0     |               0     |         0.367 |
| low    | mas_seq        |        1     |         0     |               0.132 |         0.463 |
| low    | mas_hier       |        0.97  |         0.03  |               0.04  |         0.553 |
| low    | mas_debate     |        1     |         0     |               0.34  |         0.643 |
| med    | single_cot     |        1     |         0     |               0.015 |         0.305 |
| med    | single_reflect |        1     |         0     |               0.015 |         0.441 |
| med    | single_bon     |        1     |         0     |               0.015 |         0.592 |
| med    | mas_seq        |        1     |         0     |               0.36  |         0.612 |
| med    | mas_hier       |        0.748 |         0.245 |               0.235 |         0.571 |
| med    | mas_debate     |        1     |         0     |               0.555 |         0.745 |

Errored rows excluded: 0 (re-run the same `eqbench run` command to retry them).
