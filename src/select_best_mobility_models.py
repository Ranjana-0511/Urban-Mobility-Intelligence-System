
from pathlib import Path
import warnings

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent

OUTPUT = ROOT / "outputs/day10_predictive_analytics"
SELECTED = OUTPUT / "selected_forecasts"
CHARTS = SELECTED / "charts"
MODELS = SELECTED / "models"

for folder in [SELECTED, CHARTS, MODELS]:
    folder.mkdir(parents=True, exist_ok=True)

metro = pd.read_csv(ROOT / "data/processed/chennai_metro_cleaned.csv")
mtc = pd.read_csv(ROOT / "data/processed/chennai_mtc_cleaned.csv")
road = pd.read_csv(ROOT / "data/processed/chennai_road_crashes_cleaned.csv")

metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month").reset_index(drop=True)

road = road.sort_values("Year").reset_index(drop=True)

results = []
decisions = []


def score(actual, predicted):
    return (
        mean_absolute_error(actual, predicted),
        np.sqrt(mean_squared_error(actual, predicted))
    )


def record_result(name, target, model_mae, model_rmse,
                  baseline_mae, baseline_rmse, test_size):

    selected = (
        name if model_mae < baseline_mae
        else "Baseline"
    )

    results.append({
        "Dataset": target,
        "Model MAE": round(model_mae, 3),
        "Model RMSE": round(model_rmse, 3),
        "Baseline MAE": round(baseline_mae, 3),
        "Baseline RMSE": round(baseline_rmse, 3),
        "Test Records": test_size,
        "Selected Method": selected
    })

    return selected


print("=" * 65)
print("DAY 10 - FORECAST MODEL SELECTION")
print("=" * 65)


# ---------------------------------------------------------
# 1. METRO MODEL SELECTION
# ---------------------------------------------------------

print("\n1. METRO MODEL SELECTION")

metro_data = metro[["Month", "Total Passenger Flow"]].copy()
metro_data["Total Passenger Flow"] = pd.to_numeric(
    metro_data["Total Passenger Flow"], errors="coerce"
)
metro_data = metro_data.dropna().reset_index(drop=True)

values = metro_data["Total Passenger Flow"].to_numpy()
dates = metro_data["Month"]

X, y, baseline = [], [], []

for i in range(12, len(values)):
    X.append([
        values[i - 1],
        values[i - 2],
        values[i - 3],
        values[i - 12],
        np.mean(values[i - 3:i]),
        dates.iloc[i].month,
        dates.iloc[i].year
    ])
    y.append(values[i])
    baseline.append(values[i - 12])

X = np.array(X)
y = np.array(y)
baseline = np.array(baseline)

split = len(X) - 8

metro_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=5,
    min_samples_leaf=2,
    random_state=42
)

metro_model.fit(X[:split], y[:split])
metro_predictions = metro_model.predict(X[split:])

metro_baseline = baseline[split:]

model_mae, model_rmse = score(y[split:], metro_predictions)
base_mae, base_rmse = score(y[split:], metro_baseline)

metro_choice = record_result(
    "Random Forest",
    "Metro Ridership",
    model_mae,
    model_rmse,
    base_mae,
    base_rmse,
    len(y[split:])
)

print("Random Forest MAE:", round(model_mae, 2))
print("Seasonal baseline MAE:", round(base_mae, 2))
print("Selected:", metro_choice)

if metro_choice == "Random Forest":
    joblib.dump(
        metro_model,
        MODELS / "selected_metro_random_forest.joblib"
    )

    future_values = list(values)
    future_predictions = []
    future_dates = []

    last_date = dates.iloc[-1]

    for step in range(1, 7):
        future_date = last_date + pd.DateOffset(months=step)

        features = [[
            future_values[-1],
            future_values[-2],
            future_values[-3],
            future_values[-12],
            np.mean(future_values[-3:]),
            future_date.month,
            future_date.year
        ]]

        prediction = max(
            0, float(metro_model.predict(features)[0])
        )

        future_values.append(prediction)
        future_predictions.append(prediction)
        future_dates.append(future_date)

else:
    future_predictions = []
    future_dates = []

    for step in range(1, 7):
        future_date = dates.iloc[-1] + pd.DateOffset(months=step)
        future_dates.append(future_date)
        future_predictions.append(float(values[-12 + (step - 1) % 12]))

metro_forecast = pd.DataFrame({
    "Month": future_dates,
    "Forecast Passenger Flow": future_predictions,
    "Selected Method": metro_choice
})

metro_forecast.to_csv(
    SELECTED / "selected_metro_forecast.csv", index=False
)


# ---------------------------------------------------------
# 2. MTC MODEL SELECTION
# ---------------------------------------------------------

print("\n2. MTC MODEL SELECTION")

mtc_wide = mtc.pivot_table(
    index="Financial_Year",
    columns="Item",
    values="Value",
    aggfunc="first"
).reset_index()

mtc_wide["Year_Index"] = np.arange(len(mtc_wide))

target = "PASSENGER/DAY (IN LAKHS)"

mtc_wide[target] = pd.to_numeric(
    mtc_wide[target], errors="coerce"
)

mtc_wide = mtc_wide.dropna(subset=[target]).reset_index(drop=True)

X = mtc_wide[["Year_Index"]].to_numpy()
y = mtc_wide[target].to_numpy()

split = len(y) - 2

mtc_model = LinearRegression()
mtc_model.fit(X[:split], y[:split])

mtc_predictions = np.maximum(
    0, mtc_model.predict(X[split:])
)

mtc_baseline = np.repeat(y[split - 1], len(y[split:]))

model_mae, model_rmse = score(y[split:], mtc_predictions)
base_mae, base_rmse = score(y[split:], mtc_baseline)

mtc_choice = record_result(
    "Linear Regression",
    "MTC Passenger Demand",
    model_mae,
    model_rmse,
    base_mae,
    base_rmse,
    len(y[split:])
)

print("Linear Regression MAE:", round(model_mae, 2))
print("Last-year baseline MAE:", round(base_mae, 2))
print("Selected:", mtc_choice)

# With so few observations, use the last observed value
# as the forecast if the baseline wins.

if mtc_choice == "Linear Regression":
    selected_mtc_model = mtc_model
    future_mtc = np.maximum(
        0,
        mtc_model.predict(
            np.array([[len(y)], [len(y) + 1]])
        )
    )
    joblib.dump(
        mtc_model,
        MODELS / "selected_mtc_linear_regression.joblib"
    )
else:
    future_mtc = np.repeat(y[-1], 2)

mtc_start = int(str(mtc_wide["Financial_Year"].iloc[-1])[:4])

mtc_forecast = pd.DataFrame({
    "Financial Year": [
        f"{mtc_start + 1}-{str(mtc_start + 2)[-2:]}",
        f"{mtc_start + 2}-{str(mtc_start + 3)[-2:]}"
    ],
    "Forecast Passenger Demand (Lakhs)": future_mtc,
    "Selected Method": mtc_choice
})

mtc_forecast.to_csv(
    SELECTED / "selected_mtc_forecast.csv", index=False
)


# ---------------------------------------------------------
# 3. ROAD SAFETY MODEL SELECTION
# ---------------------------------------------------------

print("\n3. ROAD SAFETY MODEL SELECTION")

road_data = road[["Year", "Total_Accidents"]].copy()

road_data["Total_Accidents"] = pd.to_numeric(
    road_data["Total_Accidents"], errors="coerce"
)

road_data = road_data.dropna().reset_index(drop=True)

road_values = road_data["Total_Accidents"].to_numpy()
road_years = road_data["Year"].astype(int).to_numpy()

X, y, baseline = [], [], []

for i in range(3, len(road_values)):
    X.append([
        road_values[i - 1],
        road_values[i - 2],
        road_values[i - 3],
        road_years[i]
    ])
    y.append(road_values[i])
    baseline.append(road_values[i - 1])

X = np.array(X)
y = np.array(y)
baseline = np.array(baseline)

split = len(X) - 5

road_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=4,
    min_samples_leaf=2,
    random_state=42
)

road_model.fit(X[:split], y[:split])

road_predictions = np.maximum(
    0, road_model.predict(X[split:])
)

road_baseline = baseline[split:]

model_mae, model_rmse = score(y[split:], road_predictions)
base_mae, base_rmse = score(y[split:], road_baseline)

road_choice = record_result(
    "Random Forest",
    "Road Safety",
    model_mae,
    model_rmse,
    base_mae,
    base_rmse,
    len(y[split:])
)

print("Random Forest MAE:", round(model_mae, 2))
print("Previous-year baseline MAE:", round(base_mae, 2))
print("Selected:", road_choice)

if road_choice == "Random Forest":
    future_road_values = list(road_values)
    future_road = []

    for step in range(1, 4):
        year = int(road_years[-1] + step)

        features = [[
            future_road_values[-1],
            future_road_values[-2],
            future_road_values[-3],
            year
        ]]

        prediction = max(
            0, float(road_model.predict(features)[0])
        )

        future_road_values.append(prediction)
        future_road.append(prediction)

    joblib.dump(
        road_model,
        MODELS / "selected_road_random_forest.joblib"
    )
else:
    future_road = [float(road_values[-1])] * 3

road_forecast = pd.DataFrame({
    "Year": [
        int(road_years[-1] + 1),
        int(road_years[-1] + 2),
        int(road_years[-1] + 3)
    ],
    "Forecast Accidents": future_road,
    "Selected Method": road_choice
})

road_forecast.to_csv(
    SELECTED / "selected_road_forecast.csv", index=False
)


# ---------------------------------------------------------
# 4. SAVE MODEL SELECTION RESULTS
# ---------------------------------------------------------

evaluation = pd.DataFrame(results)

evaluation.to_csv(
    SELECTED / "model_selection_evaluation.csv",
    index=False
)

print("\n4. FINAL MODEL SELECTION")
print("-" * 65)
print(evaluation.to_string(index=False))


# ---------------------------------------------------------
# 5. GENERATE FORECAST CHARTS
# ---------------------------------------------------------

plt.figure(figsize=(11, 5))
plt.plot(
    metro_data["Month"],
    metro_data["Total Passenger Flow"],
    label="Historical"
)
plt.plot(
    metro_forecast["Month"],
    metro_forecast["Forecast Passenger Flow"],
    marker="o",
    linestyle="--",
    label="Selected Forecast"
)
plt.title("Chennai Metro - Selected Ridership Forecast")
plt.xlabel("Month")
plt.ylabel("Passenger Flow")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(CHARTS / "selected_metro_forecast.png", dpi=200)
plt.close()

plt.figure(figsize=(10, 5))
plt.plot(
    mtc_wide["Financial_Year"],
    mtc_wide[target],
    marker="o",
    label="Historical"
)
plt.plot(
    mtc_forecast["Financial Year"],
    mtc_forecast["Forecast Passenger Demand (Lakhs)"],
    marker="o",
    linestyle="--",
    label="Selected Forecast"
)
plt.title("Chennai MTC - Selected Passenger Demand Forecast")
plt.xlabel("Financial Year")
plt.ylabel("Passengers per Day (Lakhs)")
plt.xticks(rotation=30)
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(CHARTS / "selected_mtc_forecast.png", dpi=200)
plt.close()

plt.figure(figsize=(10, 5))
plt.plot(
    road_data["Year"],
    road_data["Total_Accidents"],
    label="Historical"
)
plt.plot(
    road_forecast["Year"],
    road_forecast["Forecast Accidents"],
    marker="o",
    linestyle="--",
    label="Selected Forecast"
)
plt.title("Chennai - Selected Road Accident Forecast")
plt.xlabel("Year")
plt.ylabel("Reported Accidents")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(CHARTS / "selected_road_forecast.png", dpi=200)
plt.close()


# ---------------------------------------------------------
# 6. CREATE SELECTION REPORT
# ---------------------------------------------------------

report = [
    "CHENNAI URBAN MOBILITY - MODEL SELECTION REPORT",
    "=" * 60,
    "",
    evaluation.to_string(index=False),
    "",
    "SELECTED FORECAST METHODS",
    f"Metro: {metro_choice}",
    f"MTC: {mtc_choice}",
    f"Road Safety: {road_choice}",
    "",
    "IMPORTANT LIMITATIONS",
    "- MTC has only six annual observations.",
    "- Road safety forecasts are based on annual historical data.",
    "- Baseline methods may outperform complex models.",
    "- Forecasts are experimental estimates, not guaranteed outcomes.",
    "- These forecasts do not account for future policy or external changes."
]

(SELECTED / "model_selection_report.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nOUTPUTS GENERATED")
print("Selected forecasts:", len(list(SELECTED.glob("selected_*_forecast.csv"))))
print("Charts:", len(list(CHARTS.glob("*.png"))))
print("Report:", SELECTED / "model_selection_report.txt")
print("\nDAY 10 MODEL SELECTION COMPLETED")
