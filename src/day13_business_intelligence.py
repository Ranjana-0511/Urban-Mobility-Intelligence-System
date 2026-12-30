
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# =========================================================
# CONFIGURATION
# =========================================================

METRO_PATH = Path("data/processed/chennai_metro_cleaned.csv")
MTC_PATH = Path("data/processed/chennai_mtc_cleaned.csv")
ROAD_PATH = Path("data/processed/chennai_road_crashes_cleaned.csv")

OUTPUT_DIR = Path("outputs/day13_business_intelligence")
CHART_DIR = OUTPUT_DIR / "charts"
TABLE_DIR = OUTPUT_DIR / "tables"

CHART_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")

# =========================================================
# 1. LOAD DATA
# =========================================================

print("\n" + "=" * 70)
print("DAY 13 - MOBILITY BUSINESS INTELLIGENCE")
print("=" * 70)

metro = pd.read_csv(METRO_PATH)
mtc = pd.read_csv(MTC_PATH)
road = pd.read_csv(ROAD_PATH)

metro["Month"] = pd.to_datetime(metro["Month"])
metro["Year"] = metro["Month"].dt.year

road["Year"] = pd.to_numeric(road["Year"])

mtc_pivot = mtc.pivot_table(
    index="Financial_Year",
    columns="Item",
    values="Value",
    aggfunc="first"
).reset_index()

print("\nDATASETS LOADED")
print("-" * 50)
print("Metro records:", len(metro))
print("MTC records:", len(mtc_pivot))
print("Road safety records:", len(road))

# =========================================================
# 2. METRO BUSINESS PERFORMANCE
# =========================================================

print("\n1. METRO BUSINESS PERFORMANCE")
print("-" * 50)

metro_yearly = (
    metro.groupby("Year")["Total Passenger Flow"]
    .agg(
        Average_Monthly_Ridership="mean",
        Total_Annual_Ridership="sum",
        Highest_Monthly_Ridership="max",
        Lowest_Monthly_Ridership="min",
        Recorded_Months="count"
    )
    .reset_index()
)

metro_yearly["Average_Growth_Percent"] = (
    metro_yearly["Average_Monthly_Ridership"].pct_change() * 100
)

metro_yearly.to_csv(
    TABLE_DIR / "metro_business_performance.csv",
    index=False
)

channels = {
    "Closed Loop": metro["Closed Loop (Ridership)"].sum(),
    "QR Tickets": metro["QR Tickets (Ridership)"].sum(),
    "NCMC": metro["NCMC (Ridership)"].sum()
}

channel_df = pd.DataFrame([
    {"Channel": name, "Passengers": value}
    for name, value in channels.items()
])

channel_df["Contribution_Percent"] = (
    channel_df["Passengers"] /
    channel_df["Passengers"].sum() * 100
)

channel_df.to_csv(
    TABLE_DIR / "metro_channel_business_insights.csv",
    index=False
)

print("Metro yearly analysis completed.")
print(channel_df.to_string(index=False))

# =========================================================
# 3. MTC OPERATIONAL BUSINESS PERFORMANCE
# =========================================================

print("\n2. MTC OPERATIONAL PERFORMANCE")
print("-" * 50)

required_metrics = [
    "% OF FLEET UTILIZATION",
    "% OF OCCUPANCY",
    "KM EFFICIENCY %",
    "TOTAL FLEET",
    "PASSENGER/DAY (IN LAKHS)",
    "AVERAGE AGE OF BUS",
    "BREAKDOWNS",
    "NEW BUSES PUT ON ROAD"
]

available_metrics = [
    col for col in required_metrics
    if col in mtc_pivot.columns
]

mtc_business = mtc_pivot[
    ["Financial_Year"] + available_metrics
].copy()

mtc_business.to_csv(
    TABLE_DIR / "mtc_operational_business_insights.csv",
    index=False
)

# Calculate latest vs earliest recorded performance
mtc_comparison = []

for metric in available_metrics:

    values = pd.to_numeric(
        mtc_business[metric], errors="coerce"
    ).dropna()

    if len(values) >= 2:

        first = values.iloc[0]
        latest = values.iloc[-1]

        change = latest - first

        percentage_change = (
            (change / abs(first)) * 100
            if first != 0 else np.nan
        )

        mtc_comparison.append({
            "Metric": metric,
            "Initial_Value": first,
            "Latest_Value": latest,
            "Absolute_Change": change,
            "Percentage_Change": percentage_change
        })

mtc_comparison_df = pd.DataFrame(mtc_comparison)

mtc_comparison_df.to_csv(
    TABLE_DIR / "mtc_performance_comparison.csv",
    index=False
)

print("MTC performance comparison completed.")
print(mtc_comparison_df.to_string(index=False))

# =========================================================
# 4. ROAD SAFETY BUSINESS INSIGHTS
# =========================================================

print("\n3. ROAD SAFETY BUSINESS INSIGHTS")
print("-" * 50)

road["Fatality_Rate_Per_100_Accidents"] = (
    road["Fatal_Killed"] /
    road["Total_Accidents"].replace(0, np.nan) * 100
)

road["Fatal_Accident_Share_Percent"] = (
    road["Fatal_Accidents"] /
    road["Total_Accidents"].replace(0, np.nan) * 100
)

road_business = road[[
    "Year",
    "Total_Accidents",
    "Fatal_Accidents",
    "Fatal_Killed",
    "Grievous_Injury_Accidents",
    "Minor_Injury_Accidents",
    "Non_Injury_Accidents",
    "Fatality_Rate_Per_100_Accidents",
    "Fatal_Accident_Share_Percent"
]].copy()

road_business.to_csv(
    TABLE_DIR / "road_safety_business_insights.csv",
    index=False
)

peak_accident_year = road.loc[
    road["Total_Accidents"].idxmax()
]

peak_fatality_year = road.loc[
    road["Fatal_Killed"].idxmax()
]

print(
    "Highest accident year:",
    int(peak_accident_year["Year"])
)

print(
    "Highest fatality year:",
    int(peak_fatality_year["Year"])
)

# =========================================================
# 5. CROSS-DOMAIN PERFORMANCE SCORECARD
# =========================================================

print("\n4. MOBILITY PERFORMANCE SCORECARD")
print("-" * 50)

latest_metro = metro.sort_values("Month").iloc[-1]
latest_mtc = mtc_pivot.iloc[-1]
latest_road = road.sort_values("Year").iloc[-1]

scorecard = pd.DataFrame([
    {
        "Domain": "Metro",
        "Indicator": "Latest Monthly Passenger Flow",
        "Value": latest_metro["Total Passenger Flow"],
        "Unit": "Passengers",
        "Reporting_Period": latest_metro["Month"].strftime("%b %Y")
    },
    {
        "Domain": "MTC",
        "Indicator": "Total Fleet",
        "Value": latest_mtc.get("TOTAL FLEET", np.nan),
        "Unit": "Buses",
        "Reporting_Period": latest_mtc["Financial_Year"]
    },
    {
        "Domain": "MTC",
        "Indicator": "Fleet Utilization",
        "Value": latest_mtc.get("% OF FLEET UTILIZATION", np.nan),
        "Unit": "Percent",
        "Reporting_Period": latest_mtc["Financial_Year"]
    },
    {
        "Domain": "MTC",
        "Indicator": "Passenger Demand",
        "Value": latest_mtc.get("PASSENGER/DAY (IN LAKHS)", np.nan),
        "Unit": "Lakhs per day",
        "Reporting_Period": latest_mtc["Financial_Year"]
    },
    {
        "Domain": "Road Safety",
        "Indicator": "Total Accidents",
        "Value": latest_road["Total_Accidents"],
        "Unit": "Accidents",
        "Reporting_Period": int(latest_road["Year"])
    },
    {
        "Domain": "Road Safety",
        "Indicator": "Fatalities",
        "Value": latest_road["Fatal_Killed"],
        "Unit": "People",
        "Reporting_Period": int(latest_road["Year"])
    }
])

scorecard.to_csv(
    TABLE_DIR / "mobility_performance_scorecard.csv",
    index=False
)

print(scorecard.to_string(index=False))

# =========================================================
# 6. STRATEGIC RECOMMENDATIONS
# =========================================================

print("\n5. STRATEGIC RECOMMENDATIONS")
print("-" * 50)

recommendations = []

# Metro ticket channel
largest_channel = channel_df.loc[
    channel_df["Passengers"].idxmax()
]

recommendations.append({
    "Area": "Metro Ticketing",
    "Finding": (
        f"{largest_channel['Channel']} contributes "
        f"{largest_channel['Contribution_Percent']:.2f}% "
        "of recorded ticket-channel passengers."
    ),
    "Recommendation": (
        "Monitor channel adoption and improve digital ticketing "
        "accessibility while maintaining alternatives."
    ),
    "Priority": "Medium"
})

# MTC utilization
utilization = latest_mtc.get(
    "% OF FLEET UTILIZATION", np.nan
)

if pd.notna(utilization):

    recommendations.append({
        "Area": "Bus Operations",
        "Finding": (
            f"Latest recorded fleet utilization is "
            f"{utilization:.2f}%."
        ),
        "Recommendation": (
            "Review underutilized routes, service frequency, "
            "fleet deployment and peak-hour demand."
        ),
        "Priority": "High"
    })

# Bus breakdowns
breakdowns = latest_mtc.get("BREAKDOWNS", np.nan)

if pd.notna(breakdowns):

    recommendations.append({
        "Area": "Fleet Maintenance",
        "Finding": (
            f"Latest recorded annual breakdown indicator is "
            f"{breakdowns:.0f}."
        ),
        "Recommendation": (
            "Track breakdowns by vehicle age and maintenance "
            "history to identify preventive maintenance needs."
        ),
        "Priority": "High"
    })

# Road safety
recent_road = road.sort_values("Year").tail(5)

recent_average = recent_road["Total_Accidents"].mean()

recommendations.append({
    "Area": "Road Safety",
    "Finding": (
        f"Average annual accidents across the latest "
        f"{len(recent_road)} recorded years: {recent_average:.0f}."
    ),
    "Recommendation": (
        "Prioritize road-safety interventions using location-level "
        "crash, traffic-volume and severity data."
    ),
    "Priority": "High"
})

recommendations.append({
    "Area": "Integrated Mobility",
    "Finding": (
        "Metro, bus and road safety datasets have different "
        "reporting frequencies and coverage."
    ),
    "Recommendation": (
        "Create a unified mobility monitoring framework with "
        "consistent time periods and location-level indicators."
    ),
    "Priority": "High"
})

recommendations_df = pd.DataFrame(recommendations)

recommendations_df.to_csv(
    TABLE_DIR / "strategic_recommendations.csv",
    index=False
)

print(recommendations_df.to_string(index=False))

# =========================================================
# 7. BUSINESS INTELLIGENCE CHARTS
# =========================================================

print("\n6. GENERATING BUSINESS INTELLIGENCE CHARTS")
print("-" * 50)

# Metro yearly ridership
plt.figure(figsize=(11, 6))

sns.barplot(
    data=metro_yearly,
    x="Year",
    y="Average_Monthly_Ridership"
)

plt.title("Chennai Metro - Average Monthly Ridership by Year")
plt.xlabel("Year")
plt.ylabel("Average Monthly Passengers")
plt.tight_layout()

plt.savefig(
    CHART_DIR / "metro_yearly_business_performance.png",
    dpi=300
)

plt.close()

# Ticket channel contribution
plt.figure(figsize=(9, 6))

plt.pie(
    channel_df["Passengers"],
    labels=channel_df["Channel"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Metro Ticket Channel Contribution")
plt.tight_layout()

plt.savefig(
    CHART_DIR / "metro_channel_contribution.png",
    dpi=300
)

plt.close()

# MTC operational performance
mtc_plot = mtc_business.melt(
    id_vars="Financial_Year",
    value_vars=[
        col for col in [
            "% OF FLEET UTILIZATION",
            "% OF OCCUPANCY",
            "KM EFFICIENCY %"
        ]
        if col in mtc_business.columns
    ],
    var_name="Metric",
    value_name="Value"
)

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=mtc_plot,
    x="Financial_Year",
    y="Value",
    hue="Metric",
    marker="o"
)

plt.title("MTC Operational Efficiency Trends")
plt.xlabel("Financial Year")
plt.ylabel("Percentage")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    CHART_DIR / "mtc_operational_efficiency.png",
    dpi=300
)

plt.close()

# Road safety
plt.figure(figsize=(12, 6))

sns.lineplot(
    data=road,
    x="Year",
    y="Total_Accidents",
    marker="o"
)

plt.title("Chennai Road Accident Trend")
plt.xlabel("Year")
plt.ylabel("Total Accidents")
plt.tight_layout()

plt.savefig(
    CHART_DIR / "road_safety_business_trend.png",
    dpi=300
)

plt.close()

# =========================================================
# 8. EXECUTIVE BUSINESS INTELLIGENCE REPORT
# =========================================================

report_path = OUTPUT_DIR / "day13_executive_mobility_report.txt"

with open(report_path, "w", encoding="utf-8") as file:

    file.write("=" * 75 + "\n")
    file.write("CHENNAI URBAN MOBILITY - EXECUTIVE BUSINESS INTELLIGENCE REPORT\n")
    file.write("=" * 75 + "\n\n")

    file.write("1. METRO PERFORMANCE\n")
    file.write("-" * 55 + "\n")
    file.write(metro_yearly.to_string(index=False))
    file.write("\n\n")

    file.write("2. MTC OPERATIONAL PERFORMANCE\n")
    file.write("-" * 55 + "\n")
    file.write(mtc_comparison_df.to_string(index=False))
    file.write("\n\n")

    file.write("3. ROAD SAFETY INSIGHTS\n")
    file.write("-" * 55 + "\n")
    file.write(road_business.describe().to_string())
    file.write("\n\n")

    file.write("4. MOBILITY PERFORMANCE SCORECARD\n")
    file.write("-" * 55 + "\n")
    file.write(scorecard.to_string(index=False))
    file.write("\n\n")

    file.write("5. STRATEGIC RECOMMENDATIONS\n")
    file.write("-" * 55 + "\n")
    file.write(recommendations_df.to_string(index=False))
    file.write("\n\n")

    file.write("6. ANALYTICAL LIMITATIONS\n")
    file.write("-" * 55 + "\n")
    file.write(
        "- Metro records are monthly; MTC records are financial-year based.\n"
        "- Road safety records are annual.\n"
        "- The datasets do not establish causal relationships between transport modes and accidents.\n"
        "- Road safety recommendations need geographic and traffic exposure data for precise targeting.\n"
        "- Comparisons must respect each dataset's reporting period.\n"
        "- Findings describe the supplied datasets, not live operational conditions.\n"
    )

# =========================================================
# COMPLETION
# =========================================================

print("\n" + "=" * 70)
print("DAY 13 BUSINESS INTELLIGENCE COMPLETED")
print("=" * 70)

print("Charts generated:", len(list(CHART_DIR.glob("*.png"))))
print("Tables generated:", len(list(TABLE_DIR.glob("*.csv"))))
print("Executive report:", report_path)
print("Output folder:", OUTPUT_DIR)
