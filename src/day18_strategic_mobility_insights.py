
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# DAY 18 - ADVANCED STRATEGIC MOBILITY INSIGHTS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "outputs" / "day16_mobility_integration" / "tables"
DAY17_DIR = BASE_DIR / "outputs" / "day17_mobility_kpi_framework" / "tables"

OUTPUT_DIR = BASE_DIR / "outputs" / "day18_strategic_mobility_insights"
TABLE_DIR = OUTPUT_DIR / "tables"
CHART_DIR = OUTPUT_DIR / "charts"
REPORT_DIR = OUTPUT_DIR / "reports"

for folder in [TABLE_DIR, CHART_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


def load_csv(folder, filename):
    path = folder / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing input file: {path}")
    return pd.read_csv(path)


def find_column(data, name):
    target = name.strip().upper()
    for column in data.columns:
        if str(column).strip().upper() == target:
            return column
    return None


def numeric_value(data, row_index, metric):
    column = find_column(data, metric)
    if column is None:
        return None
    value = pd.to_numeric(
        pd.Series([data.iloc[row_index][column]]),
        errors="coerce"
    ).iloc[0]
    return None if pd.isna(value) else float(value)


def percentage_change(first, last):
    if first is None or last is None or first == 0:
        return None
    return ((last - first) / abs(first)) * 100


def fmt(value, decimals=2):
    if value is None or pd.isna(value):
        return "Not available"
    return f"{value:,.{decimals}f}"


def add_insight(collection, domain, category, finding, implication, recommendation):
    collection.append({
        "Domain": domain,
        "Insight_Category": category,
        "Finding": finding,
        "Business_Implication": implication,
        "Recommendation": recommendation
    })


print("=" * 68)
print("DAY 18 - ADVANCED STRATEGIC MOBILITY INSIGHTS")
print("=" * 68)

# ------------------------------------------------------------
# 1. LOAD INTEGRATED DATASETS
# ------------------------------------------------------------

metro = load_csv(INPUT_DIR, "integrated_metro_fact.csv")
mtc = load_csv(INPUT_DIR, "integrated_mtc_fact.csv")
road = load_csv(INPUT_DIR, "integrated_road_safety_fact.csv")
metro_channels = load_csv(DAY17_DIR, "metro_ticket_channel_kpis.csv")

metro["Month"] = pd.to_datetime(metro["Month"], errors="coerce")
metro["Total Passenger Flow"] = pd.to_numeric(
    metro["Total Passenger Flow"], errors="coerce"
)
metro = metro.dropna(subset=["Month", "Total Passenger Flow"])
metro = metro.sort_values("Month").reset_index(drop=True)

mtc["Financial_Year"] = mtc["Financial_Year"].astype(str)
road["Year"] = pd.to_numeric(road["Year"], errors="coerce")
road = road.dropna(subset=["Year"]).sort_values("Year").reset_index(drop=True)

print("\n1. DATASETS LOADED")
print("-" * 55)
print(f"Metro monthly records: {len(metro)}")
print(f"MTC financial-year records: {len(mtc)}")
print(f"Road safety annual records: {len(road)}")

insights = []

# ------------------------------------------------------------
# 2. METRO DEMAND AND GROWTH ANALYSIS
# ------------------------------------------------------------

metro["Previous_Month_Flow"] = metro["Total Passenger Flow"].shift(1)
metro["Monthly_Growth_Percent"] = (
    (metro["Total Passenger Flow"] - metro["Previous_Month_Flow"])
    / metro["Previous_Month_Flow"].replace(0, pd.NA)
) * 100

metro["Year"] = metro["Month"].dt.year
metro["Month_Number"] = metro["Month"].dt.month

metro_yearly = (
    metro.groupby("Year", as_index=False)
    .agg(
        Average_Monthly_Flow=("Total Passenger Flow", "mean"),
        Total_Recorded_Flow=("Total Passenger Flow", "sum"),
        Highest_Monthly_Flow=("Total Passenger Flow", "max"),
        Lowest_Monthly_Flow=("Total Passenger Flow", "min"),
        Months_Recorded=("Total Passenger Flow", "count")
    )
)

metro_yearly["Average_Monthly_Growth_Percent"] = (
    metro.groupby("Year")["Monthly_Growth_Percent"].mean().values
)

metro_yearly.to_csv(
    TABLE_DIR / "metro_yearly_demand_insights.csv",
    index=False
)

metro.to_csv(
    TABLE_DIR / "metro_monthly_growth_insights.csv",
    index=False
)

latest_metro = metro.iloc[-1]
previous_metro = metro.iloc[-2] if len(metro) > 1 else None

latest_metro_growth = (
    percentage_change(
        float(previous_metro["Total Passenger Flow"]),
        float(latest_metro["Total Passenger Flow"])
    )
    if previous_metro is not None else None
)

peak_metro = metro.loc[metro["Total Passenger Flow"].idxmax()]
lowest_metro = metro.loc[metro["Total Passenger Flow"].idxmin()]

if latest_metro_growth is not None:
    direction = "increased" if latest_metro_growth >= 0 else "decreased"
    add_insight(
        insights,
        "Metro",
        "Monthly Demand",
        f"Passenger flow {direction} by {abs(latest_metro_growth):.2f}% "
        f"from the previous month.",
        "Monthly demand changes can affect train capacity and service planning.",
        "Review peak-hour demand and adjust service frequency using station-level data."
    )

add_insight(
    insights,
    "Metro",
    "Demand Pattern",
    f"Highest recorded monthly passenger flow was "
    f"{peak_metro['Total Passenger Flow']:,.0f} in "
    f"{peak_metro['Month'].strftime('%b %Y')}.",
    "The peak month provides a reference point for capacity planning.",
    "Compare peak-month patterns with holidays, events and service availability."
)

channel_total = metro_channels["Passengers"].sum()

if channel_total > 0:
    top_channel = metro_channels.loc[
        metro_channels["Passengers"].idxmax()
    ]
    add_insight(
        insights,
        "Metro",
        "Ticketing Adoption",
        f"{top_channel['Channel']} has the largest recorded channel contribution "
        f"at {top_channel['Contribution_Percent']:.2f}%.",
        "Ticketing channel mix can inform digital access and transaction planning.",
        "Monitor channel adoption while preserving accessible alternatives for passengers."
    )

# ------------------------------------------------------------
# 3. MTC OPERATIONAL PERFORMANCE
# ------------------------------------------------------------

mtc_metrics = [
    "% OF FLEET UTILIZATION",
    "% OF OCCUPANCY",
    "TOTAL FLEET",
    "PASSENGER/DAY (IN LAKHS)",
    "BREAKDOWNS",
    "AVERAGE AGE OF BUS",
    "KM EFFICIENCY %"
]

mtc_rows = []

for metric in mtc_metrics:
    column = find_column(mtc, metric)

    if column is None:
        print(f"WARNING: MTC metric not found: {metric}")
        continue

    values = pd.to_numeric(mtc[column], errors="coerce")
    valid = values.dropna()

    if valid.empty:
        continue

    first_value = float(valid.iloc[0])
    last_value = float(valid.iloc[-1])

    mtc_rows.append({
        "Metric": metric,
        "Initial_Value": first_value,
        "Latest_Value": last_value,
        "Absolute_Change": last_value - first_value,
        "Percentage_Change": percentage_change(first_value, last_value),
        "Initial_Financial_Year": mtc.iloc[0]["Financial_Year"],
        "Latest_Financial_Year": mtc.iloc[-1]["Financial_Year"]
    })

mtc_trends = pd.DataFrame(mtc_rows)
mtc_trends.to_csv(
    TABLE_DIR / "mtc_operational_trend_insights.csv",
    index=False
)

latest_mtc = mtc.iloc[-1]
latest_fy = latest_mtc["Financial_Year"]

fleet = numeric_value(mtc, len(mtc) - 1, "TOTAL FLEET")
utilization = numeric_value(mtc, len(mtc) - 1, "% OF FLEET UTILIZATION")
occupancy = numeric_value(mtc, len(mtc) - 1, "% OF OCCUPANCY")
passengers = numeric_value(mtc, len(mtc) - 1, "PASSENGER/DAY (IN LAKHS)")
breakdowns = numeric_value(mtc, len(mtc) - 1, "BREAKDOWNS")
bus_age = numeric_value(mtc, len(mtc) - 1, "AVERAGE AGE OF BUS")
efficiency = numeric_value(mtc, len(mtc) - 1, "KM EFFICIENCY %")

if utilization is not None:
    add_insight(
        insights,
        "MTC",
        "Fleet Utilization",
        f"Latest reported fleet utilization is {utilization:.2f}% in FY {latest_fy}.",
        "Fleet deployment is an important indicator of operational capacity.",
        "Review route-level deployment and idle fleet patterns to improve utilization."
    )

if passengers is not None:
    add_insight(
        insights,
        "MTC",
        "Passenger Demand",
        f"Latest reported daily passenger demand is {passengers:.2f} lakh.",
        "Passenger demand is relevant to route capacity and service scheduling.",
        "Compare demand by route and time of day before changing service frequency."
    )

if breakdowns is not None:
    add_insight(
        insights,
        "MTC",
        "Fleet Maintenance",
        f"Latest reported annual breakdown indicator is {breakdowns:.0f}.",
        "Breakdown trends can help identify maintenance and reliability concerns.",
        "Analyse breakdowns by vehicle age, depot and maintenance history."
    )

# ------------------------------------------------------------
# 4. ROAD SAFETY SEVERITY AND RISK ANALYSIS
# ------------------------------------------------------------

road_columns = [
    "Fatal_Accidents",
    "Fatal_Killed",
    "Grievous_Injury_Accidents",
    "Grievous_Injury_Injured",
    "Minor_Injury_Accidents",
    "Minor_Injury_Injured",
    "Non_Injury_Accidents",
    "Total_Accidents",
    "Total_Persons_Involved"
]

for column in road_columns:
    if column in road.columns:
        road[column] = pd.to_numeric(road[column], errors="coerce")

latest_road = road.iloc[-1]
previous_road = road.iloc[-2] if len(road) > 1 else None

severity_columns = {
    "Fatal Accidents": "Fatal_Accidents",
    "Grievous Injury Accidents": "Grievous_Injury_Accidents",
    "Minor Injury Accidents": "Minor_Injury_Accidents",
    "Non-Injury Accidents": "Non_Injury_Accidents"
}

severity_rows = []

for label, column in severity_columns.items():
    if column in road.columns:
        count = road[column].sum()
        severity_rows.append({
            "Severity_Category": label,
            "Recorded_Accidents": count
        })

severity = pd.DataFrame(severity_rows)
severity_total = severity["Recorded_Accidents"].sum()

if severity_total > 0:
    severity["Share_Percent"] = (
        severity["Recorded_Accidents"] / severity_total * 100
    )
else:
    severity["Share_Percent"] = 0

severity.to_csv(
    TABLE_DIR / "road_safety_severity_insights.csv",
    index=False
)

road_trends = road[[
    "Year",
    "Total_Accidents",
    "Fatal_Killed",
    "Fatal_Accidents",
    "Grievous_Injury_Accidents",
    "Minor_Injury_Accidents",
    "Non_Injury_Accidents"
]].copy()

road_trends.to_csv(
    TABLE_DIR / "road_safety_annual_trend_insights.csv",
    index=False
)

latest_accidents = latest_road.get("Total_Accidents")
latest_fatalities = latest_road.get("Fatal_Killed")

if previous_road is not None:
    accident_change = percentage_change(
        previous_road.get("Total_Accidents"),
        latest_accidents
    )

    if accident_change is not None:
        direction = "increased" if accident_change >= 0 else "decreased"
        add_insight(
            insights,
            "Road Safety",
            "Annual Accident Trend",
            f"Reported accidents {direction} by {abs(accident_change):.2f}% "
            f"between {int(previous_road['Year'])} and {int(latest_road['Year'])}.",
            "Year-to-year changes can help identify emerging safety concerns.",
            "Investigate location-level crash patterns and exposure before prioritizing interventions."
        )

if not severity.empty:
    largest_severity = severity.loc[severity["Recorded_Accidents"].idxmax()]
    add_insight(
        insights,
        "Road Safety",
        "Accident Severity",
        f"{largest_severity['Severity_Category']} represent the largest "
        f"recorded severity category at {largest_severity['Share_Percent']:.2f}% "
        f"of the summed category counts.",
        "Severity composition helps describe the historical accident profile.",
        "Use location-level severity and traffic exposure data to prioritize safety measures."
    )

peak_accident_year = road.loc[road["Total_Accidents"].idxmax()]
peak_fatality_year = road.loc[road["Fatal_Killed"].idxmax()]

add_insight(
    insights,
    "Road Safety",
    "Historical Peak",
    f"Highest recorded annual accidents occurred in "
    f"{int(peak_accident_year['Year'])}.",
    "Historical peaks provide context for long-term safety monitoring.",
    "Review historical interventions and changes in reporting or traffic exposure."
)

# ------------------------------------------------------------
# 5. CROSS-DOMAIN STRATEGIC RECOMMENDATIONS
# ------------------------------------------------------------

add_insight(
    insights,
    "Integrated Mobility",
    "Network Planning",
    "Metro, bus and road safety indicators describe different parts "
    "of the Chennai mobility system.",
    "Coordinated planning can improve understanding of public transport "
    "demand and road safety needs.",
    "Develop a common monitoring framework using aligned periods and "
    "consistent geographic identifiers."
)

add_insight(
    insights,
    "Integrated Mobility",
    "Data Improvement",
    "Current datasets do not provide consistent zone-level measurements "
    "for all mobility domains.",
    "City-level totals cannot reliably identify which GCC zones have "
    "the highest mobility demand or crash exposure.",
    "Collect station, route, depot and geocoded crash data for future "
    "zone-level analysis."
)

insight_table = pd.DataFrame(insights)
insight_table.to_csv(
    TABLE_DIR / "strategic_mobility_insights.csv",
    index=False
)

# ------------------------------------------------------------
# 6. EXECUTIVE PRIORITY MATRIX
# ------------------------------------------------------------

priority_rows = [
    {
        "Priority": "High",
        "Area": "Road Safety",
        "Action": "Improve location-level crash and severity monitoring.",
        "Reason": "Annual city-level totals do not reveal high-risk locations."
    },
    {
        "Priority": "High",
        "Area": "MTC Operations",
        "Action": "Review fleet deployment and preventive maintenance.",
        "Reason": "Utilization and breakdown trends are important operational indicators."
    },
    {
        "Priority": "Medium",
        "Area": "Metro Planning",
        "Action": "Monitor passenger growth and peak-period capacity.",
        "Reason": "Monthly passenger flow provides a demand-monitoring baseline."
    },
    {
        "Priority": "Medium",
        "Area": "Integrated Data",
        "Action": "Standardize time and geographic reference fields.",
        "Reason": "Different reporting grains currently limit direct comparisons."
    },
    {
        "Priority": "Medium",
        "Area": "Ticketing",
        "Action": "Monitor digital ticket channel contribution.",
        "Reason": "Ticket channel trends can inform passenger access and adoption."
    }
]

priority_matrix = pd.DataFrame(priority_rows)
priority_matrix.to_csv(
    TABLE_DIR / "strategic_priority_matrix.csv",
    index=False
)

# ------------------------------------------------------------
# 7. GENERATE VISUALIZATIONS
# ------------------------------------------------------------

# Chart 1: Metro demand trend
plt.figure(figsize=(12, 5))
plt.plot(
    metro["Month"],
    metro["Total Passenger Flow"],
    marker="o",
    linewidth=2
)
plt.title("Chennai Metro - Passenger Demand Trend")
plt.xlabel("Month")
plt.ylabel("Passenger Flow")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(CHART_DIR / "metro_demand_trend.png", dpi=300)
plt.close()

# Chart 2: MTC operational indicators
mtc_chart_metrics = [
    "% OF FLEET UTILIZATION",
    "% OF OCCUPANCY",
    "KM EFFICIENCY %"
]

mtc_chart_rows = []

for metric in mtc_chart_metrics:
    column = find_column(mtc, metric)
    if column is not None:
        mtc_chart_rows.append({
            "Metric": metric,
            "Value": pd.to_numeric(
                pd.Series([latest_mtc[column]]), errors="coerce"
            ).iloc[0]
        })

if mtc_chart_rows:
    mtc_chart = pd.DataFrame(mtc_chart_rows).dropna()

    plt.figure(figsize=(9, 5))
    plt.bar(mtc_chart["Metric"], mtc_chart["Value"])
    plt.title(f"MTC Operational Performance - FY {latest_fy}")
    plt.ylabel("Percentage")
    plt.xticks(rotation=15, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "mtc_operational_performance.png", dpi=300)
    plt.close()

# Chart 3: Road safety annual trends
plt.figure(figsize=(11, 5))
plt.plot(
    road["Year"],
    road["Total_Accidents"],
    marker="o",
    label="Total Accidents"
)
plt.plot(
    road["Year"],
    road["Fatal_Killed"],
    marker="s",
    label="Fatalities"
)
plt.title("Chennai Road Safety - Historical Trends")
plt.xlabel("Calendar Year")
plt.ylabel("Reported Count")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(CHART_DIR / "road_safety_trends.png", dpi=300)
plt.close()

# Chart 4: Road accident severity distribution
if not severity.empty:
    plt.figure(figsize=(9, 5))
    plt.bar(
        severity["Severity_Category"],
        severity["Recorded_Accidents"]
    )
    plt.title("Road Accident Severity Distribution - 1998 to 2025")
    plt.ylabel("Summed Recorded Accident Counts")
    plt.xticks(rotation=20, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "road_safety_severity_distribution.png", dpi=300)
    plt.close()

# ------------------------------------------------------------
# 8. EXECUTIVE REPORT
# ------------------------------------------------------------

report = [
    "=" * 72,
    "CHENNAI URBAN MOBILITY",
    "DAY 18 - STRATEGIC MOBILITY INSIGHTS REPORT",
    "=" * 72,
    "",
    "1. METRO DEMAND INSIGHTS",
    "-" * 55,
    f"Records analysed: {len(metro)} monthly records",
    f"Latest month: {latest_metro['Month'].strftime('%B %Y')}",
    f"Latest passenger flow: {fmt(latest_metro['Total Passenger Flow'], 0)}",
    f"Average monthly passenger flow: "
    f"{fmt(metro['Total Passenger Flow'].mean(), 0)}",
    f"Peak month: {peak_metro['Month'].strftime('%B %Y')}",
    f"Peak passenger flow: {fmt(peak_metro['Total Passenger Flow'], 0)}",
    f"Latest month-on-month growth: {fmt(latest_metro_growth)}%",
    "",
    "2. MTC OPERATIONAL INSIGHTS",
    "-" * 55,
    f"Latest financial year: {latest_fy}",
    f"Fleet: {fmt(fleet, 0)} buses",
    f"Fleet utilization: {fmt(utilization)}%",
    f"Occupancy: {fmt(occupancy)}%",
    f"Passenger demand: {fmt(passengers)} lakh per day",
    f"Breakdowns: {fmt(breakdowns, 0)}",
    f"Average bus age: {fmt(bus_age)} years",
    f"KM efficiency: {fmt(efficiency)}%",
    "",
    "3. ROAD SAFETY INSIGHTS",
    "-" * 55,
    f"Latest calendar year: {int(latest_road['Year'])}",
    f"Latest total accidents: {fmt(latest_accidents, 0)}",
    f"Latest fatalities: {fmt(latest_fatalities, 0)}",
    f"Peak accident year: {int(peak_accident_year['Year'])}",
    f"Peak fatality year: {int(peak_fatality_year['Year'])}",
    "",
    "4. STRATEGIC FINDINGS",
    "-" * 55
]

for number, row in enumerate(insight_table.itertuples(index=False), start=1):
    report.extend([
        f"{number}. {row.Domain} - {row.Insight_Category}",
        f"   Finding: {row.Finding}",
        f"   Implication: {row.Business_Implication}",
        f"   Recommendation: {row.Recommendation}",
        ""
    ])

report.extend([
    "5. PRIORITY ACTIONS",
    "-" * 55
])

for row in priority_matrix.itertuples(index=False):
    report.append(
        f"{row.Priority} | {row.Area}: {row.Action} "
        f"Reason: {row.Reason}"
    )

report.extend([
    "",
    "6. ANALYTICAL LIMITATIONS",
    "-" * 55,
    "- Metro records are monthly; MTC records are financial-year based.",
    "- Road safety records are annual calendar-year observations.",
    "- City-level data cannot identify zone-level mobility patterns.",
    "- Road safety source discrepancies identified in earlier analysis "
    "remain unresolved and must not be silently corrected.",
    "- Historical trends are descriptive and do not prove causation.",
    "- Summed severity counts describe recorded categories and should "
    "not be interpreted as unique individuals.",
    "",
    "=" * 72,
    "DAY 18 STRATEGIC MOBILITY ANALYSIS COMPLETED",
    "=" * 72
])

report_path = REPORT_DIR / "day18_strategic_mobility_report.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

# ------------------------------------------------------------
# 9. FINAL SUMMARY
# ------------------------------------------------------------

print("\n2. METRO DEMAND ANALYSIS")
print("-" * 55)
print(f"Latest passenger flow: {fmt(latest_metro['Total Passenger Flow'], 0)}")
print(f"Latest month-on-month growth: {fmt(latest_metro_growth)}%")
print(f"Peak month: {peak_metro['Month'].strftime('%b %Y')}")

print("\n3. MTC OPERATIONAL ANALYSIS")
print("-" * 55)
print(f"Financial year: {latest_fy}")
print(f"Fleet: {fmt(fleet, 0)}")
print(f"Utilization: {fmt(utilization)}%")
print(f"Occupancy: {fmt(occupancy)}%")
print(f"Breakdowns: {fmt(breakdowns, 0)}")

print("\n4. ROAD SAFETY ANALYSIS")
print("-" * 55)
print(f"Latest year: {int(latest_road['Year'])}")
print(f"Accidents: {fmt(latest_accidents, 0)}")
print(f"Fatalities: {fmt(latest_fatalities, 0)}")
print(f"Peak accident year: {int(peak_accident_year['Year'])}")

print("\n5. STRATEGIC INSIGHTS")
print("-" * 55)
print(f"Insights generated: {len(insight_table)}")
print(f"Priority actions: {len(priority_matrix)}")

print("\n6. OUTPUT SUMMARY")
print("-" * 55)
print(f"Tables generated: {len(list(TABLE_DIR.glob('*.csv')))}")
print(f"Charts generated: {len(list(CHART_DIR.glob('*.png')))}")
print(f"Executive report: {report_path}")

print("\n" + "=" * 68)
print("DAY 18 STRATEGIC MOBILITY ANALYSIS COMPLETED")
print("=" * 68)
print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR.resolve())
