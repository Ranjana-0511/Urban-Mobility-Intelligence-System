
from pathlib import Path
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.inspection import permutation_importance
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "day25_model_explainability"

OUT.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DAY 25 - MODEL EXPLAINABILITY AND FEATURE IMPORTANCE")
print("=" * 70)


# ---------------------------------------------------------
# 1. RECREATE THE VALIDATED METRO HOLDOUT
# ---------------------------------------------------------

metro = pd.read_csv(DATA / "chennai_metro_cleaned.csv")

metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month").reset_index(drop=True)

metro["Previous_Value"] = metro["Total Passenger Flow"].shift(1)
metro["Lag_2"] = metro["Total Passenger Flow"].shift(2)
metro["Lag_3"] = metro["Total Passenger Flow"].shift(3)
metro["Month_Number"] = metro["Month"].dt.month
metro["Quarter"] = metro["Month"].dt.quarter

features = [
    "Previous_Value",
    "Lag_2",
    "Lag_3",
    "Month_Number",
    "Quarter"
]

data = metro.dropna(
    subset=["Previous_Value", "Lag_2", "Lag_3"]
).reset_index(drop=True)

X = data[features]
y = data["Total Passenger Flow"]

split = max(20, int(len(data) * 0.8))
split = min(split, len(data) - 1)

X_train = X.iloc[:split]
X_test = X.iloc[split:]
y_train = y.iloc[:split]
y_test = y.iloc[split:]

print(f"\nTraining records: {len(X_train)}")
print(f"Testing records: {len(X_test)}")


# ---------------------------------------------------------
# 2. TRAIN METRO RANDOM FOREST
# ---------------------------------------------------------

model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", RandomForestRegressor(
        n_estimators=200,
        max_depth=3,
        min_samples_leaf=2,
        random_state=42
    ))
])

model.fit(X_train, y_train)

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))

print("\nMETRO RANDOM FOREST")
print(f"MAE: {mae:,.2f}")
print(f"RMSE: {rmse:,.2f}")


# ---------------------------------------------------------
# 3. BUILT-IN FEATURE IMPORTANCE
# ---------------------------------------------------------

rf = model.named_steps["model"]

importance = pd.DataFrame({
    "Feature": features,
    "Importance": rf.feature_importances_
}).sort_values(
    "Importance",
    ascending=False
)

importance.to_csv(
    OUT / "metro_feature_importance.csv",
    index=False
)

print("\nFEATURE IMPORTANCE")
print(importance.to_string(index=False))

plt.figure(figsize=(10, 6))
plt.barh(
    importance["Feature"][::-1],
    importance["Importance"][::-1]
)
plt.title("Metro Random Forest - Feature Importance")
plt.xlabel("Importance")
plt.tight_layout()
plt.savefig(
    OUT / "metro_feature_importance.png",
    dpi=300
)
plt.close()


# ---------------------------------------------------------
# 4. PERMUTATION IMPORTANCE
# ---------------------------------------------------------

permutation = permutation_importance(
    model,
    X_test,
    y_test,
    n_repeats=30,
    random_state=42,
    scoring="neg_mean_absolute_error"
)

permutation_df = pd.DataFrame({
    "Feature": features,
    "Importance_Mean": permutation.importances_mean,
    "Importance_Std": permutation.importances_std
}).sort_values(
    "Importance_Mean",
    ascending=False
)

permutation_df.to_csv(
    OUT / "metro_permutation_importance.csv",
    index=False
)

plt.figure(figsize=(10, 6))
plt.barh(
    permutation_df["Feature"][::-1],
    permutation_df["Importance_Mean"][::-1],
    xerr=permutation_df["Importance_Std"][::-1]
)
plt.axvline(0, linestyle="--")
plt.title("Metro - Permutation Importance")
plt.xlabel("Decrease in model score when shuffled")
plt.tight_layout()
plt.savefig(
    OUT / "metro_permutation_importance.png",
    dpi=300
)
plt.close()


# ---------------------------------------------------------
# 5. ACTUAL VS PREDICTED
# ---------------------------------------------------------

comparison = pd.DataFrame({
    "Month": data["Month"].iloc[split:].values,
    "Actual_Ridership": y_test.values,
    "Predicted_Ridership": predictions,
    "Previous_Month_Ridership": X_test["Previous_Value"].values
})

comparison.to_csv(
    OUT / "metro_actual_vs_predicted.csv",
    index=False
)

plt.figure(figsize=(12, 6))
plt.plot(
    comparison["Month"],
    comparison["Actual_Ridership"],
    marker="o",
    label="Actual"
)
plt.plot(
    comparison["Month"],
    comparison["Predicted_Ridership"],
    marker="o",
    label="Random Forest"
)
plt.plot(
    comparison["Month"],
    comparison["Previous_Month_Ridership"],
    linestyle="--",
    label="Persistence baseline"
)
plt.title("Metro Ridership - Actual vs Predicted")
plt.xlabel("Month")
plt.ylabel("Passenger Flow")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(
    OUT / "metro_actual_vs_predicted.png",
    dpi=300
)
plt.close()


# ---------------------------------------------------------
# 6. MODEL COMPARISON CHART
# ---------------------------------------------------------

comparison_models = pd.read_csv(
    ROOT / "outputs" / "day24_advanced_machine_learning"
    / "leakage_free_model_comparison.csv"
)

comparison_models.to_csv(
    OUT / "all_domain_model_comparison.csv",
    index=False
)

plt.figure(figsize=(10, 6))

for domain in comparison_models["Domain"].unique():
    subset = comparison_models[
        comparison_models["Domain"] == domain
    ]
    plt.bar(
        subset["Model"] + " - " + domain,
        subset["MAE"]
    )

plt.title("Model MAE Comparison Across Mobility Domains")
plt.ylabel("Mean Absolute Error")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(
    OUT / "model_mae_comparison.png",
    dpi=300
)
plt.close()


# ---------------------------------------------------------
# 7. EXPLAINABILITY REPORT
# ---------------------------------------------------------

top_feature = importance.iloc[0]["Feature"]
top_value = importance.iloc[0]["Importance"]

report = f"""
DAY 25 - MODEL EXPLAINABILITY REPORT
====================================

MODEL:
Metro Random Forest Regressor

EVALUATION:
Training records: {len(X_train)}
Testing records: {len(X_test)}
MAE: {mae:.2f}
RMSE: {rmse:.2f}

TOP BUILT-IN FEATURE:
{top_feature}
Importance: {top_value:.4f}

INTERPRETATION:
Feature importance describes how the trained model
used its inputs. It does not establish causation.

Permutation importance measures the effect of shuffling
each feature on holdout performance. With a small holdout
set and correlated lag variables, interpret it cautiously.

The Metro model improved over the persistence baseline
in the previous chronological evaluation, but more
historical data and rolling-origin validation are needed.

MTC and Road Safety machine-learning models did not
outperform their persistence baselines. Their feature
importance should not be presented as validated predictive
drivers.

OUTPUTS:
{OUT}
"""

(OUT / "day25_explainability_report.txt").write_text(
    report,
    encoding="utf-8"
)

print("\n" + "=" * 70)
print("DAY 25 EXPLAINABILITY COMPLETED")
print("=" * 70)
print(f"Outputs saved to: {OUT}")
