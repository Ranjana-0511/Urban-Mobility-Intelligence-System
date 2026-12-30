
from pathlib import Path
import pandas as pd
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = ROOT / "outputs"
REPORTS = ROOT / "reports"

REPORTS.mkdir(exist_ok=True)

print("=" * 70)
print("DAY 28 - PROJECT DOCUMENTATION GENERATOR")
print("=" * 70)


def read_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


# ---------------------------------------------------------
# 1. LOAD PROJECT RESULTS
# ---------------------------------------------------------

metro = read_csv(
    OUTPUTS / "day23_feature_engineering"
    / "metro_engineered_features.csv"
)

mtc = read_csv(
    OUTPUTS / "day23_feature_engineering"
    / "mtc_engineered_features.csv"
)

road = read_csv(
    OUTPUTS / "day23_feature_engineering"
    / "road_safety_engineered_features.csv"
)

models = read_csv(
    OUTPUTS / "day24_advanced_machine_learning"
    / "leakage_free_model_comparison.csv"
)

best_models = read_csv(
    OUTPUTS / "day24_advanced_machine_learning"
    / "leakage_free_best_models.csv"
)

importance = read_csv(
    OUTPUTS / "day25_model_explainability"
    / "metro_feature_importance.csv"
)

scenarios = read_csv(
    OUTPUTS / "day26_forecasting_scenarios"
    / "scenario_comparison_summary.csv"
)

# ---------------------------------------------------------
# 2. PROJECT ARCHITECTURE
# ---------------------------------------------------------

architecture = """
# Urban Mobility Intelligence System

## Project Architecture

```text
Urban-Mobility-Intelligence-System/
|
|-- data/
|   |-- raw/
|   |-- processed/
|   |-- external/
|
|-- notebooks/
|
|-- src/
|   |-- Data cleaning and analytics scripts
|   |-- Statistical analysis
|   |-- Predictive analytics
|   |-- Feature engineering
|   |-- Machine learning
|   |-- Model explainability
|   |-- Forecast scenarios
|   |-- Documentation generator
|
|-- sql/
|   |-- Mobility database analysis
|
|-- models/
|   |-- Saved machine learning models
|
|-- dashboards/
|   |-- Original mobility dashboard
|   |-- Strategic analytics dashboard
|   |-- Unified mobility dashboard
|   |-- Advanced intelligence dashboard
|
|-- outputs/
|   |-- Daily analytics results
|   |-- Forecasts
|   |-- Visualizations
|   |-- Reports
|
|-- reports/
|   |-- Technical documentation
|   |-- Portfolio reports
|
|-- README.md
|-- requirements.txt
|-- .gitignore
```

## Technology Stack

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Plotly
- Scikit-learn
- SQLite and SQL
- GeoPandas and Folium
- Streamlit
- Git and GitHub
"""

(REPORTS / "project_architecture.md").write_text(
    architecture,
    encoding="utf-8"
)


# ---------------------------------------------------------
# 3. TECHNICAL METHODOLOGY
# ---------------------------------------------------------

methodology = """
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
"""

(REPORTS / "technical_methodology.md").write_text(
    methodology,
    encoding="utf-8"
)


# ---------------------------------------------------------
# 4. MODEL EVALUATION DOCUMENTATION
# ---------------------------------------------------------

model_text = [
    "# Machine Learning Evaluation",
    "",
    "## Leakage-Free Chronological Evaluation",
    "",
    "Models were evaluated against persistence baselines.",
    "The test samples are small, so the results are exploratory.",
    ""
]

if not models.empty:
    model_text.append(models.to_markdown(index=False))

if not best_models.empty:
    model_text.extend([
        "",
        "## Selected Models",
        "",
        best_models.to_markdown(index=False)
    ])

model_text.extend([
    "",
    "## Important Limitations",
    "",
    "- Metro has only eight test observations.",
    "- MTC has only one test observation.",
    "- Road Safety has only five test observations.",
    "- Negative R-squared values indicate poor fit relative",
    "  to the test-set mean baseline.",
    "- MTC and Road Safety ML models did not outperform",
    "  their persistence baselines.",
    "- Further validation is required before deployment."
])

(REPORTS / "machine_learning_evaluation.md").write_text(
    "\n".join(model_text),
    encoding="utf-8"
)


# ---------------------------------------------------------
# 5. EXPLAINABILITY DOCUMENTATION
# ---------------------------------------------------------

explainability = [
    "# Model Explainability",
    "",
    "## Metro Random Forest",
    "",
    "The model uses previous-period ridership and calendar features.",
    "",
    "### Built-in Feature Importance",
    ""
]

if not importance.empty:
    explainability.append(
        importance.to_markdown(index=False)
    )

explainability.extend([
    "",
    "### Interpretation",
    "",
    "Previous-month ridership was the strongest feature",
    "in the fitted Random Forest model.",
    "",
    "Feature importance describes model behaviour.",
    "It does not demonstrate causation.",
    "",
    "Permutation importance was calculated on the holdout set.",
    "Its results should be interpreted cautiously because",
    "the holdout contains only eight observations."
])

(REPORTS / "model_explainability.md").write_text(
    "\n".join(explainability),
    encoding="utf-8"
)


# ---------------------------------------------------------
# 6. FORECAST SCENARIO DOCUMENTATION
# ---------------------------------------------------------

forecast_text = [
    "# Mobility Forecast Scenarios",
    "",
    "Three scenarios were created for each mobility domain.",
    "",
    "## Scenario Assumptions",
    "",
    "- Optimistic: favourable assumptions.",
    "- Baseline: recent average growth.",
    "- Conservative: less favourable assumptions.",
    "",
    "These are scenario projections, not statistical confidence",
    "intervals or guaranteed predictions.",
    ""
]

if not scenarios.empty:
    forecast_text.append(
        scenarios.to_markdown(index=False)
    )

forecast_text.extend([
    "",
    "## Business Applications",
    "",
    "- Metro: passenger capacity planning.",
    "- MTC: bus service and fleet planning.",
    "- Road safety: accident prevention monitoring.",
    "",
    "Scenario assumptions must be validated against actual",
    "future observations before operational use."
])

(REPORTS / "forecast_scenario_documentation.md").write_text(
    "\n".join(forecast_text),
    encoding="utf-8"
)


# ---------------------------------------------------------
# 7. PORTFOLIO PROJECT SUMMARY
# ---------------------------------------------------------

summary = """
# Urban Mobility Intelligence System

## Project Overview

An advanced analytics and machine learning platform focused
on understanding Chennai's urban mobility ecosystem.

The system combines metro ridership, public bus performance,
road safety statistics, geospatial analysis, predictive
modelling and interactive business intelligence dashboards.

## Key Capabilities

- Multi-domain mobility data integration.
- Data cleaning and quality validation.
- SQL-based analytics.
- Exploratory and statistical analysis.
- Geospatial visualization.
- Mobility KPI framework.
- Strategic insights and recommendations.
- Predictive model comparison.
- Model explainability.
- Forecast scenario analysis.
- Interactive Streamlit dashboards.

## Technology

Python | SQL | Pandas | NumPy | Scikit-learn |
Plotly | Streamlit | GeoPandas | Folium | SQLite

## Project Objective

Transform mobility datasets into structured analytical
insights that can support evidence-based urban planning.

## Important Note

Predictive models and scenario forecasts are exploratory.
They require further validation and additional observations
before operational deployment.
"""

(REPORTS / "portfolio_project_summary.md").write_text(
    summary,
    encoding="utf-8"
)


# ---------------------------------------------------------
# 8. PROJECT INVENTORY
# ---------------------------------------------------------

inventory = []

for folder in [ROOT / "src", ROOT / "dashboards",
               ROOT / "outputs", ROOT / "reports"]:

    for file in folder.rglob("*"):
        if file.is_file():
            inventory.append({
                "Folder": str(file.parent.relative_to(ROOT)),
                "File": file.name,
                "Size_KB": round(file.stat().st_size / 1024, 2)
            })

inventory_df = pd.DataFrame(inventory)

inventory_df.to_csv(
    REPORTS / "project_file_inventory.csv",
    index=False
)


# ---------------------------------------------------------
# 9. DATASET SUMMARY
# ---------------------------------------------------------

dataset_summary = pd.DataFrame([
    {
        "Domain": "Metro",
        "Records": len(metro),
        "Engineered_Features": len(metro.columns)
    },
    {
        "Domain": "MTC Bus",
        "Records": len(mtc),
        "Engineered_Features": len(mtc.columns)
    },
    {
        "Domain": "Road Safety",
        "Records": len(road),
        "Engineered_Features": len(road.columns)
    }
])

dataset_summary.to_csv(
    REPORTS / "dataset_summary.csv",
    index=False
)


# ---------------------------------------------------------
# 10. FINAL DOCUMENTATION REPORT
# ---------------------------------------------------------

report = f"""
URBAN MOBILITY INTELLIGENCE SYSTEM
DAY 28 DOCUMENTATION REPORT
==================================

Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

PROJECT DATASETS
----------------
Metro feature records: {len(metro)}
MTC feature records: {len(mtc)}
Road safety feature records: {len(road)}

MACHINE LEARNING
----------------
Model comparison records: {len(models)}
Selected model records: {len(best_models)}

EXPLAINABILITY
--------------
Feature importance records: {len(importance)}

FORECASTING
-----------
Scenario summary records: {len(scenarios)}

DOCUMENTS CREATED
-----------------
project_architecture.md
technical_methodology.md
machine_learning_evaluation.md
model_explainability.md
forecast_scenario_documentation.md
portfolio_project_summary.md
project_file_inventory.csv
dataset_summary.csv

OUTPUT DIRECTORY:
{REPORTS}

Documentation generation completed.
"""

(REPORTS / "day28_documentation_report.txt").write_text(
    report,
    encoding="utf-8"
)

print("\nDOCUMENTATION SUMMARY")
print("---------------------")
print(dataset_summary.to_string(index=False))

print("\nFiles created:")
for file in sorted(REPORTS.iterdir()):
    if file.is_file():
        print(f"- {file.name}")

print("\n" + "=" * 70)
print("DAY 28 DOCUMENTATION COMPLETED")
print("=" * 70)
