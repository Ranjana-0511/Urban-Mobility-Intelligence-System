
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

# ============================================================
# DAY 20 - FORECAST VALIDATION AND RELIABILITY ANALYSIS
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

DAY10 = ROOT / "outputs/day10_predictive_analytics"
SELECTED = DAY10 / "selected_forecasts"
OUTPUT = ROOT / "outputs/day20_forecast_validation"

TABLES = OUTPUT / "tables"
CHARTS = OUTPUT / "charts"

for folder in [OUTPUT, TABLES, CHARTS]:
    folder.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DAY 20 - FORECAST VALIDATION AND RELIABILITY ANALYSIS")
print("=" * 70)

# ------------------------------------------------------------
# 1. LOAD MODEL EVALUATION AND FORECAST DATA
# ------------------------------------------------------------

evaluation = pd.read_csv(
    SELECTED / "model_selection_evaluation.csv"
)

metro_forecast = pd.read_csv(
    SELECTED / "selected_metro_forecast.csv"
)

mtc_forecast = pd.read_csv(
    SELECTED / "selected_mtc_forecast.csv"
)

road_forecast = pd.read_csv(
    SELECTED / "selected_road_forecast.csv"
)

print("\n1. SOURCE FILES LOADED")
print("Model evaluation records:", len(evaluation))
print("Metro forecast records:", len(metro_forecast))
print("MTC forecast records:", len(mtc_forecast))
print("Road forecast records:", len(road_forecast))

# ------------------------------------------------------------
# 2. MODEL PERFORMANCE VALIDATION
# ------------------------------------------------------------

performance = evaluation.copy()

performance["MAE Improvement"] = (
    performance["Baseline MAE"] -
    performance["Model MAE"]
)

performance["RMSE Improvement"] = (
    performance["Baseline RMSE"] -
    performance["Model RMSE"]
)

performance["MAE Improvement Percent"] = np.where(
    performance["Baseline MAE"] != 0,
    performance["MAE Improvement"] /
    performance["Baseline MAE"] * 100,
    np.nan
)

performance["Model Beats Baseline"] = (
    performance["Model MAE"] <
    performance["Baseline MAE"]
)

performance["Selected Method"] = np.where(
    performance["Model Beats Baseline"],
    "Machine Learning Model",
    "Baseline"
)

performance.to_csv(
    TABLES / "day20_model_performance_validation.csv",
    index=False
)

print("\n2. MODEL PERFORMANCE VALIDATED")
print(
    performance[
        [
            "Dataset",
            "Test Records",
            "Model MAE",
            "Baseline MAE",
            "MAE Improvement Percent",
            "Selected Method"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 3. FORECAST QUALITY AND STABILITY CHECKS
# ------------------------------------------------------------

forecast_checks = []

forecast_datasets = [
    (
        "Metro",
        metro_forecast,
        "Forecast Passenger Flow",
        "Month",
        "Passengers"
    ),
    (
        "MTC",
        mtc_forecast,
        "Forecast Passenger Demand (Lakhs)",
        "Financial Year",
        "Lakhs"
    ),
    (
        "Road Safety",
        road_forecast,
        "Forecast Accidents",
        "Year",
        "Accidents"
    )
]

for name, data, target, period, unit in forecast_datasets:

    values = pd.to_numeric(
        data[target], errors="coerce"
    ).dropna()

    non_negative = bool((values >= 0).all())
    no_missing = bool(values.notna().all())
    constant_forecast = bool(
        len(values) > 1 and values.nunique() == 1
    )

    forecast_checks.append({
        "Dataset": name,
        "Forecast Records": len(values),
        "Minimum Forecast": round(values.min(), 3),
        "Maximum Forecast": round(values.max(), 3),
        "Average Forecast": round(values.mean(), 3),
        "Non Negative": non_negative,
        "No Missing Values": no_missing,
        "Constant Forecast": constant_forecast,
        "Selected Method": data["Selected Method"].iloc[0],
        "Unit": unit
    })

forecast_quality = pd.DataFrame(forecast_checks)

forecast_quality.to_csv(
    TABLES / "day20_forecast_quality_checks.csv",
    index=False
)

print("\n3. FORECAST QUALITY CHECKS")
print(forecast_quality.to_string(index=False))

# ------------------------------------------------------------
# 4. DATA LIMITATIONS AND RELIABILITY ASSESSMENT
# ------------------------------------------------------------

reliability = []

for _, row in performance.iterrows():

    dataset = row["Dataset"]
    test_records = int(row["Test Records"])
    selected = row["Selected Method"]

    if dataset == "Metro Ridership":
        data_size = 39
    elif dataset == "MTC Passenger Demand":
        data_size = 6
    else:
        data_size = 28

    if test_records < 10:
        sample_assessment = "Very small test sample"
    elif test_records < 20:
        sample_assessment = "Limited test sample"
    else:
        sample_assessment = "Larger test sample"

    if selected == "Baseline":
        model_assessment = (
            "Baseline outperformed the machine learning model"
        )
    else:
        model_assessment = (
            "Machine learning model outperformed the baseline"
        )

    if dataset == "Metro Ridership":
        limitation = (
            "Only 39 monthly observations; "
            "8 records used for testing."
        )
    elif dataset == "MTC Passenger Demand":
        limitation = (
            "Only 6 annual observations; "
            "2 records used for testing."
        )
    else:
        limitation = (
            "Only 28 annual observations; "
            "5 records used for testing."
        )

    reliability.append({
        "Dataset": dataset,
        "Historical Records": data_size,
        "Test Records": test_records,
        "Sample Assessment": sample_assessment,
        "Model Assessment": model_assessment,
        "Selected Method": selected,
        "Reliability Limitation": limitation,
        "Confidence Status": "Experimental - More Validation Needed"
    })

reliability_df = pd.DataFrame(reliability)

reliability_df.to_csv(
    TABLES / "day20_model_reliability_assessment.csv",
    index=False
)

print("\n4. RELIABILITY ASSESSMENT")
print(reliability_df.to_string(index=False))

# ------------------------------------------------------------
# 5. FORECAST METHOD SUMMARY
# ------------------------------------------------------------

forecast_summary = []

for name, data, target, period, unit in forecast_datasets:

    forecast_summary.append({
        "Dataset": name,
        "Forecast Periods": len(data),
        "Selected Method": data["Selected Method"].iloc[0],
        "Forecast Average": round(
            pd.to_numeric(data[target]).mean(), 3
        ),
        "Forecast Minimum": round(
            pd.to_numeric(data[target]).min(), 3
        ),
        "Forecast Maximum": round(
            pd.to_numeric(data[target]).max(), 3
        ),
        "Unit": unit
    })

summary_df = pd.DataFrame(forecast_summary)

summary_df.to_csv(
    TABLES / "day20_selected_forecast_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 6. CHART 1 - MODEL MAE COMPARISON
# ------------------------------------------------------------

x = np.arange(len(performance))
width = 0.35

plt.figure(figsize=(11, 6))

plt.bar(
    x - width / 2,
    performance["Model MAE"],
    width,
    label="Machine Learning"
)

plt.bar(
    x + width / 2,
    performance["Baseline MAE"],
    width,
    label="Baseline"
)

plt.xticks(
    x,
    ["Metro", "MTC", "Road Safety"]
)

plt.title("Day 20 - Model vs Baseline MAE Comparison")
plt.ylabel("Mean Absolute Error")
plt.legend()
plt.grid(axis="y", alpha=0.25)
plt.tight_layout()

plt.savefig(
    CHARTS / "day20_model_mae_comparison.png",
    dpi=200
)

plt.close()

# ------------------------------------------------------------
# 7. CHART 2 - FORECAST STABILITY
# ------------------------------------------------------------

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for ax, (name, data, target, period, unit) in zip(
    axes, forecast_datasets
):

    values = pd.to_numeric(data[target])

    ax.plot(
        range(1, len(values) + 1),
        values,
        marker="o"
    )

    ax.set_title(name)
    ax.set_xlabel("Forecast Period")
    ax.set_ylabel(unit)
    ax.grid(alpha=0.25)

plt.suptitle("Selected Forecast Stability Analysis")
plt.tight_layout()

plt.savefig(
    CHARTS / "day20_forecast_stability.png",
    dpi=200
)

plt.close()

# ------------------------------------------------------------
# 8. CHART 3 - MAE IMPROVEMENT
# ------------------------------------------------------------

plt.figure(figsize=(10, 5))

colors = [
    "seagreen" if value > 0 else "indianred"
    for value in performance["MAE Improvement"]
]

plt.bar(
    performance["Dataset"],
    performance["MAE Improvement"],
    color=colors
)

plt.axhline(0, color="black", linewidth=0.8)

plt.title("Day 20 - Model Improvement Over Baseline")
plt.ylabel("Baseline MAE - Model MAE")
plt.xticks(rotation=15)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout()

plt.savefig(
    CHARTS / "day20_model_improvement.png",
    dpi=200
)

plt.close()

# ------------------------------------------------------------
# 9. GENERATE PROFESSIONAL VALIDATION REPORT
# ------------------------------------------------------------

report = [
    "CHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM",
    "DAY 20 - FORECAST VALIDATION AND RELIABILITY REPORT",
    "=" * 75,
    "",
    "1. MODEL PERFORMANCE",
    "-" * 50,
    performance.to_string(index=False),
    "",
    "2. SELECTED FORECAST METHODS",
    "-" * 50,
    summary_df.to_string(index=False),
    "",
    "3. FORECAST QUALITY",
    "-" * 50,
    forecast_quality.to_string(index=False),
    "",
    "4. MODEL RELIABILITY",
    "-" * 50,
    reliability_df.to_string(index=False),
    "",
    "5. KEY ANALYTICAL FINDINGS",
    "-" * 50,
    "- Metro Random Forest outperformed its seasonal baseline.",
    "- MTC Linear Regression did not outperform its baseline.",
    "- Road Safety Random Forest did not outperform its baseline.",
    "- Baseline models were retained where they performed better.",
    "- All three forecasting tasks have limited test samples.",
    "",
    "6. IMPORTANT LIMITATIONS",
    "-" * 50,
    "- Forecasts are experimental estimates, not guarantees.",
    "- Small datasets limit the strength of model conclusions.",
    "- No prediction intervals have been calculated.",
    "- No independent external validation dataset is available.",
    "- Forecast stability does not establish forecast accuracy.",
    "- Future policies and external events are not incorporated.",
    "",
    "7. RECOMMENDATIONS",
    "-" * 50,
    "- Collect more monthly and annual observations.",
    "- Continue comparing ML models against simple baselines.",
    "- Perform rolling-origin time-series backtesting.",
    "- Investigate external factors affecting mobility demand.",
    "- Re-evaluate models when new observations become available.",
    "",
    "END OF DAY 20 REPORT"
]

(OUTPUT / "day20_forecast_validation_report.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

# ------------------------------------------------------------
# 10. FINAL OUTPUT VERIFICATION
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("DAY 20 OUTPUT VERIFICATION")
print("=" * 70)

print("CSV tables:", len(list(TABLES.glob("*.csv"))))
print("Charts:", len(list(CHARTS.glob("*.png"))))
print("Report exists:", (
    OUTPUT / "day20_forecast_validation_report.txt"
).exists())

print("\nOUTPUT DIRECTORY:")
print(OUTPUT)

print("\nDAY 20 FORECAST VALIDATION COMPLETED")
print("=" * 70)
