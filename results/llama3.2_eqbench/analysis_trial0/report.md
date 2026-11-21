# EqualCompute-Bench analysis report

Equivalence margin (TOST): +-0.05.  Unit of analysis: instance (trial-averaged).  
Best-vs-best deltas use cross-fitted selection (no winner's curse).

## Model: `llama3.2:latest`

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1_low_single_dominates | **partially supported** | for every budget, each MAS minus cross-fitted best single has 95% CI < 0; {"budgets_satisfied": "2/4", "mean_COR_low_MAS": 0.6414, "COR_gt_0.35": true} |
| H2_med_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [1000, 2000, 4000, 8000], "inconclusive_budgets": []} |
| H2_high_parity_or_superiority | **not supported** | best MAS vs best single (cross-fitted): CI_lo > 0 (superior) or TOST within +-0.05 (parity); {"superior_budgets": [], "equivalent_budgets": [], "inferior_budgets": [1000, 2000, 4000], "inconclusive_budgets": [8000]} |
| RQ2_inversion_multi_x_D | **not supported** | coefficient of multi:D > 0 with p < 0.05 (task-clustered SEs); {"coef": 0.0089, "ci": [-0.0882, 0.1061], "p": 0.8567371667513887} |
| RQ3_COR_accuracy | **not supported** | row-level coefficient on COR < 0 with p < 0.05 (tier+budget controls); {"coef": 0.1591, "p": 0.012449493451802459, "cell_spearman_rho": -0.4315} |

### Best MAS - best single (cross-fitted)

| Tier | B | delta | 95% CI | p (Holm) | equivalent | in-sample delta |
|---|---|---|---|---|---|---|
| low | 1000 | -0.287 | [-0.419, -0.156] | 0.0009 | False | -0.314 |
| low | 2000 | -0.123 | [-0.222, -0.023] | 0.0822 | False | -0.134 |
| low | 4000 | -0.154 | [-0.243, -0.068] | 0.00725 | False | -0.136 |
| low | 8000 | +0.007 | [-0.086, +0.098] | 0.887 | False | -0.018 |
| med | 1000 | -0.146 | [-0.230, -0.068] | 0.0048 | False | -0.155 |
| med | 2000 | -0.175 | [-0.247, -0.108] | 0.0006 | False | -0.165 |
| med | 4000 | -0.170 | [-0.234, -0.105] | 0.0006 | False | -0.155 |
| med | 8000 | -0.141 | [-0.200, -0.081] | 0.0009 | False | -0.120 |
| high | 1000 | -0.153 | [-0.223, -0.086] | 0.00105 | False | -0.152 |
| high | 2000 | -0.380 | [-0.455, -0.307] | 0.0006 | False | -0.368 |
| high | 4000 | -0.093 | [-0.169, -0.017] | 0.0822 | False | -0.076 |
| high | 8000 | -0.051 | [-0.134, +0.033] | 0.512 | False | -0.052 |

## Regressions (task-clustered SEs)

| model_spec                                           | term                                                   |    coef |   ci_lo |   ci_hi |      p |   n_obs |   n_clusters |
|:-----------------------------------------------------|:-------------------------------------------------------|--------:|--------:|--------:|-------:|--------:|-------------:|
| M1 decomposability x arch (tier FE)                  | multi                                                  | -0.3059 | -0.3795 | -0.2323 | 0      |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D                                                |  0.0089 | -0.0882 |  0.1061 | 0.8567 |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:lb                                               |  0.0878 |  0.0555 |  0.1201 | 0      |    3600 |          150 |
| M1 decomposability x arch (tier FE)                  | multi:D:lb                                             | -0.0056 | -0.0479 |  0.0367 | 0.7957 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_debate]:D     |  0.0852 |  0.0135 |  0.1569 | 0.0199 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_hier]:D       |  0.0088 | -0.0516 |  0.0691 | 0.7761 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[mas_seq]:D        |  0.0369 | -0.0318 |  0.1057 | 0.2925 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_bon]:D     | -0.0549 | -0.1158 |  0.006  | 0.0772 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_cot]:D     |  0.0183 | -0.0476 |  0.0842 | 0.5867 |    3600 |          150 |
| M2 topology-specific D slopes                        | C(topology, Treatment('single_cot'))[single_reflect]:D |  0.1658 |  0.0803 |  0.2514 | 0.0001 |    3600 |          150 |
| M3 COR -> score (MAS runs; tier+budget controls)     | cor                                                    |  0.1591 |  0.0343 |  0.2839 | 0.0124 |    1800 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor                                                    | -0.0146 | -0.2652 |  0.2359 | 0.9088 |    1800 |          150 |
| M4 COR x D (does overhead hurt less when D is high?) | cor:D                                                  |  0.3751 |  0.0615 |  0.6887 | 0.019  |    1800 |          150 |

## Break-even budgets

| model           | tier   | contrast   | first_B_mas_better   |   first_B_single_better |   zero_crossing_B |   delta_at_min_B |   delta_at_max_B |
|:----------------|:-------|:-----------|:---------------------|------------------------:|------------------:|-----------------:|-----------------:|
| llama3.2:latest | high   | best_mas   |                      |                    1000 |            nan    |        -0.15344  |      -0.0508     |
| llama3.2:latest | high   | mas_debate |                      |                    1000 |            nan    |        -0.14856  |      -0.12576    |
| llama3.2:latest | high   | mas_hier   |                      |                    1000 |            nan    |        -0.53104  |      -0.04584    |
| llama3.2:latest | high   | mas_seq    |                      |                    1000 |            nan    |        -0.14     |      -0.13232    |
| llama3.2:latest | low    | best_mas   |                      |                    1000 |           7760.04 |        -0.286513 |       0.00709684 |
| llama3.2:latest | low    | mas_debate |                      |                    1000 |            nan    |        -0.317488 |      -0.136912   |
| llama3.2:latest | low    | mas_hier   |                      |                    1000 |           7387.87 |        -0.405475 |       0.0153859  |
| llama3.2:latest | low    | mas_seq    |                      |                    1000 |            nan    |        -0.277775 |      -0.0973073  |
| llama3.2:latest | med    | best_mas   |                      |                    1000 |            nan    |        -0.1464   |      -0.1405     |
| llama3.2:latest | med    | mas_debate |                      |                    1000 |            nan    |        -0.2055   |      -0.1135     |
| llama3.2:latest | med    | mas_hier   |                      |                    1000 |            nan    |        -0.6976   |      -0.1061     |
| llama3.2:latest | med    | mas_seq    |                      |                    1000 |            nan    |        -0.146    |      -0.1411     |

## COR vs accuracy (cell-level Spearman, MAS cells)

| model           | tier   |   n_cells |   spearman_rho |      p |   mean_cor |
|:----------------|:-------|----------:|---------------:|-------:|-----------:|
| llama3.2:latest | ALL    |        36 |        -0.4315 | 0.0086 |     0.6329 |
| llama3.2:latest | low    |        12 |        -0.7972 | 0.0019 |     0.6414 |
| llama3.2:latest | med    |        12 |        -0.3351 | 0.287  |     0.6344 |
| llama3.2:latest | high   |        12 |        -0.2797 | 0.3786 |     0.6229 |

## Data quality

| tier   | topology       |   parse_rate |   starve_rate |   prompt_trunc_rate |   utilization |
|:-------|:---------------|-------------:|--------------:|--------------------:|--------------:|
| high   | single_cot     |        0.995 |         0     |               0     |         0.351 |
| high   | single_reflect |        0.995 |         0     |               0     |         0.542 |
| high   | single_bon     |        1     |         0     |               0     |         0.762 |
| high   | mas_seq        |        0.96  |         0     |               0.365 |         0.643 |
| high   | mas_hier       |        0.745 |         0.25  |               0.24  |         0.544 |
| high   | mas_debate     |        0.975 |         0     |               0.505 |         0.793 |
| low    | single_cot     |        1     |         0     |               0     |         0.151 |
| low    | single_reflect |        1     |         0     |               0     |         0.402 |
| low    | single_bon     |        1     |         0     |               0     |         0.314 |
| low    | mas_seq        |        1     |         0     |               0.135 |         0.489 |
| low    | mas_hier       |        0.965 |         0.035 |               0.04  |         0.612 |
| low    | mas_debate     |        1     |         0     |               0.34  |         0.654 |
| med    | single_cot     |        1     |         0     |               0.015 |         0.276 |
| med    | single_reflect |        1     |         0     |               0.015 |         0.444 |
| med    | single_bon     |        1     |         0     |               0.015 |         0.501 |
| med    | mas_seq        |        1     |         0     |               0.36  |         0.606 |
| med    | mas_hier       |        0.76  |         0.24  |               0.235 |         0.588 |
| med    | mas_debate     |        1     |         0     |               0.555 |         0.74  |

Errored rows excluded: 0 (re-run the same `eqbench run` command to retry them).
