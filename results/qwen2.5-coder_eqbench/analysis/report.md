# EqualCompute-Bench analysis report

Equivalence margin (TOST): +-0.05.  Unit of analysis: instance (trial-averaged).  
Best-vs-best deltas use cross-fitted selection (no winner's curse).

## Model: `qwen2.5-coder:7b-instruct-q4_K_M`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "1/4", "mean_COR_low_MAS": 0.705, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [2000, 4000, 8000], "inconclusive_budgets": [1000]} |
| H2_high_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [4000, 8000], "equivalent_budgets": [], "inferior_budgets": [2000], "inconclusive_budgets": [1000]} |
| RQ2_inversion_multi_x_D | **supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.1732, "ci": [0.0516, 0.2949], "p": 0.005264224815806155} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.4253, "p": 2.0308872325503405e-08, "cell_spearman_rho": -0.1458} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.329 | [-0.494, -0.164] | 0.0027 | False | -0.364 |
| low | 2000 | +0.011 | [-0.048, +0.079] | 1 | False | +0.001 |
| low | 4000 | +0.011 | [-0.042, +0.072] | 1 | False | +0.008 |
| low | 8000 | -0.016 | [-0.087, +0.050] | 1 | False | -0.011 |
| med | 1000 | -0.020 | [-0.077, +0.034] | 1 | False | -0.020 |
| med | 2000 | -0.105 | [-0.165, -0.045] | 0.008 | False | -0.105 |
| med | 4000 | -0.142 | [-0.186, -0.101] | 0.0006 | False | -0.125 |
| med | 8000 | -0.100 | [-0.142, -0.060] | 0.0006 | False | -0.090 |
| high | 1000 | -0.020 | [-0.093, +0.055] | 1 | False | -0.036 |
| high | 2000 | -0.154 | [-0.228, -0.085] | 0.001 | False | -0.140 |
| high | 4000 | +0.073 | [+0.023, +0.121] | 0.0437 | False | +0.060 |
| high | 8000 | +0.068 | [+0.022, +0.115] | 0.0437 | False | +0.072 |

## Regressions (task-clustered SEs)

| model_spec                                           | term                                                   |    coef |   ci_lo |   ci_hi |      p |   n_obs |   n_clusters |
|:-----------------------------------------------------|:-------------------------------------------------------|--------:|--------:|--------:|-------:|--------:|-------------:|
| M1 decomposability x arch (tier FE)                  | multi                                                  | -0.3983 | -0.4874 | -0.3093 | 0      |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D                                                |  0.1732 |  0.0516 |  0.2949 | 0.0053 |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:lb                                               |  0.1412 |  0.1041 |  0.1784 | 0      |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D:lb                                             | -0.0507 | -0.0983 | -0.0031 | 0.0368 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_debate]:D     |  0.2105 |  0.1462 |  0.2749 | 0      |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_hier]:D       |  0.0629 | -0.0042 |  0.1301 | 0.0663 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_seq]:D        |  0.1165 |  0.0613 |  0.1717 | 0      |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_bon]:D     |  0.0403 | -0.0124 |  0.0929 | 0.1341 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_cot]:D     |  0.0215 | -0.0334 |  0.0765 | 0.4426 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_reflect]:D |  0.0368 | -0.0278 |  0.1014 | 0.2646 |    3600 |          150 |
| M3 COR -> score (MAS runs; tier+budget controls)     | cor                                                    |  0.4253 |  0.2767 |  0.5739 | 0      |    1800 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor                                                    | -0.0786 | -0.4088 |  0.2515 | 0.6406 |    1800 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor:D                                                  |  0.9755 |  0.5715 |  1.3794 | 0      |    1800 |          150 |

## Break-even budgets

| model                            | tier   | contrast   |   first_B_mas_better |   first_B_single_better |   zero_crossing_B |   delta_at_min_B |   delta_at_max_B |
|:---------------------------------|:-------|:-----------|---------------------:|------------------------:|------------------:|-----------------:|-----------------:|
| qwen2.5-coder:7b-instruct-q4_K_M | high   | best_mas   |                 4000 |                    2000 |           3204.15 |        -0.01952  |       0.06784    |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_debate |                 8000 |                    2000 |           4315.8  |        -0.01888  |       0.04808    |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_hier   |                 4000 |                    1000 |           3320.73 |        -0.69928  |       0.08328    |
| qwen2.5-coder:7b-instruct-q4_K_M | high   | mas_seq    |                  nan |                    1000 |           3662.85 |        -0.1164   |       0.02688    |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | best_mas   |                  nan |                    1000 |           1955.3  |        -0.329463 |      -0.0162805  |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_debate |                  nan |                    1000 |            nan    |        -0.332681 |      -0.00563156 |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_hier   |                  nan |                    1000 |            nan    |        -0.59449  |      -0.0362154  |
| qwen2.5-coder:7b-instruct-q4_K_M | low    | mas_seq    |                  nan |                    1000 |           1957.7  |        -0.526223 |       0.0139179  |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | best_mas   |                  nan |                    2000 |            nan    |        -0.0199   |      -0.1003     |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_debate |                  nan |                    2000 |            nan    |        -0.007    |      -0.0801     |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.7801   |      -0.0974     |
| qwen2.5-coder:7b-instruct-q4_K_M | med    | mas_seq    |                  nan |                    2000 |            nan    |        -0.0115   |      -0.1304     |

## COR vs accuracy (cell-level Spearman, MAS cells)

| model                            | tier   |   n_cells |   spearman_rho |      p |   mean_cor |
|:---------------------------------|:-------|----------:|---------------:|-------:|-----------:|
| qwen2.5-coder:7b-instruct-q4_K_M | ALL    |        36 |        -0.1458 | 0.3963 |     0.6782 |
| qwen2.5-coder:7b-instruct-q4_K_M | low    |        12 |        -0.7461 | 0.0053 |     0.705  |
| qwen2.5-coder:7b-instruct-q4_K_M | med    |        12 |        -0.0141 | 0.9654 |     0.6782 |
| qwen2.5-coder:7b-instruct-q4_K_M | high   |        12 |        -0.0979 | 0.7621 |     0.6514 |

## Data quality

| tier   | topology       |   parse_rate |   starve_rate |   prompt_trunc_rate |   utilization |
|:-------|:---------------|-------------:|--------------:|--------------------:|--------------:|
| high   | single_cot     |        0.995 |         0     |               0     |         0.294 |
| high   | single_reflect |        0.99  |         0     |               0     |         0.392 |
| high   | single_bon     |        1     |         0     |               0     |         0.615 |
| high   | mas_seq        |        0.99  |         0     |               0.34  |         0.622 |
| high   | mas_hier       |        0.745 |         0.25  |               0.24  |         0.497 |
| high   | mas_debate     |        0.98  |         0     |               0.505 |         0.76  |
| low    | single_cot     |        1     |         0     |               0     |         0.184 |
| low    | single_reflect |        1     |         0     |               0     |         0.292 |
| low    | single_bon     |        1     |         0     |               0     |         0.419 |
| low    | mas_seq        |        1     |         0     |               0.13  |         0.437 |
| low    | mas_hier       |        0.975 |         0.025 |               0.04  |         0.494 |
| low    | mas_debate     |        1     |         0     |               0.34  |         0.633 |
| med    | single_cot     |        1     |         0     |               0.015 |         0.333 |
| med    | single_reflect |        1     |         0     |               0.015 |         0.438 |
| med    | single_bon     |        1     |         0     |               0.015 |         0.684 |
| med    | mas_seq        |        1     |         0     |               0.36  |         0.619 |
| med    | mas_hier       |        0.735 |         0.25  |               0.235 |         0.553 |
| med    | mas_debate     |        1     |         0     |               0.555 |         0.751 |

Errored rows excluded: 0 (re-run the same `eqbench run` command to retry them).
