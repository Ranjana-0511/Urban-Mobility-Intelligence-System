
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
OUTPUT = ROOT / "outputs" / "day23_feature_engineering"

OUTPUT.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("DAY 23 - ADVANCED MOBILITY FEATURE ENGINEERING")
print("=" * 65)


# ---------------------------------------------------------
# 1. METRO RIDERSHIP FEATURES
# ---------------------------------------------------------

metro = pd.read_csv(DATA / "chennai_metro_cleaned.csv")
metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month").reset_index(drop=True)

metro["Ridership_Lag_1"] = metro["Total Passenger Flow"].shift(1)
metro["Ridership_Lag_2"] = metro["Total Passenger Flow"].shift(2)
metro["Ridership_Lag_3"] = metro["Total Passenger Flow"].shift(3)

metro["Ridership_MoM_Change"] = (
    metro["Total Passenger Flow"].diff()
)

metro["Ridership_MoM_Growth_Pct"] = (
    metro["Total Passenger Flow"].pct_change() * 100
)

metro["Ridership_Rolling_3M_Avg"] = (
    metro["Total Passenger Flow"]
    .rolling(window=3, min_periods=2)
    .mean()
)

metro["Ridership_Rolling_6M_Avg"] = (
    metro["Total Passenger Flow"]
    .rolling(window=6, min_periods=3)
    .mean()
)

metro["Month_Number"] = metro["Month"].dt.month
metro["Quarter"] = metro["Month"].dt.quarter
metro["Year"] = metro["Month"].dt.year

metro["Season"] = metro["Month_Number"].map({
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Summer", 4: "Summer", 5: "Summer",
    6: "Monsoon", 7: "Monsoon", 8: "Monsoon",
    9: "Post-Monsoon", 10: "Post-Monsoon",
    11: "Post-Monsoon"
})

metro["Above_3M_Rolling_Avg"] = (
    metro["Total Passenger Flow"]
    > metro["Ridership_Rolling_3M_Avg"]
)

metro.to_csv(
    OUTPUT / "metro_engineered_features.csv",
    index=False
)


# ---------------------------------------------------------
# 2. MTC BUS PERFORMANCE FEATURES
# ---------------------------------------------------------

mtc = pd.read_csv(DATA / "chennai_mtc_cleaned.csv")

mtc_pivot = mtc.pivot_table(
    index="Financial_Year",
    columns="Item",
    values="Value",
    aggfunc="first"
).reset_index()

mtc_pivot["Financial_Year_Start"] = (
    mtc_pivot["Financial_Year"].str.extract(r"(\d{4})")[0].astype(int)
)

mtc_pivot = mtc_pivot.sort_values(
    "Financial_Year_Start"
).reset_index(drop=True)

def find_column(data, keyword):
    matches = [
        column for column in data.columns
        if keyword in column.upper()
    ]
    if not matches:
        raise ValueError(
            f"Required MTC indicator not found: {keyword}"
        )
    return matches[0]


fleet_col = find_column(mtc_pivot, "TOTAL FLEET")
passenger_col = find_column(mtc_pivot, "PASSENGER/DAY")
utilization_col = find_column(mtc_pivot, "FLEET UTILIZATION")
occupancy_col = find_column(mtc_pivot, "OCCUPANCY")
efficiency_col = find_column(mtc_pivot, "KM EFFICIENCY")

for column, prefix in [
    (fleet_col, "Fleet"),
    (passenger_col, "Passenger_Demand"),
    (utilization_col, "Fleet_Utilization"),
    (occupancy_col, "Occupancy"),
    (efficiency_col, "KM_Efficiency")
]:
    mtc_pivot[f"{prefix}_YoY_Change"] = (
        mtc_pivot[column].diff()
    )
    mtc_pivot[f"{prefix}_YoY_Growth_Pct"] = (
        mtc_pivot[column].pct_change() * 100
    )

mtc_pivot["Passengers_Per_Bus"] = (
    mtc_pivot[passenger_col] * 100000
    / mtc_pivot[fleet_col].replace(0, np.nan)
)

mtc_pivot["Utilization_Occupancy_Gap"] = (
    mtc_pivot[utilization_col]
    - mtc_pivot[occupancy_col]
)

mtc_pivot.to_csv(
    OUTPUT / "mtc_engineered_features.csv",
    index=False
)


# ---------------------------------------------------------
# 3. ROAD SAFETY FEATURES
# ---------------------------------------------------------

road = pd.read_csv(DATA / "chennai_road_crashes_cleaned.csv")
road = road.sort_values("Year").reset_index(drop=True)

road["Accidents_Lag_1"] = road["Total_Accidents"].shift(1)

road["Accidents_YoY_Change"] = (
    road["Total_Accidents"].diff()
)

road["Accidents_YoY_Growth_Pct"] = (
    road["Total_Accidents"].pct_change() * 100
)

road["Fatality_Rate_Per_100_Accidents"] = (
    road["Fatal_Killed"]
    / road["Total_Accidents"].replace(0, np.nan)
    * 100
)

road["Grievous_Injury_Share_Pct"] = (
    road["Grievous_Injury_Accidents"]
    / road["Total_Accidents"].replace(0, np.nan)
    * 100
)

road["Minor_Injury_Share_Pct"] = (
    road["Minor_Injury_Accidents"]
    / road["Total_Accidents"].replace(0, np.nan)
    * 100
)

road["Non_Injury_Share_Pct"] = (
    road["Non_Injury_Accidents"]
    / road["Total_Accidents"].replace(0, np.nan)
    * 100
)

road["Accidents_Rolling_3Y_Avg"] = (
    road["Total_Accidents"]
    .rolling(window=3, min_periods=2)
    .mean()
)

road["Fatalities_Rolling_3Y_Avg"] = (
    road["Fatal_Killed"]
    .rolling(window=3, min_periods=2)
    .mean()
)

road["Accidents_Above_Rolling_Avg"] = (
    road["Total_Accidents"]
    > road["Accidents_Rolling_3Y_Avg"]
)

road.to_csv(
    OUTPUT / "road_safety_engineered_features.csv",
    index=False
)


# ---------------------------------------------------------
# 4. FEATURE SUMMARY
# ---------------------------------------------------------

summary = pd.DataFrame([
    {
        "Domain": "Metro",
        "Source_Rows": len(metro),
        "Engineered_Features": 12,
        "Output_File": "metro_engineered_features.csv"
    },
    {
        "Domain": "MTC Bus",
        "Source_Rows": len(mtc_pivot),
        "Engineered_Features": 12,
        "Output_File": "mtc_engineered_features.csv"
    },
    {
        "Domain": "Road Safety",
        "Source_Rows": len(road),
        "Engineered_Features": 10,
        "Output_File": "road_safety_engineered_features.csv"
    }
])

summary.to_csv(
    OUTPUT / "feature_engineering_summary.csv",
    index=False
)

report = f"""
DAY 23 - ADVANCED MOBILITY FEATURE ENGINEERING REPORT

METRO
Source records: {len(metro)}
Features created: lag values, growth, rolling averages,
calendar attributes and seasonal categories.

MTC BUS
Source annual records: {len(mtc_pivot)}
Features created: year-over-year changes, growth rates,
passengers per bus and utilization-occupancy gap.

ROAD SAFETY
Source annual records: {len(road)}
Features created: lag values, growth, fatality rates,
injury shares and rolling averages.

DATA QUALITY NOTES
- Original source records are preserved.
- Lag and growth features are naturally missing for
  the earliest observations.
- Missing source values are not treated as zero.
- Road safety source discrepancies remain unchanged.
- These features are analytical inputs, not causal claims.

OUTPUT LOCATION:
{OUTPUT}
"""

(OUTPUT / "day23_feature_engineering_report.txt").write_text(
    report,
    encoding="utf-8"
)

print("\nFEATURE ENGINEERING COMPLETED")
print(summary.to_string(index=False))
print(f"\nOutputs saved to: {OUTPUT}")
