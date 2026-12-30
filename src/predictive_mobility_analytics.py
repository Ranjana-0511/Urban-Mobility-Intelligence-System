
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

# ---------------------------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

METRO_FILE = ROOT / "data/processed/chennai_metro_cleaned.csv"
MTC_FILE = ROOT / "data/processed/chennai_mtc_cleaned.csv"
ROAD_FILE = ROOT / "data/processed/chennai_road_crashes_cleaned.csv"

OUTPUT = ROOT / "outputs/day10_predictive_analytics"
CHARTS = OUTPUT / "charts"
PREDICTIONS = OUTPUT / "predictions"
MODELS = OUTPUT / "models"

for folder in [CHARTS, PREDICTIONS, MODELS]:
    folder.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("CHENNAI URBAN MOBILITY - PREDICTIVE ANALYTICS")
print("=" * 65)

# ---------------------------------------------------------
# 2. LOAD DATA
# ---------------------------------------------------------

metro = pd.read_csv(METRO_FILE)
mtc = pd.read_csv(MTC_FILE)
road = pd.read_csv(ROAD_FILE)

metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month").reset_index(drop=True)

road["Year"] = pd.to_numeric(road["Year"])
road = road.sort_values("Year").reset_index(drop=True)

print("\nDATASETS LOADED")
print("-" * 65)
print("Metro records      :", len(metro))
print("MTC records        :", len(mtc))
print("Road safety records:", len(road))


# ---------------------------------------------------------
# 3. COMMON EVALUATION FUNCTION
# ---------------------------------------------------------

def evaluate(actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))

    return mae, rmse


evaluation_results = []


# ---------------------------------------------------------
# 4. METRO RIDERSHIP FORECASTING
# ---------------------------------------------------------

print("\n1. METRO RIDERSHIP FORECASTING")
print("-" * 65)

metro_data = metro[["Month", "Total Passenger Flow"]].copy()
metro_data["Total Passenger Flow"] = pd.to_numeric(
    metro_data["Total Passenger Flow"], errors="coerce"
)
metro_data = metro_data.dropna().reset_index(drop=True)

values = metro_data["Total Passenger Flow"].tolist()
dates = metro_data["Month"].tolist()

metro_features = []
metro_targets = []
metro_target_dates = []
metro_baseline = []

for i in range(12, len(values)):
    current_date = dates[i]

    metro_features.append([
        values[i - 1],
        values[i - 2],
        values[i - 3],
        values[i - 12],
        np.mean(values[i - 3:i]),
        current_date.month,
        current_date.year
    ])

    metro_targets.append(values[i])
    metro_target_dates.append(current_date)
    metro_baseline.append(values[i - 12])

X_metro = np.array(metro_features)
y_metro = np.array(metro_targets)
metro_target_dates = pd.to_datetime(metro_target_dates)
metro_baseline = np.array(metro_baseline)

split = len(X_metro) - 8

X_train = X_metro[:split]
X_test = X_metro[split:]
y_train = y_metro[:split]
y_test = y_metro[split:]

metro_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=5,
    min_samples_leaf=2,
    random_state=42
)

metro_model.fit(X_train, y_train)
metro_test_predictions = metro_model.predict(X_test)

metro_base_test = metro_baseline[split:]

mae, rmse = evaluate(y_test, metro_test_predictions)
base_mae, base_rmse = evaluate(y_test, metro_base_test)

evaluation_results.append({
    "Model": "Metro Random Forest",
    "Target": "Monthly Passenger Flow",
    "Test Records": len(y_test),
    "MAE": mae,
    "RMSE": rmse,
    "Baseline MAE": base_mae,
    "Baseline RMSE": base_rmse
})

print("Training records:", len(X_train))
print("Testing records :", len(X_test))
print(f"Model MAE        : {mae:,.2f}")
print(f"Model RMSE       : {rmse:,.2f}")
print(f"Seasonal baseline MAE: {base_mae:,.2f}")

# Save metro test predictions

metro_test_output = pd.DataFrame({
    "Month": metro_target_dates[split:].values,
    "Actual Passenger Flow": y_test,
    "Predicted Passenger Flow": metro_test_predictions,
    "Seasonal Baseline": metro_base_test
})

metro_test_output.to_csv(
    PREDICTIONS / "metro_test_predictions.csv", index=False
)

# Recursive six-month forecast

future_metro_values = values.copy()
future_metro_dates = []
future_metro_predictions = []

last_date = dates[-1]

for step in range(1, 7):
    future_date = last_date + pd.DateOffset(months=step)

    features = [[
        future_metro_values[-1],
        future_metro_values[-2],
        future_metro_values[-3],
        future_metro_values[-12],
        np.mean(future_metro_values[-3:]),
        future_date.month,
        future_date.year
    ]]

    prediction = max(0, float(metro_model.predict(features)[0]))

    future_metro_values.append(prediction)
    future_metro_dates.append(future_date)
    future_metro_predictions.append(prediction)

metro_forecast = pd.DataFrame({
    "Month": future_metro_dates,
    "Forecast Passenger Flow": future_metro_predictions
})

metro_forecast.to_csv(
    PREDICTIONS / "metro_future_forecast.csv", index=False
)

joblib.dump(metro_model, MODELS / "metro_random_forest.joblib")

plt.figure(figsize=(12, 5))
plt.plot(
    metro_data["Month"],
    metro_data["Total Passenger Flow"],
    label="Historical Ridership"
)
plt.plot(
    metro_forecast["Month"],
    metro_forecast["Forecast Passenger Flow"],
    marker="o",
    linestyle="--",
    label="6-Month Forecast"
)
plt.title("Chennai Metro - Passenger Ridership Forecast")
plt.xlabel("Month")
plt.ylabel("Passenger Flow")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(CHARTS / "metro_ridership_forecast.png", dpi=200)
plt.close()


# ---------------------------------------------------------
# 5. MTC PASSENGER DEMAND FORECASTING
# ---------------------------------------------------------

print("\n2. MTC PASSENGER DEMAND FORECASTING")
print("-" * 65)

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

X = mtc_wide[["Year_Index"]].values
y = mtc_wide[target].values

mtc_split = len(mtc_wide) - 2

X_train = X[:mtc_split]
X_test = X[mtc_split:]
y_train = y[:mtc_split]
y_test = y[mtc_split:]

mtc_model = LinearRegression()
mtc_model.fit(X_train, y_train)

mtc_test_predictions = np.maximum(0, mtc_model.predict(X_test))
mtc_baseline = np.repeat(y_train[-1], len(y_test))

mae, rmse = evaluate(y_test, mtc_test_predictions)
base_mae, base_rmse = evaluate(y_test, mtc_baseline)

evaluation_results.append({
    "Model": "MTC Linear Regression",
    "Target": "Daily Passenger Demand (Lakhs)",
    "Test Records": len(y_test),
    "MAE": mae,
    "RMSE": rmse,
    "Baseline MAE": base_mae,
    "Baseline RMSE": base_rmse
})

print("Training records:", len(X_train))
print("Testing records :", len(X_test))
print(f"Model MAE        : {mae:.2f} lakh")
print(f"Model RMSE       : {rmse:.2f} lakh")
print(f"Baseline MAE     : {base_mae:.2f} lakh")

mtc_test_output = pd.DataFrame({
    "Financial Year": mtc_wide["Financial_Year"].iloc[mtc_split:].values,
    "Actual Passenger Demand (Lakhs)": y_test,
    "Predicted Passenger Demand (Lakhs)": mtc_test_predictions,
    "Baseline Prediction (Lakhs)": mtc_baseline
})

mtc_test_output.to_csv(
    PREDICTIONS / "mtc_test_predictions.csv", index=False
)

# Forecast next two financial years

future_mtc_indices = np.array([
    [len(mtc_wide)],
    [len(mtc_wide) + 1]
])

future_mtc_predictions = np.maximum(
    0, mtc_model.predict(future_mtc_indices)
)

last_fy_start = int(str(mtc_wide["Financial_Year"].iloc[-1])[:4])

mtc_forecast = pd.DataFrame({
    "Financial Year": [
        f"{last_fy_start + 1}-{str(last_fy_start + 2)[-2:]}",
        f"{last_fy_start + 2}-{str(last_fy_start + 3)[-2:]}"
    ],
    "Forecast Passenger Demand (Lakhs)": future_mtc_predictions
})

mtc_forecast.to_csv(
    PREDICTIONS / "mtc_future_forecast.csv", index=False
)

joblib.dump(mtc_model, MODELS / "mtc_linear_regression.joblib")

plt.figure(figsize=(10, 5))
plt.plot(
    mtc_wide["Financial_Year"],
    mtc_wide[target],
    marker="o",
    label="Historical Demand"
)
plt.plot(
    mtc_forecast["Financial Year"],
    mtc_forecast["Forecast Passenger Demand (Lakhs)"],
    marker="o",
    linestyle="--",
    label="Forecast Demand"
)
plt.title("Chennai MTC - Passenger Demand Forecast")
plt.xlabel("Financial Year")
plt.ylabel("Passengers per Day (Lakhs)")
plt.xticks(rotation=30)
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(CHARTS / "mtc_demand_forecast.png", dpi=200)
plt.close()


# ---------------------------------------------------------
# 6. ROAD ACCIDENT FORECASTING
# ---------------------------------------------------------

print("\n3. ROAD ACCIDENT FORECASTING")
print("-" * 65)

road_data = road[["Year", "Total_Accidents"]].copy()
road_data["Total_Accidents"] = pd.to_numeric(
    road_data["Total_Accidents"], errors="coerce"
)
road_data = road_data.dropna().reset_index(drop=True)

road_values = road_data["Total_Accidents"].tolist()
road_years = road_data["Year"].astype(int).tolist()

road_features = []
road_targets = []
road_baseline = []

for i in range(3, len(road_values)):
    road_features.append([
        road_values[i - 1],
        road_values[i - 2],
        road_values[i - 3],
        road_years[i]
    ])
    road_targets.append(road_values[i])
    road_baseline.append(road_values[i - 1])

X_road = np.array(road_features)
y_road = np.array(road_targets)
road_baseline = np.array(road_baseline)

road_split = len(X_road) - 5

X_train = X_road[:road_split]
X_test = X_road[road_split:]
y_train = y_road[:road_split]
y_test = y_road[road_split:]

road_model = RandomForestRegressor(
    n_estimators=300,
    max_depth=4,
    min_samples_leaf=2,
    random_state=42
)

road_model.fit(X_train, y_train)
road_test_predictions = np.maximum(0, road_model.predict(X_test))

road_base_test = road_baseline[road_split:]

mae, rmse = evaluate(y_test, road_test_predictions)
base_mae, base_rmse = evaluate(y_test, road_base_test)

evaluation_results.append({
    "Model": "Road Safety Random Forest",
    "Target": "Annual Accident Total",
    "Test Records": len(y_test),
    "MAE": mae,
    "RMSE": rmse,
    "Baseline MAE": base_mae,
    "Baseline RMSE": base_rmse
})

print("Training records:", len(X_train))
print("Testing records :", len(X_test))
print(f"Model MAE        : {mae:,.2f}")
print(f"Model RMSE       : {rmse:,.2f}")
print(f"Baseline MAE     : {base_mae:,.2f}")

road_test_output = pd.DataFrame({
    "Year": road_years[3 + road_split:],
    "Actual Accidents": y_test,
    "Predicted Accidents": road_test_predictions,
    "Baseline Prediction": road_base_test
})

road_test_output.to_csv(
    PREDICTIONS / "road_test_predictions.csv", index=False
)

# Recursive three-year forecast

future_road_values = road_values.copy()
future_road_years = []
future_road_predictions = []

last_year = road_years[-1]

for step in range(1, 4):
    future_year = last_year + step

    features = [[
        future_road_values[-1],
        future_road_values[-2],
        future_road_values[-3],
        future_year
    ]]

    prediction = max(0, float(road_model.predict(features)[0]))

    future_road_values.append(prediction)
    future_road_years.append(future_year)
    future_road_predictions.append(prediction)

road_forecast = pd.DataFrame({
    "Year": future_road_years,
    "Forecast Accidents": future_road_predictions
})

road_forecast.to_csv(
    PREDICTIONS / "road_future_forecast.csv", index=False
)

joblib.dump(road_model, MODELS / "road_random_forest.joblib")

plt.figure(figsize=(11, 5))
plt.plot(
    road_data["Year"],
    road_data["Total_Accidents"],
    label="Historical Accidents"
)
plt.plot(
    road_forecast["Year"],
    road_forecast["Forecast Accidents"],
    marker="o",
    linestyle="--",
    label="3-Year Forecast"
)
plt.title("Chennai - Annual Road Accident Forecast")
plt.xlabel("Year")
plt.ylabel("Reported Accidents")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(CHARTS / "road_accident_forecast.png", dpi=200)
plt.close()


# ---------------------------------------------------------
# 7. MODEL EVALUATION SUMMARY
# ---------------------------------------------------------

evaluation_df = pd.DataFrame(evaluation_results)

evaluation_df["Better Than Baseline"] = (
    evaluation_df["MAE"] < evaluation_df["Baseline MAE"]
)

evaluation_df.to_csv(
    OUTPUT / "model_evaluation.csv", index=False
)

print("\n4. MODEL EVALUATION SUMMARY")
print("-" * 65)
print(evaluation_df.to_string(index=False))

# ---------------------------------------------------------
# 8. SAVE FORECAST SUMMARY
# ---------------------------------------------------------

summary_path = OUTPUT / "predictive_analytics_report.txt"

with open(summary_path, "w", encoding="utf-8") as file:
    file.write("CHENNAI URBAN MOBILITY - PREDICTIVE ANALYTICS\n")
    file.write("=" * 60 + "\n\n")

    file.write("MODEL EVALUATION\n")
    file.write(evaluation_df.to_string(index=False))
    file.write("\n\n")

    file.write("METRO SIX-MONTH FORECAST\n")
    file.write(metro_forecast.to_string(index=False))
    file.write("\n\n")

    file.write("MTC TWO-YEAR FORECAST\n")
    file.write(mtc_forecast.to_string(index=False))
    file.write("\n\n")

    file.write("ROAD SAFETY THREE-YEAR FORECAST\n")
    file.write(road_forecast.to_string(index=False))
    file.write("\n\n")

    file.write(
        "IMPORTANT LIMITATIONS\n"
        "- Forecasts are experimental estimates, not guaranteed outcomes.\n"
        "- MTC has only six annual observations; its model is highly limited.\n"
        "- Metro and road models use historical lag-based features.\n"
        "- Model performance is evaluated on chronological holdout data.\n"
        "- Lower MAE than the baseline indicates better holdout performance.\n"
        "- Historical data quality and external factors can affect forecasts.\n"
    )

print("\n5. OUTPUT GENERATION")
print("-" * 65)
print("Evaluation file :", OUTPUT / "model_evaluation.csv")
print("Forecast report :", summary_path)
print("Charts generated:", len(list(CHARTS.glob("*.png"))))
print("Models saved    :", len(list(MODELS.glob("*.joblib"))))
print("Prediction files:", len(list(PREDICTIONS.glob("*.csv"))))

print("\n" + "=" * 65)
print("DAY 10 PREDICTIVE ANALYTICS COMPLETED")
print("=" * 65)
print("Output directory:", OUTPUT)
