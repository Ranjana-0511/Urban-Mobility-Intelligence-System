
from pathlib import Path
import warnings
import joblib
import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "day24_advanced_machine_learning"
MODEL_DIR = ROOT / "models" / "day24"

OUT.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("DAY 24 - LEAKAGE-FREE MOBILITY MODEL VALIDATION")
print("=" * 65)

results = []
predictions = []

MODELS = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(
        n_estimators=200, max_depth=3,
        min_samples_leaf=2, random_state=42
    ),
    "Extra Trees": ExtraTreesRegressor(
        n_estimators=200, max_depth=3,
        min_samples_leaf=2, random_state=42
    )
}


def evaluate(domain, data, target, features, minimum_train):
    data = data.copy()
    data = data.replace([np.inf, -np.inf], np.nan)
    data = data.dropna(subset=[target]).reset_index(drop=True)

    X = data[features].apply(pd.to_numeric, errors="coerce")
    y = pd.to_numeric(data[target], errors="coerce")

    valid = y.notna()
    X = X.loc[valid].reset_index(drop=True)
    y = y.loc[valid].reset_index(drop=True)

    if len(data) < minimum_train + 1:
        print(f"\n{domain}: Not enough records.")
        return

    split = max(minimum_train, int(len(data) * 0.8))
    split = min(split, len(data) - 1)

    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    # Persistence baseline: predict the previous period's value.
    baseline = X_test["Previous_Value"].to_numpy()

    baseline_mae = mean_absolute_error(y_test, baseline)
    baseline_rmse = np.sqrt(mean_squared_error(y_test, baseline))

    print(f"\n{domain}")
    print("-" * 55)
    print(f"Training records: {len(X_train)}")
    print(f"Testing records: {len(X_test)}")
    print(
        f"Persistence baseline: MAE={baseline_mae:.2f}, "
        f"RMSE={baseline_rmse:.2f}"
    )

    for name, estimator in MODELS.items():
        pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", estimator)
        ])

        pipeline.fit(X_train, y_train)
        predicted = pipeline.predict(X_test)

        mae = mean_absolute_error(y_test, predicted)
        rmse = np.sqrt(mean_squared_error(y_test, predicted))
        r2 = (
            r2_score(y_test, predicted)
            if len(y_test) >= 2 else np.nan
        )

        improvement = (
            (baseline_mae - mae) / baseline_mae * 100
            if baseline_mae != 0 else np.nan
        )

        results.append({
            "Domain": domain,
            "Model": name,
            "Training_Records": len(X_train),
            "Testing_Records": len(X_test),
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
            "Baseline_MAE": baseline_mae,
            "Baseline_RMSE": baseline_rmse,
            "Improvement_vs_Baseline_Pct": improvement
        })

        for i in range(len(y_test)):
            predictions.append({
                "Domain": domain,
                "Model": name,
                "Actual": y_test.iloc[i],
                "Predicted": predicted[i],
                "Baseline_Prediction": baseline[i]
            })

        print(
            f"{name}: MAE={mae:.2f}, RMSE={rmse:.2f}, "
            f"R2={r2:.4f}, Improvement={improvement:.2f}%"
        )

        # Save a final model fitted on all available records.
        final_model = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", estimator)
        ])
        final_model.fit(X, y)

        joblib.dump(
            {
                "pipeline": final_model,
                "features": features,
                "target": target,
                "domain": domain
            },
            MODEL_DIR / f"{domain.lower().replace(' ', '_')}_{name.lower().replace(' ', '_')}.joblib"
        )


# ---------------------------------------------------------
# 1. METRO: Predict current month using previous months
# ---------------------------------------------------------

metro = pd.read_csv(
    RAW / "chennai_metro_cleaned.csv"
)

metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month").reset_index(drop=True)

metro["Previous_Value"] = metro["Total Passenger Flow"].shift(1)
metro["Lag_2"] = metro["Total Passenger Flow"].shift(2)
metro["Lag_3"] = metro["Total Passenger Flow"].shift(3)

metro["Month_Number"] = metro["Month"].dt.month
metro["Quarter"] = metro["Month"].dt.quarter

metro_model_data = metro.dropna(
    subset=["Previous_Value", "Lag_2", "Lag_3"]
).copy()

evaluate(
    "Metro",
    metro_model_data,
    "Total Passenger Flow",
    ["Previous_Value", "Lag_2", "Lag_3", "Month_Number", "Quarter"],
    20
)


# ---------------------------------------------------------
# 2. MTC: Predict passenger demand using previous year
# ---------------------------------------------------------

mtc = pd.read_csv(
    RAW / "chennai_mtc_cleaned.csv"
)

mtc_wide = mtc.pivot_table(
    index="Financial_Year",
    columns="Item",
    values="Value",
    aggfunc="first"
).reset_index()

mtc_wide["Year"] = (
    mtc_wide["Financial_Year"]
    .str.extract(r"(\d{4})")[0].astype(int)
)

mtc_wide = mtc_wide.sort_values("Year").reset_index(drop=True)


def find_mtc_column(keyword):
    matches = [
        c for c in mtc_wide.columns
        if keyword in c.upper()
    ]
    if not matches:
        raise ValueError(f"MTC column not found: {keyword}")
    return matches[0]


passenger_col = find_mtc_column("PASSENGER/DAY")
fleet_col = find_mtc_column("TOTAL FLEET")
util_col = find_mtc_column("FLEET UTILIZATION")
occupancy_col = find_mtc_column("OCCUPANCY")
efficiency_col = find_mtc_column("KM EFFICIENCY")

mtc_wide["Previous_Value"] = mtc_wide[passenger_col].shift(1)
mtc_wide["Previous_Fleet"] = mtc_wide[fleet_col].shift(1)
mtc_wide["Previous_Utilization"] = mtc_wide[util_col].shift(1)
mtc_wide["Previous_Occupancy"] = mtc_wide[occupancy_col].shift(1)
mtc_wide["Previous_Efficiency"] = mtc_wide[efficiency_col].shift(1)

mtc_model_data = mtc_wide.dropna(
    subset=["Previous_Value"]
).copy()

evaluate(
    "MTC Bus",
    mtc_model_data,
    passenger_col,
    [
        "Previous_Value",
        "Previous_Fleet",
        "Previous_Utilization",
        "Previous_Occupancy",
        "Previous_Efficiency"
    ],
    3
)


# ---------------------------------------------------------
# 3. ROAD SAFETY: Predict accidents using past years
# ---------------------------------------------------------

road = pd.read_csv(
    RAW / "chennai_road_crashes_cleaned.csv"
)

road = road.sort_values("Year").reset_index(drop=True)

road["Previous_Value"] = road["Total_Accidents"].shift(1)
road["Lag_2"] = road["Total_Accidents"].shift(2)
road["Lag_3"] = road["Total_Accidents"].shift(3)

road_model_data = road.dropna(
    subset=["Previous_Value", "Lag_2", "Lag_3"]
).copy()

evaluate(
    "Road Safety",
    road_model_data,
    "Total_Accidents",
    ["Previous_Value", "Lag_2", "Lag_3", "Year"],
    15
)


# ---------------------------------------------------------
# 4. EXPORT RESULTS
# ---------------------------------------------------------

results_df = pd.DataFrame(results)
predictions_df = pd.DataFrame(predictions)

results_df.to_csv(
    OUT / "leakage_free_model_comparison.csv",
    index=False
)

predictions_df.to_csv(
    OUT / "leakage_free_predictions.csv",
    index=False
)

if not results_df.empty:
    best = (
        results_df.sort_values("MAE")
        .groupby("Domain")
        .first()
        .reset_index()
    )

    best.to_csv(
        OUT / "leakage_free_best_models.csv",
        index=False
    )

report = [
    "DAY 24 - LEAKAGE-FREE MODEL VALIDATION",
    "=" * 60,
    "",
    "Features use previous-period information only.",
    "Persistence baseline predicts the previous period value.",
    "Chronological holdout evaluation is used.",
    "Small samples require caution, especially for MTC.",
    "",
    results_df.to_string(index=False)
]

(OUT / "leakage_free_model_report.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\n" + "=" * 65)
print("LEAKAGE-FREE MODEL VALIDATION COMPLETED")
print(f"Models evaluated: {len(results_df)}")
print(f"Results saved to: {OUT}")
print(f"Models saved to: {MODEL_DIR}")
