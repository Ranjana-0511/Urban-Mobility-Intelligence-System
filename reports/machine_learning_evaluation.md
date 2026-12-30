# Machine Learning Evaluation

## Leakage-Free Chronological Evaluation

Models were evaluated against persistence baselines.
The test samples are small, so the results are exploratory.

| Domain      | Model             |   Training_Records |   Testing_Records |          MAE |         RMSE |         R2 |   Baseline_MAE |   Baseline_RMSE |   Improvement_vs_Baseline_Pct |
|:------------|:------------------|-------------------:|------------------:|-------------:|-------------:|-----------:|---------------:|----------------:|------------------------------:|
| Metro       | Linear Regression |                 28 |                 8 | 483062       | 591825       |  -1.54142  |      390350    |      544797     |                     -23.7511  |
| Metro       | Random Forest     |                 28 |                 8 | 326414       | 434564       |  -0.370239 |      390350    |      544797     |                      16.379   |
| Metro       | Extra Trees       |                 28 |                 8 | 403702       | 479447       |  -0.667905 |      390350    |      544797     |                      -3.42064 |
| MTC Bus     | Linear Regression |                  4 |                 1 |      2.24324 |      2.24324 | nan        |           1.76 |           1.76  |                     -27.457   |
| MTC Bus     | Random Forest     |                  4 |                 1 |      3.39339 |      3.39339 | nan        |           1.76 |           1.76  |                     -92.8061  |
| MTC Bus     | Extra Trees       |                  4 |                 1 |      2.6858  |      2.6858  | nan        |           1.76 |           1.76  |                     -52.6023  |
| Road Safety | Linear Regression |                 20 |                 5 |   1827.97    |   2138.13    | -13.6796   |         575.6  |         785.788 |                    -217.576   |
| Road Safety | Random Forest     |                 20 |                 5 |   2459.59    |   2599.88    | -20.7048   |         575.6  |         785.788 |                    -327.309   |
| Road Safety | Extra Trees       |                 20 |                 5 |   2182.1     |   2293.49    | -15.8905   |         575.6  |         785.788 |                    -279.1     |

## Selected Models

| Domain      | Model             |   Training_Records |   Testing_Records |          MAE |         RMSE |         R2 |   Baseline_MAE |   Baseline_RMSE |   Improvement_vs_Baseline_Pct |
|:------------|:------------------|-------------------:|------------------:|-------------:|-------------:|-----------:|---------------:|----------------:|------------------------------:|
| MTC Bus     | Linear Regression |                  4 |                 1 |      2.24324 |      2.24324 | nan        |           1.76 |           1.76  |                       -27.457 |
| Metro       | Random Forest     |                 28 |                 8 | 326414       | 434564       |  -0.370239 |      390350    |      544797     |                        16.379 |
| Road Safety | Linear Regression |                 20 |                 5 |   1827.97    |   2138.13    | -13.6796   |         575.6  |         785.788 |                      -217.576 |

## Important Limitations

- Metro has only eight test observations.
- MTC has only one test observation.
- Road Safety has only five test observations.
- Negative R-squared values indicate poor fit relative
  to the test-set mean baseline.
- MTC and Road Safety ML models did not outperform
  their persistence baselines.
- Further validation is required before deployment.