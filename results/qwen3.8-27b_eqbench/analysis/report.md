# EqualCompute-Bench analysis report

Equivalence margin (TOST): +-0.05.  Unit of analysis: instance (trial-averaged).  
Best-vs-best deltas use cross-fitted selection (no winner's curse).

## Model: `Qwen3.8-27B-AWQ-INT4`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "1/4", "mean_COR_low_MAS": 0.6573, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [8000], "inferior_budgets": [1000, 4000], "inconclusive_budgets": [2000]} |
| H2_high_parity_or_superiority | **partially supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [2000, 4000, 8000], "inferior_budgets": [1000], "inconclusive_budgets": []} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.0009, "ci": [-0.0931, 0.0948], "p": 0.9854864381432538} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.6794, "p": 1.1846032150837201e-33, "cell_spearman_rho": -0.4047} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.160 | [-0.267, -0.067] | 0.0312 | False | -0.180 |
| low | 2000 | +0.004 | [-0.043, +0.057] | 1 | True | -0.016 |
| low | 4000 | -0.053 | [-0.109, -0.009] | 0.413 | False | -0.041 |
| low | 8000 | -0.019 | [-0.067, +0.020] | 1 | False | -0.016 |
| med | 1000 | -0.160 | [-0.283, -0.040] | 0.117 | False | -0.160 |
| med | 2000 | -0.044 | [-0.118, +0.035] | 1 | False | -0.045 |
| med | 4000 | -0.081 | [-0.143, -0.028] | 0.0555 | False | -0.070 |
| med | 8000 | +0.018 | [-0.001, +0.039] | 0.692 | True | +0.010 |
| high | 1000 | -0.069 | [-0.132, -0.016] | 0.198 | False | -0.072 |
| high | 2000 | -0.015 | [-0.044, +0.012] | 1 | True | -0.020 |
| high | 4000 | -0.006 | [-0.020, +0.009] | 1 | True | -0.004 |
| high | 8000 | -0.013 | [-0.033, +0.006] | 1 | True | -0.012 |

## Regressions (task-clustered SEs)

| model_spec                                           | term                                                   |    coef |   ci_lo |   ci_hi |      p |   n_obs |   n_clusters |
|:-----------------------------------------------------|:-------------------------------------------------------|--------:|--------:|--------:|-------:|--------:|-------------:|
| M1 decomposability x arch (tier FE)                  | multi                                                  | -0.3012 | -0.3787 | -0.2237 | 0      |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D                                                |  0.0009 | -0.0931 |  0.0948 | 0.9855 |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:lb                                               |  0.1064 |  0.0729 |  0.14   | 0      |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D:lb                                             |  0.0122 | -0.0287 |  0.0532 | 0.5586 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_debate]:D     |  0.1777 |  0.122  |  0.2334 | 0      |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_hier]:D       |  0.0577 |  0.0104 |  0.1051 | 0.0168 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_seq]:D        |  0.1485 |  0.1055 |  0.1914 | 0      |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_bon]:D     |  0.1202 |  0.0834 |  0.157  | 0      |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_cot]:D     |  0.0945 |  0.065  |  0.1239 | 0      |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_reflect]:D |  0.1116 |  0.082  |  0.1412 | 0      |    3600 |          150 |
| M3 COR -> score (MAS runs; tier+budget controls)     | cor                                                    |  0.6794 |  0.5692 |  0.7895 | 0      |    1800 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor                                                    |  0.2427 | -0.0257 |  0.511  | 0.0764 |    1800 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor:D                                                  |  0.7874 |  0.4528 |  1.122  | 0      |    1800 |          150 |

## Break-even budgets

| model                | tier   | contrast   |   first_B_mas_better |   first_B_single_better |   zero_crossing_B |   delta_at_min_B |   delta_at_max_B |
|:---------------------|:-------|:-----------|---------------------:|------------------------:|------------------:|-----------------:|-----------------:|
| Qwen3.8-27B-AWQ-INT4 | high   | best_mas   |                  nan |                    1000 |            nan    |        -0.06872  |      -0.01312    |
| Qwen3.8-27B-AWQ-INT4 | high   | mas_debate |                  nan |                    1000 |            nan    |        -0.26784  |      -0.0036     |
| Qwen3.8-27B-AWQ-INT4 | high   | mas_hier   |                  nan |                    1000 |            nan    |        -0.90136  |      -0.01376    |
| Qwen3.8-27B-AWQ-INT4 | high   | mas_seq    |                  nan |                    1000 |           3983.12 |        -0.0672   |      -0.00376    |
| Qwen3.8-27B-AWQ-INT4 | low    | best_mas   |                  nan |                    1000 |           1965.8  |        -0.16004  |      -0.0189926  |
| Qwen3.8-27B-AWQ-INT4 | low    | mas_debate |                  nan |                    1000 |            nan    |        -0.155178 |      -0.00469961 |
| Qwen3.8-27B-AWQ-INT4 | low    | mas_hier   |                  nan |                    1000 |            nan    |        -0.463335 |      -0.00560495 |
| Qwen3.8-27B-AWQ-INT4 | low    | mas_seq    |                  nan |                    1000 |           1953.39 |        -0.325117 |      -0.0234101  |
| Qwen3.8-27B-AWQ-INT4 | med    | best_mas   |                  nan |                    1000 |           7040.66 |        -0.1601   |       0.0183     |
| Qwen3.8-27B-AWQ-INT4 | med    | mas_debate |                 8000 |                    1000 |           6682.27 |        -0.1468   |       0.0215     |
| Qwen3.8-27B-AWQ-INT4 | med    | mas_hier   |                  nan |                    1000 |            nan    |        -0.8119   |      -0.0097     |
| Qwen3.8-27B-AWQ-INT4 | med    | mas_seq    |                  nan |                    1000 |           7923.35 |        -0.1342   |       0.0012     |

## COR vs accuracy (cell-level Spearman, MAS cells)

| model                | tier   |   n_cells |   spearman_rho |      p |   mean_cor |
|:---------------------|:-------|----------:|---------------:|-------:|-----------:|
| Qwen3.8-27B-AWQ-INT4 | ALL    |        36 |        -0.4047 | 0.0143 |     0.6082 |
| Qwen3.8-27B-AWQ-INT4 | low    |        12 |        -0.8161 | 0.0012 |     0.6573 |
| Qwen3.8-27B-AWQ-INT4 | med    |        12 |        -0.2657 | 0.4038 |     0.5801 |
| Qwen3.8-27B-AWQ-INT4 | high   |        12 |        -0.3193 | 0.3117 |     0.5872 |

## Data quality

| tier   | topology       |   parse_rate |   starve_rate |   prompt_trunc_rate |   utilization |
|:-------|:---------------|-------------:|--------------:|--------------------:|--------------:|
| high   | single_cot     |        1     |         0     |               0     |         0.463 |
| high   | single_reflect |        0.995 |         0     |               0     |         0.616 |
| high   | single_bon     |        1     |         0     |               0     |         0.881 |
| high   | mas_seq        |        0.94  |         0     |               0.345 |         0.696 |
| high   | mas_hier       |        0.75  |         0.25  |               0.24  |         0.575 |
| high   | mas_debate     |        0.92  |         0     |               0.505 |         0.809 |
| low    | single_cot     |        1     |         0     |               0     |         0.216 |
| low    | single_reflect |        1     |         0     |               0     |         0.373 |
| low    | single_bon     |        0.995 |         0     |               0     |         0.487 |
| low    | mas_seq        |        1     |         0     |               0.135 |         0.486 |
| low    | mas_hier       |        0.915 |         0.085 |               0.04  |         0.532 |
| low    | mas_debate     |        1     |         0     |               0.34  |         0.682 |
| med    | single_cot     |        0.935 |         0     |               0.015 |         0.494 |
| med    | single_reflect |        0.935 |         0     |               0.015 |         0.643 |
| med    | single_bon     |        0.94  |         0     |               0.015 |         0.893 |
| med    | mas_seq        |        0.86  |         0     |               0.36  |         0.726 |
| med    | mas_hier       |        0.69  |         0.25  |               0.235 |         0.697 |
| med    | mas_debate     |        0.865 |         0     |               0.555 |         0.823 |

Errored rows excluded: 0 (re-run the same `eqbench run` command to retry them).
