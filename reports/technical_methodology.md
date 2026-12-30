
# Technical Methodology

## 1. Data Collection

The project integrates three Chennai mobility domains:

1. Chennai Metro passenger ridership.
2. Metropolitan Transport Corporation bus performance.
3. Chennai road accident statistics.

Source datasets are retained separately from processed datasets.

## 2. Data Preparation

- Data type validation.
- Date and financial-year standardization.
- Missing value inspection.
- Duplicate and consistency checks.
- Data quality reporting.
- Preservation of source discrepancies.

## 3. Exploratory Analytics

- Trend analysis.
- KPI calculations.
- Ticket-channel analysis.
- Bus performance evaluation.
- Road safety trend analysis.
- Statistical significance testing.

## 4. Geospatial Analytics

- Chennai ward boundary processing.
- GeoJSON generation.
- Geographic area calculations.
- Interactive mapping.

The project does not fabricate ward-level ridership or
accident records where source data is unavailable.

## 5. Feature Engineering

Metro:
- Lag features.
- Monthly growth.
- Rolling averages.
- Month and quarter indicators.

MTC:
- Year-over-year changes.
- Fleet and passenger indicators.
- Utilization and occupancy trends.

Road Safety:
- Accident lags.
- Fatality rates.
- Injury proportions.
- Rolling accident averages.

## 6. Machine Learning

Models evaluated:
- Linear Regression.
- Random Forest.
- Extra Trees.

Evaluation:
- Chronological train-test split.
- Mean Absolute Error.
- Root Mean Squared Error.
- Comparison against persistence baselines.

## 7. Explainability

- Random Forest feature importance.
- Permutation importance.
- Actual versus predicted analysis.

## 8. Scenario Analysis

Three assumption-driven scenarios:
- Optimistic.
- Baseline.
- Conservative.

These scenarios are planning estimates, not confidence intervals.
