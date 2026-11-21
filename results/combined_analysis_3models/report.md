# EqualCompute-Bench analysis report

Equivalence margin (TOST): +-0.05.  Unit of analysis: instance (trial-averaged).  
Best-vs-best deltas use cross-fitted selection (no winner's curse).

## Model: `Qwen3.8-27B-AWQ-INT4`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "1/4", "mean_COR_low_MAS": 0.6573, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [8000], "inferior_budgets": [1000, 4000], "inconclusive_budgets": [2000]} |
| H2_high_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [2000, 4000, 8000], "inferior_budgets": [1000], "inconclusive_budgets": []} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.061, "ci": [-0.0211, 0.1432], "p": 0.14545887362058896} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.3919, "p": 9.208242197807633e-15, "cell_spearman_rho": -0.4047} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.157 | [-0.266, -0.062] | 0.0336 | False | -0.180 |
| low | 2000 | +0.009 | [-0.036, +0.061] | 1 | False | -0.016 |
| low | 4000 | -0.053 | [-0.109, -0.007] | 0.374 | False | -0.041 |
| low | 8000 | -0.016 | [-0.064, +0.025] | 1 | False | -0.016 |
| med | 1000 | -0.162 | [-0.290, -0.043] | 0.129 | False | -0.160 |
| med | 2000 | -0.038 | [-0.110, +0.041] | 1 | False | -0.045 |
| med | 4000 | -0.089 | [-0.153, -0.034] | 0.0336 | False | -0.070 |
| med | 8000 | +0.018 | [-0.002, +0.040] | 0.691 | True | +0.010 |
| high | 1000 | -0.068 | [-0.130, -0.015] | 0.207 | False | -0.072 |
| high | 2000 | -0.017 | [-0.046, +0.011] | 1 | True | -0.020 |
| high | 4000 | -0.007 | [-0.021, +0.006] | 1 | True | -0.004 |
| high | 8000 | -0.014 | [-0.032, +0.004] | 0.925 | True | -0.012 |

## Model: `llama3.2:latest`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "2/4", "mean_COR_low_MAS": 0.6414, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [1000, 2000, 4000, 8000], "inconclusive_budgets": []} |
| H2_high_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [1000, 2000, 4000], "inconclusive_budgets": [8000]} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.061, "ci": [-0.0211, 0.1432], "p": 0.14545887362058896} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.3919, "p": 9.208242197807633e-15, "cell_spearman_rho": -0.4315} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.295 | [-0.430, -0.162] | 0.0006 | False | -0.314 |
| low | 2000 | -0.134 | [-0.234, -0.040] | 0.0358 | False | -0.134 |
| low | 4000 | -0.163 | [-0.253, -0.076] | 0.0039 | False | -0.136 |
| low | 8000 | +0.008 | [-0.087, +0.099] | 0.868 | False | -0.018 |
| med | 1000 | -0.143 | [-0.228, -0.062] | 0.0039 | False | -0.155 |
| med | 2000 | -0.178 | [-0.245, -0.108] | 0.0006 | False | -0.165 |
| med | 4000 | -0.170 | [-0.236, -0.107] | 0.0006 | False | -0.155 |
| med | 8000 | -0.138 | [-0.199, -0.078] | 0.0006 | False | -0.120 |
| high | 1000 | -0.155 | [-0.222, -0.090] | 0.0006 | False | -0.152 |
| high | 2000 | -0.379 | [-0.453, -0.302] | 0.0006 | False | -0.368 |
| high | 4000 | -0.084 | [-0.161, -0.007] | 0.136 | False | -0.076 |
| high | 8000 | -0.054 | [-0.137, +0.026] | 0.386 | False | -0.052 |

## Model: `qwen2.5-coder:7b-instruct-q4_K_M`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "1/4", "mean_COR_low_MAS": 0.705, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [2000, 4000, 8000], "inconclusive_budgets": [1000]} |
| H2_high_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [4000, 8000], "equivalent_budgets": [], "inferior_budgets": [2000], "inconclusive_budgets": [1000]} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.061, "ci": [-0.0211, 0.1432], "p": 0.14545887362058896} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.3919, "p": 9.208242197807633e-15, "cell_spearman_rho": -0.1458} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.330 | [-0.496, -0.168] | 0.002 | False | -0.364 |
| low | 2000 | +0.010 | [-0.048, +0.077] | 1 | False | +0.001 |
| low | 4000 | +0.003 | [-0.046, +0.058] | 1 | True | +0.008 |
| low | 8000 | -0.010 | [-0.081, +0.058] | 1 | False | -0.011 |
| med | 1000 | -0.020 | [-0.075, +0.033] | 1 | False | -0.020 |
| med | 2000 | -0.099 | [-0.160, -0.038] | 0.0212 | False | -0.105 |
| med | 4000 | -0.139 | [-0.182, -0.095] | 0.0006 | False | -0.125 |
| med | 8000 | -0.106 | [-0.148, -0.064] | 0.0006 | False | -0.090 |
| high | 1000 | -0.021 | [-0.093, +0.053] | 1 | False | -0.036 |
| high | 2000 | -0.152 | [-0.225, -0.083] | 0.00315 | False | -0.140 |
| high | 4000 | +0.068 | [+0.019, +0.115] | 0.0426 | False | +0.060 |
| high | 8000 | +0.075 | [+0.026, +0.124] | 0.0238 | False | +0.072 |

## Regressions (task-clustered SEs)

| model_spec                                           | term                                                   |    coef |   ci_lo |   ci_hi |      p |   n_obs |   n_clusters |
|:-----------------------------------------------------|:-------------------------------------------------------|--------:|--------:|--------:|-------:|--------:|-------------:|
| M1 decomposability x arch (tier FE)                  | multi                                                  | -0.3351 | -0.4002 | -0.27   | 0      |   10800 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D                                                |  0.061  | -0.0211 |  0.1432 | 0.1455 |   10800 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:lb                                               |  0.1118 |  0.0853 |  0.1384 | 0      |   10800 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D:lb                                             | -0.0147 | -0.0476 |  0.0182 | 0.3814 |   10800 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_debate]:D     |  0.1713 |  0.1258 |  0.2167 | 0      |   10800 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_hier]:D       |  0.0566 |  0.021  |  0.0922 | 0.0018 |   10800 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_seq]:D        |  0.1141 |  0.0796 |  0.1486 | 0      |   10800 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_bon]:D     |  0.0487 |  0.0122 |  0.0851 | 0.0089 |   10800 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_cot]:D     |  0.0582 |  0.0253 |  0.0912 | 0.0005 |   10800 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_reflect]:D |  0.1182 |  0.0803 |  0.1561 | 0      |   10800 |          150 |
| M3 COR -> score (MAS runs; tier+budget controls)     | cor                                                    |  0.3919 |  0.2928 |  0.4911 | 0      |    5400 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor                                                    |  0.0357 | -0.165  |  0.2364 | 0.7275 |    5400 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor:D                                                  |  0.701  |  0.4547 |  0.9473 | 0      |    5400 |          150 |

## Break-even budgets

| model                            | tier   | contrast   |   first_B_mas_better |   first_B_single_better |   zero_crossing_B |   delta_at_min_B |   delta_at_max_B |
|:---------------------------------|:-------|:-----------|---------------------:|------------------------:|------------------:|-----------------:|-----------------:|
| Qwen3.8-27B-AWQ-INT4             | high   | best_mas   |                  nan |                    1000 |            nan    |        -0.06848  |     -0.01384     |
| Qwen3.8-27B-AWQ-INT4             | high   | mas_debate |                  nan |                    1000 |            nan    |        -0.26864  |     -0.00504     |
| Qwen3.8-27B-AWQ-INT4             | high   | mas_hier   |                  nan |                    1000 |            nan    |        -0.9008   |     -0.01192     |
| Qwen3.8-27B-AWQ-INT4             | high   | mas_seq    |                  nan |                    1000 |           3964.01 |        -0.0692   |     -0.0036      |
| Qwen3.8-27B-AWQ-INT4             | low    | best_mas   |                  nan |                    1000 |           1927.03 |        -0.157042 |     -0.0157805   |
| Qwen3.8-27B-AWQ-INT4             | low    | mas_debate |                  nan |                    1000 |           7931.45 |        -0.163343 |      0.000572549 |
| Qwen3.8-27B-AWQ-INT4             | low    | mas_hier   |                  nan |                    1000 |            nan    |        -0.464807 |     -0.00482691  |
| Qwen3.8-27B-AWQ-INT4             | low    | mas_seq    |                  nan |                    1000 |            nan    |        -0.327979 |     -0.0245379   |
| Qwen3.8-27B-AWQ-INT4             | med    | best_mas   |                  nan |                    1000 |           7112.63 |        -0.162    |      0.0182      |
| Qwen3.8-27B-AWQ-INT4             | med    | mas_debate |                  nan |                    1000 |           6614.75 |        -0.1403   |      0.022       |
| Qwen3.8-27B-AWQ-INT4             | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.7958   |     -0.0099      |
| Qwen3.8-27B-AWQ-INT4             | med    | mas_seq    |                  nan |                    1000 |           7707.86 |        -0.1349   |      0.0049      |
| llama3.2:latest                  | high   | best_mas   |                  nan |                    1000 |            nan    |        -0.15488  |     -0.05448     |
| llama3.2:latest                  | high   | mas_debate |                  nan |                    1000 |            nan    |        -0.15264  |     -0.12744     |
| llama3.2:latest                  | high   | mas_hier   |                  nan |                    1000 |            nan    |        -0.53352  |     -0.0492      |
| llama3.2:latest                  | high   | mas_seq    |                  nan |                    1000 |            nan    |        -0.13984  |     -0.13712     |
| llama3.2:latest                  | low    | best_mas   |                  nan |                    1000 |           7748.69 |        -0.294634 |      0.0078858   |
| llama3.2:latest                  | low    | mas_debate |                  nan |                    1000 |            nan    |        -0.304318 |     -0.145806    |
| llama3.2:latest                  | low    | mas_hier   |                  nan |                    1000 |           7538.61 |        -0.393723 |      0.0113956   |
| llama3.2:latest                  | low    | mas_seq    |                  nan |                    1000 |            nan    |        -0.262176 |     -0.102979    |
| llama3.2:latest                  | med    | best_mas   |                  nan |                    1000 |            nan    |        -0.143    |     -0.1379      |
| llama3.2:latest                  | med    | mas_debate |                  nan |                    1000 |            nan    |        -0.2042   |     -0.1154      |
| llama3.2:latest                  | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.6979   |     -0.1041      |
| llama3.2:latest                  | med    | mas_seq    |                  nan |                    1000 |            nan    |        -0.1461   |     -0.141       |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | best_mas   |                 4000 |                    2000 |           3227.05 |        -0.02088  |      0.07528     |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_debate |                 8000 |                    2000 |           4574.55 |        -0.01992  |      0.05064     |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_hier   |                 4000 |                    1000 |           3329.78 |        -0.6992   |      0.0868      |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_seq    |                  nan |                    1000 |           3681.8  |        -0.11568  |      0.02976     |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | best_mas   |                  nan |                    1000 |           1960.57 |        -0.330258 |     -0.010186    |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_debate |                  nan |                    1000 |            nan    |        -0.333018 |     -0.00479156  |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_hier   |                  nan |                    1000 |            nan    |        -0.59387  |     -0.0450154   |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_seq    |                  nan |                    1000 |           1957.77 |        -0.521425 |      0.0227779   |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | best_mas   |                  nan |                    2000 |            nan    |        -0.0205   |     -0.1057      |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_debate |                  nan |                    2000 |            nan    |        -0.0054   |     -0.0806      |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.7819   |     -0.095       |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_seq    |                  nan |                    2000 |            nan    |        -0.0105   |     -0.1265      |

## COR vs accuracy (cell-level Spearman, MAS cells)

| model                            | tier   |   n_cells |   spearman_rho |      p |   mean_cor |
|:---------------------------------|:-------|----------:|---------------:|-------:|-----------:|
| Qwen3.8-27B-AWQ-INT4             | ALL    |        36 |        -0.4047 | 0.0143 |     0.6082 |
| Qwen3.8-27B-AWQ-INT4             | low    |        12 |        -0.8161 | 0.0012 |     0.6573 |
| Qwen3.8-27B-AWQ-INT4             | med    |        12 |        -0.2657 | 0.4038 |     0.5801 |
| Qwen3.8-27B-AWQ-INT4             | high   |        12 |        -0.3193 | 0.3117 |     0.5872 |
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
| high   | single_cot     |        0.997 |         0     |               0     |         0.369 |
| high   | single_reflect |        0.993 |         0     |               0     |         0.517 |
| high   | single_bon     |        1     |         0     |               0     |         0.753 |
| high   | mas_seq        |        0.963 |         0     |               0.35  |         0.653 |
| high   | mas_hier       |        0.747 |         0.25  |               0.24  |         0.539 |
| high   | mas_debate     |        0.958 |         0     |               0.505 |         0.787 |
| low    | single_cot     |        1     |         0     |               0     |         0.184 |
| low    | single_reflect |        1     |         0     |               0     |         0.356 |
| low    | single_bon     |        0.998 |         0     |               0     |         0.407 |
| low    | mas_seq        |        1     |         0     |               0.133 |         0.471 |
| low    | mas_hier       |        0.952 |         0.048 |               0.04  |         0.546 |
| low    | mas_debate     |        1     |         0     |               0.34  |         0.656 |
| med    | single_cot     |        0.978 |         0     |               0.015 |         0.368 |
| med    | single_reflect |        0.978 |         0     |               0.015 |         0.508 |
| med    | single_bon     |        0.98  |         0     |               0.015 |         0.692 |
| med    | mas_seq        |        0.953 |         0     |               0.36  |         0.65  |
| med    | mas_hier       |        0.728 |         0.247 |               0.235 |         0.613 |
| med    | mas_debate     |        0.955 |         0     |               0.555 |         0.771 |

Errored rows excluded: 0 (re-run the same `eqbench run` command to retry them).
