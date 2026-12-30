# Model Explainability

## Metro Random Forest

The model uses previous-period ridership and calendar features.

### Built-in Feature Importance

| Feature        |   Importance |
|:---------------|-------------:|
| Previous_Value |    0.73492   |
| Lag_3          |    0.0933584 |
| Lag_2          |    0.0804517 |
| Month_Number   |    0.0715954 |
| Quarter        |    0.0196741 |

### Interpretation

Previous-month ridership was the strongest feature
in the fitted Random Forest model.

Feature importance describes model behaviour.
It does not demonstrate causation.

Permutation importance was calculated on the holdout set.
Its results should be interpreted cautiously because
the holdout contains only eight observations.