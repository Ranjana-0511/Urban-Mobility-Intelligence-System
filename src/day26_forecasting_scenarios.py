
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "day26_forecasting_scenarios"

OUT.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DAY 26 - FORECASTING AND SCENARIO ANALYSIS")
print("=" * 70)

# ---------------------------------------------------------
# SCENARIO ASSUMPTIONS
# ---------------------------------------------------------

SCENARIOS = {
    "Optimistic": 1.10,
    "Baseline": 1.00,
    "Conservative": 0.90
}

FORECAST_PERIODS = 6


def calculate_recent_growth(series, periods=3):
    """Calculate average recent period-to-period growth."""
    values = pd.to_numeric(series, errors="coerce").dropna()

    if len(values) < 2:
        return 0.0

    growth = values.pct_change().replace(
        [np.inf, -np.inf], np.nan
    ).dropna()

    if growth.empty:
        return 0.0

    return float(growth.tail(periods).mean())


def build_scenarios(
    domain,
    latest_value,
    growth_rate,
    periods,
    period_labels,
    max_growth=0.05,
    min_growth=-0.05
):
    """
    Build scenario forecasts.

    Optimistic and conservative assumptions adjust the
    baseline growth rate. They are not statistical confidence
    intervals.
    """

    # Limit extreme extrapolation from small datasets.
    growth_rate = float(
        np.clip(growth_rate, min_growth, max_growth)
    )

    records = []

    for scenario, multiplier in SCENARIOS.items():

        if scenario == "Baseline":
            scenario_growth = growth_rate
        elif scenario == "Optimistic":
            scenario_growth = growth_rate + 0.02
        else:
            scenario_growth = growth_rate - 0.02

        for i in range(periods):

            forecast = latest_value * (
                (1 + scenario_growth) ** (i + 1)
            )

            records.append({
                "Domain": domain,
                "Period": period_labels[i],
                "Scenario": scenario,
                "Forecast": max(0, forecast),
                "Assumed_Growth_Rate": scenario_growth,
                "Scenario_Multiplier": multiplier
            })

    return pd.DataFrame(records)


# ---------------------------------------------------------
# 1. METRO RIDERSHIP SCENARIOS
# ---------------------------------------------------------

print("\n1. METRO RIDERSHIP FORECAST")

metro = pd.read_csv(DATA / "chennai_metro_cleaned.csv")

metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month")

metro_values = metro["Total Passenger Flow"].dropna()
metro_latest = float(metro_values.iloc[-1])

metro_growth = calculate_recent_growth(
    metro_values,
    periods=3
)

last_month = metro["Month"].max()

metro_labels = [
    (last_month + pd.DateOffset(months=i)).strftime("%Y-%m")
    for i in range(1, FORECAST_PERIODS + 1)
]

metro_forecast = build_scenarios(
    "Metro Ridership",
    metro_latest,
    metro_growth,
    FORECAST_PERIODS,
    metro_labels
)

print(f"Latest ridership: {metro_latest:,.0f}")
print(f"Recent average growth: {metro_growth:.2%}")


# ---------------------------------------------------------
# 2. MTC PASSENGER DEMAND SCENARIOS
# ---------------------------------------------------------

print("\n2. MTC PASSENGER DEMAND FORECAST")

mtc = pd.read_csv(DATA / "chennai_mtc_cleaned.csv")

passenger_data = mtc[
    mtc["Item"].str.contains(
        "PASSENGER/DAY",
        case=False,
        na=False
    )
].copy()

passenger_data["Value"] = pd.to_numeric(
    passenger_data["Value"],
    errors="coerce"
)

passenger_data = passenger_data.dropna(
    subset=["Value"]
).sort_values("Financial_Year")

if len(passenger_data) < 2:
    raise ValueError(
        "Insufficient MTC passenger-demand records."
    )

mtc_latest = float(passenger_data["Value"].iloc[-1])

mtc_growth = calculate_recent_growth(
    passenger_data["Value"],
    periods=3
)

last_fy = passenger_data["Financial_Year"].iloc[-1]

try:
    start_year = int(str(last_fy).split("-")[0])
except ValueError:
    start_year = 2025

mtc_labels = [
    f"FY {start_year + i}-{str((start_year + i + 1) % 100).zfill(2)}"
    for i in range(1, FORECAST_PERIODS + 1)
]

mtc_forecast = build_scenarios(
    "MTC Passenger Demand",
    mtc_latest,
    mtc_growth,
    FORECAST_PERIODS,
    mtc_labels,
    max_growth=0.05,
    min_growth=-0.05
)

print(f"Latest passenger demand: {mtc_latest:,.2f} lakh/day")
print(f"Recent average growth: {mtc_growth:.2%}")


# ---------------------------------------------------------
# 3. ROAD ACCIDENT SCENARIOS
# ---------------------------------------------------------

print("\n3. ROAD ACCIDENT TREND SCENARIOS")

road = pd.read_csv(DATA / "chennai_road_crashes_cleaned.csv")

road = road.sort_values("Year")

road_values = road["Total_Accidents"].dropna()
road_latest = float(road_values.iloc[-1])

road_growth = calculate_recent_growth(
    road_values,
    periods=3
)

last_year = int(road["Year"].max())

road_labels = [
    str(last_year + i)
    for i in range(1, FORECAST_PERIODS + 1)
]

road_forecast = build_scenarios(
    "Road Accidents",
    road_latest,
    road_growth,
    FORECAST_PERIODS,
    road_labels,
    max_growth=0.05,
    min_growth=-0.05
)

print(f"Latest reported accidents: {road_latest:,.0f}")
print(f"Recent average growth: {road_growth:.2%}")


# ---------------------------------------------------------
# 4. COMBINE FORECASTS
# ---------------------------------------------------------

all_forecasts = pd.concat(
    [
        metro_forecast,
        mtc_forecast,
        road_forecast
    ],
    ignore_index=True
)

all_forecasts.to_csv(
    OUT / "all_domain_scenario_forecasts.csv",
    index=False
)


# ---------------------------------------------------------
# 5. SCENARIO COMPARISON TABLE
# ---------------------------------------------------------

scenario_summary = (
    all_forecasts
    .groupby(["Domain", "Scenario"])
    .agg(
        First_Forecast=("Forecast", "first"),
        Final_Forecast=("Forecast", "last"),
        Average_Forecast=("Forecast", "mean"),
        Average_Growth=("Assumed_Growth_Rate", "mean")
    )
    .reset_index()
)

scenario_summary.to_csv(
    OUT / "scenario_comparison_summary.csv",
    index=False
)

print("\nSCENARIO COMPARISON")
print(scenario_summary.to_string(index=False))


# ---------------------------------------------------------
# 6. FORECAST VISUALIZATIONS
# ---------------------------------------------------------

for domain in all_forecasts["Domain"].unique():

    subset = all_forecasts[
        all_forecasts["Domain"] == domain
    ]

    plt.figure(figsize=(12, 6))

    for scenario in SCENARIOS:

        scenario_data = subset[
            subset["Scenario"] == scenario
        ]

        plt.plot(
            scenario_data["Period"],
            scenario_data["Forecast"],
            marker="o",
            linewidth=2,
            label=scenario
        )

    plt.title(f"{domain} - Scenario Forecast")
    plt.xlabel("Forecast Period")
    plt.ylabel("Forecast Value")
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()

    filename = (
        domain.lower()
        .replace(" ", "_")
        + "_scenario_forecast.png"
    )

    plt.savefig(
        OUT / filename,
        dpi=300
    )

    plt.close()


# ---------------------------------------------------------
# 7. BUSINESS INSIGHTS
# ---------------------------------------------------------

insights = []

for domain in all_forecasts["Domain"].unique():

    subset = scenario_summary[
        scenario_summary["Domain"] == domain
    ]

    optimistic = float(
        subset.loc[
            subset["Scenario"] == "Optimistic",
            "Final_Forecast"
        ].iloc[0]
    )

    baseline = float(
        subset.loc[
            subset["Scenario"] == "Baseline",
            "Final_Forecast"
        ].iloc[0]
    )

    conservative = float(
        subset.loc[
            subset["Scenario"] == "Conservative",
            "Final_Forecast"
        ].iloc[0]
    )

    insights.append({
        "Domain": domain,
        "Optimistic_Final": optimistic,
        "Baseline_Final": baseline,
        "Conservative_Final": conservative,
        "Scenario_Range": optimistic - conservative
    })

insights_df = pd.DataFrame(insights)

insights_df.to_csv(
    OUT / "business_scenario_insights.csv",
    index=False
)


# ---------------------------------------------------------
# 8. FINAL REPORT
# ---------------------------------------------------------

report = f"""
DAY 26 - FORECASTING AND SCENARIO ANALYSIS
==========================================

FORECAST HORIZON:
{FORECAST_PERIODS} periods for each mobility domain.

SCENARIO DEFINITIONS:
Optimistic: Baseline growth + 2 percentage points.
Baseline: Recent average growth.
Conservative: Baseline growth - 2 percentage points.

Growth rates are capped between -5% and +5% per period.

METRO:
Latest value: {metro_latest:,.2f}
Recent growth: {metro_growth:.2%}

MTC:
Latest passenger demand: {mtc_latest:,.2f} lakh/day
Recent growth: {mtc_growth:.2%}

ROAD SAFETY:
Latest reported accidents: {road_latest:,.2f}
Recent growth: {road_growth:.2%}

IMPORTANT LIMITATIONS:
1. These are assumption-driven scenarios, not guaranteed forecasts.
2. The optimistic and conservative scenarios are not confidence intervals.
3. MTC has only six annual observations.
4. Metro has limited monthly history.
5. Road accident reporting discrepancies remain in source data.
6. Policy changes, service expansions, infrastructure and external
   events can change actual mobility outcomes.

BUSINESS USE:
Metro: Capacity and passenger-flow planning.
MTC: Fleet and service-demand planning.
Road safety: Safety intervention and monitoring priorities.

All forecast values should be reviewed against new actual data
before operational decisions are made.

OUTPUT DIRECTORY:
{OUT}
"""

(OUT / "day26_scenario_analysis_report.txt").write_text(
    report,
    encoding="utf-8"
)

print("\n" + "=" * 70)
print("DAY 26 FORECASTING AND SCENARIO ANALYSIS COMPLETED")
print("=" * 70)
print(f"Total forecast rows: {len(all_forecasts)}")
print(f"Output directory: {OUT}")
