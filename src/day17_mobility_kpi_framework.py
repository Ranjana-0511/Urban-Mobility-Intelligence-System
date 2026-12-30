
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# DAY 17 - CHENNAI MOBILITY KPI FRAMEWORK
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "outputs" / "day16_mobility_integration" / "tables"
OUTPUT_DIR = BASE_DIR / "outputs" / "day17_mobility_kpi_framework"

TABLE_DIR = OUTPUT_DIR / "tables"
CHART_DIR = OUTPUT_DIR / "charts"
REPORT_DIR = OUTPUT_DIR / "reports"

for folder in [TABLE_DIR, CHART_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


def load_csv(filename):
    path = INPUT_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Required input file not found: {path}")
    return pd.read_csv(path)


def find_metric_column(data, metric_name):
    """Find an MTC indicator column despite minor naming differences."""
    target = metric_name.strip().upper()
    for column in data.columns:
        if str(column).strip().upper() == target:
            return column
    return None


def safe_number(value):
    if pd.isna(value):
        return None
    return float(value)


def format_value(value, decimals=2):
    if value is None or pd.isna(value):
        return "Not available"
    return f"{value:,.{decimals}f}"


print("=" * 65)
print("DAY 17 - CHENNAI MOBILITY KPI FRAMEWORK")
print("=" * 65)

# ------------------------------------------------------------
# 1. LOAD INTEGRATED DATA
# ------------------------------------------------------------

metro = load_csv("integrated_metro_fact.csv")
mtc = load_csv("integrated_mtc_fact.csv")
road = load_csv("integrated_road_safety_fact.csv")
gcc = load_csv("integrated_gcc_zone_dimension.csv")

print("\n1. INTEGRATED DATASETS LOADED")
print("-" * 55)
print(f"Metro monthly records:      {len(metro)}")
print(f"MTC financial-year records: {len(mtc)}")
print(f"Road safety annual records: {len(road)}")
print(f"GCC geographic features:    {len(gcc)}")

# ------------------------------------------------------------
# 2. KPI DEFINITION CATALOGUE
# ------------------------------------------------------------

definitions = [
    ["Metro", "Monthly Passenger Flow",
     "Total recorded metro passenger flow in a month",
     "Passengers", "Monthly", "Higher ridership indicates greater recorded usage."],

    ["Metro", "QR Ticket Contribution",
     "QR ticket passengers divided by total recorded ticket-channel passengers",
     "Percent", "Full available dataset", "Measures the contribution of QR ticketing."],

    ["Metro", "NCMC Contribution",
     "NCMC passengers divided by total recorded ticket-channel passengers",
     "Percent", "Full available dataset", "Measures the contribution of NCMC ticketing."],

    ["MTC", "Total Fleet",
     "Number of buses in the reported fleet",
     "Buses", "Financial year", "Tracks the reported bus fleet size."],

    ["MTC", "Fleet Utilization",
     "Reported percentage of fleet utilization",
     "Percent", "Financial year", "Higher utilization indicates more of the fleet is deployed."],

    ["MTC", "Occupancy",
     "Reported bus occupancy percentage",
     "Percent", "Financial year", "Indicates the reported level of passenger occupancy."],

    ["MTC", "Passenger Demand",
     "Reported average passengers per day",
     "Lakhs per day", "Financial year", "Tracks reported daily passenger demand."],

    ["MTC", "Breakdowns",
     "Reported annual bus breakdown indicator",
     "Breakdowns", "Financial year", "Lower values generally indicate fewer reported breakdowns."],

    ["Road Safety", "Total Accidents",
     "Reported annual total road accidents",
     "Accidents", "Calendar year", "Tracks reported road accident volume."],

    ["Road Safety", "Fatalities",
     "Reported annual persons killed in road accidents",
     "People", "Calendar year", "Tracks the reported human impact of road accidents."],

    ["GCC Geography", "Identified GCC Zones",
     "Number of geographic features with identified zone metadata",
     "Zones", "Geographic reference", "Describes the identified geographic coverage."],

    ["GCC Geography", "Unidentified Boundaries",
     "Number of geographic features without identified zone metadata",
     "Features", "Geographic reference", "Highlights boundaries requiring source verification."]
]

kpi_catalogue = pd.DataFrame(
    definitions,
    columns=[
        "Domain", "KPI_Name", "Definition", "Unit",
        "Reporting_Grain", "Interpretation_Guidance"
    ]
)

kpi_catalogue.to_csv(
    TABLE_DIR / "mobility_kpi_definition_catalogue.csv",
    index=False
)

# ------------------------------------------------------------
# 3. METRO KPI ANALYSIS
# ------------------------------------------------------------

metro["Month"] = pd.to_datetime(metro["Month"], errors="coerce")
metro = metro.sort_values("Month")

metro["Total Passenger Flow"] = pd.to_numeric(
    metro["Total Passenger Flow"], errors="coerce"
)

latest_metro = metro.dropna(subset=["Total Passenger Flow"]).iloc[-1]

channel_columns = {
    "Closed Loop": "Closed Loop (Ridership)",
    "QR Tickets": "QR Tickets (Ridership)",
    "NCMC": "NCMC (Ridership)"
}

channel_rows = []

for channel, column in channel_columns.items():
    if column in metro.columns:
        passengers = pd.to_numeric(metro[column], errors="coerce").sum()
        channel_rows.append({
            "Channel": channel,
            "Passengers": passengers
        })

metro_channels = pd.DataFrame(channel_rows)
channel_total = metro_channels["Passengers"].sum()

if channel_total > 0:
    metro_channels["Contribution_Percent"] = (
        metro_channels["Passengers"] / channel_total * 100
    )
else:
    metro_channels["Contribution_Percent"] = 0

metro_channels.to_csv(
    TABLE_DIR / "metro_ticket_channel_kpis.csv",
    index=False
)

metro_kpis = pd.DataFrame([
    {
        "KPI": "Average Monthly Passenger Flow",
        "Value": metro["Total Passenger Flow"].mean(),
        "Unit": "Passengers",
        "Reporting_Period": "Apr 2023 - Jun 2026"
    },
    {
        "KPI": "Latest Monthly Passenger Flow",
        "Value": latest_metro["Total Passenger Flow"],
        "Unit": "Passengers",
        "Reporting_Period": latest_metro["Month"].strftime("%b %Y")
    },
    {
        "KPI": "Peak Monthly Passenger Flow",
        "Value": metro["Total Passenger Flow"].max(),
        "Unit": "Passengers",
        "Reporting_Period": metro.loc[
            metro["Total Passenger Flow"].idxmax(), "Month"
        ].strftime("%b %Y")
    }
])

metro_kpis.to_csv(TABLE_DIR / "metro_kpi_summary.csv", index=False)

# ------------------------------------------------------------
# 4. MTC KPI ANALYSIS
# ------------------------------------------------------------

if "Financial_Year" not in mtc.columns:
    raise ValueError("Financial_Year column is missing from MTC integrated data.")

mtc = mtc.reset_index(drop=True)
latest_mtc = mtc.iloc[-1]

mtc_metric_names = [
    "% OF FLEET UTILIZATION",
    "% OF OCCUPANCY",
    "TOTAL FLEET",
    "PASSENGER/DAY (IN LAKHS)",
    "BREAKDOWNS",
    "AVERAGE AGE OF BUS",
    "KM EFFICIENCY %"
]

mtc_rows = []

for metric in mtc_metric_names:
    column = find_metric_column(mtc, metric)

    if column is not None:
        mtc_rows.append({
            "KPI": metric,
            "Value": safe_number(pd.to_numeric(
                pd.Series([latest_mtc[column]]), errors="coerce"
            ).iloc[0]),
            "Unit": (
                "Percent" if "%" in metric
                else "Lakhs per day" if "PASSENGER/DAY" in metric
                else "Years" if "AVERAGE AGE" in metric
                else "Buses" if "TOTAL FLEET" in metric
                else "Breakdowns" if "BREAKDOWNS" in metric
                else "Percent"
            ),
            "Reporting_Period": latest_mtc["Financial_Year"]
        })

mtc_kpis = pd.DataFrame(mtc_rows)
mtc_kpis.to_csv(TABLE_DIR / "mtc_kpi_summary.csv", index=False)

# ------------------------------------------------------------
# 5. ROAD SAFETY KPI ANALYSIS
# ------------------------------------------------------------

road["Year"] = pd.to_numeric(road["Year"], errors="coerce")
road = road.sort_values("Year")

for column in ["Total_Accidents", "Fatal_Killed"]:
    if column in road.columns:
        road[column] = pd.to_numeric(road[column], errors="coerce")

latest_road = road.dropna(subset=["Year"]).iloc[-1]

road_kpis = pd.DataFrame([
    {
        "KPI": "Total Accidents",
        "Value": safe_number(latest_road.get("Total_Accidents")),
        "Unit": "Accidents",
        "Reporting_Period": int(latest_road["Year"])
    },
    {
        "KPI": "Fatalities",
        "Value": safe_number(latest_road.get("Fatal_Killed")),
        "Unit": "People",
        "Reporting_Period": int(latest_road["Year"])
    }
])

road_kpis.to_csv(TABLE_DIR / "road_safety_kpi_summary.csv", index=False)

# ------------------------------------------------------------
# 6. GCC GEOGRAPHIC COVERAGE KPIs
# ------------------------------------------------------------

identified_count = 0
unidentified_count = 0

if "Is_Identified" in gcc.columns:
    identified_count = gcc["Is_Identified"].astype(str).str.lower().eq("true").sum()
    unidentified_count = len(gcc) - identified_count
elif "Zone_Name" in gcc.columns:
    identified_count = (
        gcc["Zone_Name"].astype(str).str.lower()
        .ne("unidentified boundary").sum()
    )
    unidentified_count = len(gcc) - identified_count

gcc_kpis = pd.DataFrame([
    {
        "KPI": "Total Geographic Features",
        "Value": len(gcc),
        "Unit": "Features"
    },
    {
        "KPI": "Identified GCC Zones",
        "Value": identified_count,
        "Unit": "Zones"
    },
    {
        "KPI": "Unidentified Boundaries",
        "Value": unidentified_count,
        "Unit": "Features"
    }
])

gcc_kpis.to_csv(TABLE_DIR / "gcc_geographic_kpi_summary.csv", index=False)

# ------------------------------------------------------------
# 7. CONSOLIDATED MOBILITY SCORECARD
# ------------------------------------------------------------

scorecard_rows = []

for _, row in metro_kpis.iterrows():
    scorecard_rows.append({
        "Domain": "Metro",
        "KPI": row["KPI"],
        "Value": row["Value"],
        "Unit": row["Unit"],
        "Reporting_Period": row["Reporting_Period"],
        "Source_Table": "integrated_metro_fact"
    })

for _, row in mtc_kpis.iterrows():
    scorecard_rows.append({
        "Domain": "MTC",
        "KPI": row["KPI"],
        "Value": row["Value"],
        "Unit": row["Unit"],
        "Reporting_Period": row["Reporting_Period"],
        "Source_Table": "integrated_mtc_fact"
    })

for _, row in road_kpis.iterrows():
    scorecard_rows.append({
        "Domain": "Road Safety",
        "KPI": row["KPI"],
        "Value": row["Value"],
        "Unit": row["Unit"],
        "Reporting_Period": row["Reporting_Period"],
        "Source_Table": "integrated_road_safety_fact"
    })

for _, row in gcc_kpis.iterrows():
    scorecard_rows.append({
        "Domain": "GCC Geography",
        "KPI": row["KPI"],
        "Value": row["Value"],
        "Unit": row["Unit"],
        "Reporting_Period": "Geographic reference",
        "Source_Table": "integrated_gcc_zone_dimension"
    })

scorecard = pd.DataFrame(scorecard_rows)

scorecard.to_csv(
    TABLE_DIR / "integrated_mobility_kpi_scorecard.csv",
    index=False
)

# ------------------------------------------------------------
# 8. DATA COVERAGE AND COMPARABILITY SUMMARY
# ------------------------------------------------------------

coverage = pd.DataFrame([
    {
        "Domain": "Metro",
        "Records": len(metro),
        "Reporting_Grain": "Monthly",
        "Coverage_Start": metro["Month"].min().strftime("%Y-%m"),
        "Coverage_End": metro["Month"].max().strftime("%Y-%m"),
        "Geographic_Granularity": "City-level"
    },
    {
        "Domain": "MTC",
        "Records": len(mtc),
        "Reporting_Grain": "Financial year",
        "Coverage_Start": mtc["Financial_Year"].iloc[0],
        "Coverage_End": mtc["Financial_Year"].iloc[-1],
        "Geographic_Granularity": "City-level"
    },
    {
        "Domain": "Road Safety",
        "Records": len(road),
        "Reporting_Grain": "Calendar year",
        "Coverage_Start": int(road["Year"].min()),
        "Coverage_End": int(road["Year"].max()),
        "Geographic_Granularity": "City-level"
    },
    {
        "Domain": "GCC Geography",
        "Records": len(gcc),
        "Reporting_Grain": "Geographic feature",
        "Coverage_Start": "Not applicable",
        "Coverage_End": "Not applicable",
        "Geographic_Granularity": "Zone-level"
    }
])

coverage.to_csv(
    TABLE_DIR / "mobility_data_coverage_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 9. KPI VISUALIZATIONS
# ------------------------------------------------------------

# Metro monthly ridership
plt.figure(figsize=(12, 5))
plt.plot(
    metro["Month"],
    metro["Total Passenger Flow"],
    marker="o",
    linewidth=2
)
plt.title("Chennai Metro - Monthly Passenger Flow")
plt.xlabel("Month")
plt.ylabel("Passenger Flow")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(CHART_DIR / "metro_monthly_kpi_trend.png", dpi=300)
plt.close()

# MTC selected KPI comparison
plot_metrics = [
    "% OF FLEET UTILIZATION",
    "% OF OCCUPANCY",
    "KM EFFICIENCY %"
]

plot_values = []

for metric in plot_metrics:
    column = find_metric_column(mtc, metric)
    if column is not None:
        plot_values.append({
            "Metric": metric,
            "Value": pd.to_numeric(
                pd.Series([latest_mtc[column]]), errors="coerce"
            ).iloc[0]
        })

if plot_values:
    plot_df = pd.DataFrame(plot_values).dropna()

    plt.figure(figsize=(9, 5))
    plt.bar(plot_df["Metric"], plot_df["Value"])
    plt.title(
        f"MTC Operational KPI Comparison - {latest_mtc['Financial_Year']}"
    )
    plt.ylabel("Percentage")
    plt.xticks(rotation=15, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "mtc_operational_kpi_comparison.png", dpi=300)
    plt.close()

# Road safety trend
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
plt.title("Chennai Road Safety - Annual Trends")
plt.xlabel("Calendar Year")
plt.ylabel("Reported Count")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(CHART_DIR / "road_safety_kpi_trends.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 10. EXECUTIVE KPI REPORT
# ------------------------------------------------------------

report_lines = [
    "=" * 70,
    "CHENNAI URBAN MOBILITY - DAY 17 KPI FRAMEWORK REPORT",
    "=" * 70,
    "",
    "1. INTEGRATED DATA COVERAGE",
    "-" * 55,
    f"Metro monthly records: {len(metro)}",
    f"MTC financial-year records: {len(mtc)}",
    f"Road safety annual records: {len(road)}",
    f"GCC geographic features: {len(gcc)}",
    "",
    "2. METRO PERFORMANCE",
    "-" * 55,
    f"Average monthly passenger flow: "
    f"{format_value(metro['Total Passenger Flow'].mean(), 0)}",
    f"Latest monthly passenger flow: "
    f"{format_value(latest_metro['Total Passenger Flow'], 0)}",
    f"Latest reporting month: {latest_metro['Month'].strftime('%B %Y')}",
    "",
    "3. MTC BUS PERFORMANCE",
    "-" * 55,
    f"Latest financial year: {latest_mtc['Financial_Year']}",
]

for _, row in mtc_kpis.iterrows():
    report_lines.append(
        f"{row['KPI']}: {format_value(row['Value'])} {row['Unit']}"
    )

report_lines.extend([
    "",
    "4. ROAD SAFETY",
    "-" * 55,
    f"Latest calendar year: {int(latest_road['Year'])}",
    f"Total accidents: {format_value(latest_road.get('Total_Accidents'), 0)}",
    f"Fatalities: {format_value(latest_road.get('Fatal_Killed'), 0)}",
    "",
    "5. GEOGRAPHIC COVERAGE",
    "-" * 55,
    f"Total geographic features: {len(gcc)}",
    f"Identified GCC zones: {identified_count}",
    f"Unidentified boundaries: {unidentified_count}",
    "",
    "6. ANALYTICAL INTERPRETATION",
    "-" * 55,
    "- Metro KPIs are measured monthly.",
    "- MTC KPIs are measured by financial year.",
    "- Road safety KPIs are measured by calendar year.",
    "- GCC geographic indicators describe spatial coverage.",
    "- These measures should not be directly summed or compared",
    "  without aligning their reporting periods and definitions.",
    "- No zone-level passenger or accident figures were fabricated.",
    "",
    "7. DATA LIMITATIONS",
    "-" * 55,
    "- Metro and road safety datasets contain source validation issues.",
    "- The 2013 and 2015 road safety discrepancies remain documented.",
    "- The GCC source contains one unidentified geographic boundary.",
    "- The KPI scorecard preserves the source reporting periods.",
    "",
    "8. OUTPUTS",
    "-" * 55,
    "KPI definition catalogue",
    "Metro, MTC, road safety and GCC KPI summaries",
    "Integrated mobility KPI scorecard",
    "Mobility data coverage summary",
    "Three KPI visualizations",
    "",
    "=" * 70,
    "DAY 17 KPI FRAMEWORK COMPLETED",
    "=" * 70
])

report_path = REPORT_DIR / "day17_mobility_kpi_report.txt"
report_path.write_text("\n".join(report_lines), encoding="utf-8")

print("\n2. KPI FRAMEWORK GENERATED")
print("-" * 55)
print(f"KPI definitions: {len(kpi_catalogue)}")
print(f"Consolidated scorecard entries: {len(scorecard)}")
print(f"Coverage domains: {len(coverage)}")

print("\n3. LATEST PERFORMANCE SNAPSHOT")
print("-" * 55)
print(f"Metro latest passenger flow: "
      f"{format_value(latest_metro['Total Passenger Flow'], 0)}")
print(f"Metro reporting month: {latest_metro['Month'].strftime('%b %Y')}")
print(f"MTC financial year: {latest_mtc['Financial_Year']}")
print(f"Road safety year: {int(latest_road['Year'])}")
print(f"Road accidents: {format_value(latest_road.get('Total_Accidents'), 0)}")
print(f"Road fatalities: {format_value(latest_road.get('Fatal_Killed'), 0)}")

print("\n4. OUTPUT SUMMARY")
print("-" * 55)
print("Tables generated:", len(list(TABLE_DIR.glob("*.csv"))))
print("Charts generated:", len(list(CHART_DIR.glob("*.png"))))
print("Executive report:", report_path)

print("\n" + "=" * 65)
print("DAY 17 KPI FRAMEWORK COMPLETED")
print("=" * 65)
print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR.resolve())
