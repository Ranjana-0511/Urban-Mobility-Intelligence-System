
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs" / "day5_analytics"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

METRO_FILE = DATA_DIR / "chennai_metro_cleaned.csv"
MTC_FILE = DATA_DIR / "chennai_mtc_cleaned.csv"
CRASH_FILE = DATA_DIR / "chennai_road_crashes_cleaned.csv"

print("\nCHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM")
print("DAY 5: INTEGRATED MOBILITY ANALYTICS")
print("=" * 60)

# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

metro = pd.read_csv(METRO_FILE)
mtc = pd.read_csv(MTC_FILE)
crash = pd.read_csv(CRASH_FILE)

metro["Month"] = pd.to_datetime(metro["Month"])
metro["Total Passenger Flow"] = pd.to_numeric(
    metro["Total Passenger Flow"], errors="coerce"
)

mtc["Value"] = pd.to_numeric(mtc["Value"], errors="coerce")
crash["Year"] = pd.to_numeric(crash["Year"], errors="coerce")

print("\nDATASETS LOADED")
print("-" * 60)
print("Metro records:", len(metro))
print("MTC records:", len(mtc))
print("Road crash records:", len(crash))

# --------------------------------------------------
# 3. METRO ANALYSIS
# --------------------------------------------------

metro["Calendar_Year"] = metro["Month"].dt.year

metro_yearly = (
    metro.groupby("Calendar_Year")
    .agg(
        Average_Monthly_Ridership=("Total Passenger Flow", "mean"),
        Total_Ridership=("Total Passenger Flow", "sum"),
        Months_Recorded=("Total Passenger Flow", "count")
    )
    .reset_index()
)

metro_yearly["Average_Monthly_Ridership"] = (
    metro_yearly["Average_Monthly_Ridership"].round(0)
)

metro_yearly.to_csv(
    OUTPUT_DIR / "metro_yearly_analysis.csv", index=False
)

top_metro_months = (
    metro.nlargest(10, "Total Passenger Flow")[
        ["Month", "Total Passenger Flow"]
    ]
)

top_metro_months.to_csv(
    OUTPUT_DIR / "top_10_metro_months.csv", index=False
)

channel_columns = {
    "Closed Loop": "Closed Loop (Ridership)",
    "QR Tickets": "QR Tickets (Ridership)",
    "NCMC": "NCMC (Ridership)"
}

channel_data = []

for channel, column in channel_columns.items():
    channel_data.append({
        "Ticket_Channel": channel,
        "Total_Ridership": metro[column].sum()
    })

channel_summary = pd.DataFrame(channel_data)

channel_summary.to_csv(
    OUTPUT_DIR / "metro_ticket_channel_summary.csv", index=False
)

# --------------------------------------------------
# 4. MTC BUS PERFORMANCE ANALYSIS
# --------------------------------------------------

mtc_pivot = mtc.pivot_table(
    index="Financial_Year",
    columns="Item",
    values="Value",
    aggfunc="first"
).reset_index()

mtc_pivot.to_csv(
    OUTPUT_DIR / "mtc_integrated_performance.csv", index=False
)

# --------------------------------------------------
# 5. ROAD SAFETY ANALYSIS
# --------------------------------------------------

crash["Accident_Component_Total"] = (
    crash["Fatal_Accidents"]
    + crash["Grievous_Injury_Accidents"]
    + crash["Minor_Injury_Accidents"]
    + crash["Non_Injury_Accidents"]
)

crash["Persons_Component_Total"] = (
    crash["Fatal_Killed"]
    + crash["Grievous_Injury_Injured"]
    + crash["Minor_Injury_Injured"]
)

crash["Accident_Total_Match"] = (
    crash["Total_Accidents"] == crash["Accident_Component_Total"]
)

crash["Persons_Total_Match"] = (
    crash["Total_Persons_Involved"] == crash["Persons_Component_Total"]
)

validation_issues = crash[
    (~crash["Accident_Total_Match"])
    | (~crash["Persons_Total_Match"])
].copy()

crash.to_csv(
    OUTPUT_DIR / "road_safety_analysis.csv", index=False
)

validation_issues.to_csv(
    OUTPUT_DIR / "road_safety_validation_issues.csv", index=False
)

# --------------------------------------------------
# 6. INTEGRATED MOBILITY KPI SUMMARY
# --------------------------------------------------

latest_metro = metro.dropna(
    subset=["Total Passenger Flow"]
).sort_values("Month").iloc[-1]

highest_metro = metro.loc[
    metro["Total Passenger Flow"].idxmax()
]

first_mtc = mtc_pivot.iloc[0]
latest_mtc = mtc_pivot.iloc[-1]

first_year = crash.sort_values("Year").iloc[0]
latest_crash = crash.sort_values("Year").iloc[-1]

kpis = [
    {
        "Metric": "Total Metro Passenger Flow",
        "Value": metro["Total Passenger Flow"].sum(),
        "Unit": "Passengers across recorded months"
    },
    {
        "Metric": "Average Monthly Metro Ridership",
        "Value": round(metro["Total Passenger Flow"].mean(), 2),
        "Unit": "Passengers"
    },
    {
        "Metric": "Highest Monthly Metro Ridership",
        "Value": highest_metro["Total Passenger Flow"],
        "Unit": str(highest_metro["Month"].date())
    },
    {
        "Metric": "Latest Recorded Metro Ridership",
        "Value": latest_metro["Total Passenger Flow"],
        "Unit": str(latest_metro["Month"].date())
    },
    {
        "Metric": "Latest MTC Total Fleet",
        "Value": latest_mtc["TOTAL FLEET"],
        "Unit": "Buses"
    },
    {
        "Metric": "Latest MTC Passengers Per Day",
        "Value": latest_mtc["PASSENGER/DAY (IN LAKHS)"],
        "Unit": "Lakhs"
    },
    {
        "Metric": "Latest MTC Fleet Utilization",
        "Value": latest_mtc["% OF FLEET UTILIZATION"],
        "Unit": "Percent"
    },
    {
        "Metric": "First Recorded Road Accident Year",
        "Value": first_year["Year"],
        "Unit": "Year"
    },
    {
        "Metric": "Latest Road Accident Total",
        "Value": latest_crash["Total_Accidents"],
        "Unit": f"Accidents in {int(latest_crash['Year'])}"
    },
    {
        "Metric": "Road Safety Validation Issues",
        "Value": len(validation_issues),
        "Unit": "Years"
    }
]

kpi_df = pd.DataFrame(kpis)

kpi_df.to_csv(
    OUTPUT_DIR / "integrated_mobility_kpis.csv", index=False
)

# --------------------------------------------------
# 7. VISUALIZATION 1: METRO RIDERSHIP
# --------------------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    metro["Month"],
    metro["Total Passenger Flow"],
    marker="o"
)

plt.title("Chennai Metro Monthly Ridership")
plt.xlabel("Month")
plt.ylabel("Passenger Flow")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "metro_monthly_ridership.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 8. VISUALIZATION 2: MTC FLEET GROWTH
# --------------------------------------------------

plt.figure(figsize=(10, 6))

plt.plot(
    mtc_pivot["Financial_Year"],
    mtc_pivot["TOTAL FLEET"],
    marker="o"
)

plt.title("Chennai MTC Fleet Growth")
plt.xlabel("Financial Year")
plt.ylabel("Total Bus Fleet")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "mtc_fleet_growth.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 9. VISUALIZATION 3: MTC PASSENGER DEMAND
# --------------------------------------------------

plt.figure(figsize=(10, 6))

plt.plot(
    mtc_pivot["Financial_Year"],
    mtc_pivot["PASSENGER/DAY (IN LAKHS)"],
    marker="o"
)

plt.title("Chennai MTC Daily Passenger Demand")
plt.xlabel("Financial Year")
plt.ylabel("Passengers Per Day (Lakhs)")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "mtc_passenger_demand.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 10. VISUALIZATION 4: ROAD ACCIDENT TREND
# --------------------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    crash["Year"],
    crash["Total_Accidents"],
    marker="o"
)

plt.title("Chennai Annual Road Accident Trend")
plt.xlabel("Year")
plt.ylabel("Total Accidents")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "road_accident_trend.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 11. VISUALIZATION 5: ROAD FATALITIES
# --------------------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    crash["Year"],
    crash["Fatal_Killed"],
    marker="o"
)

plt.title("Chennai Annual Road Fatalities")
plt.xlabel("Year")
plt.ylabel("Fatalities")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "road_fatalities_trend.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 12. GENERATE TEXT REPORT
# --------------------------------------------------

report_file = OUTPUT_DIR / "mobility_analytics_report.txt"

with open(report_file, "w", encoding="utf-8") as file:

    file.write("CHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM\n")
    file.write("DAY 5 - INTEGRATED ANALYTICS REPORT\n")
    file.write("=" * 60 + "\n\n")

    file.write("METRO ANALYSIS\n")
    file.write("-" * 40 + "\n")
    file.write(
        f"Total recorded passenger flow: "
        f"{metro['Total Passenger Flow'].sum():,.0f}\n"
    )
    file.write(
        f"Highest ridership month: "
        f"{highest_metro['Month'].strftime('%B %Y')}\n"
    )
    file.write(
        f"Highest monthly ridership: "
        f"{highest_metro['Total Passenger Flow']:,.0f}\n\n"
    )

    file.write("MTC ANALYSIS\n")
    file.write("-" * 40 + "\n")
    file.write(
        f"Fleet: {first_mtc['TOTAL FLEET']:,.0f} "
        f"({first_mtc['Financial_Year']}) to "
        f"{latest_mtc['TOTAL FLEET']:,.0f} "
        f"({latest_mtc['Financial_Year']})\n"
    )
    file.write(
        f"Latest daily passenger demand: "
        f"{latest_mtc['PASSENGER/DAY (IN LAKHS)']} lakhs\n"
    )
    file.write(
        f"Latest fleet utilization: "
        f"{latest_mtc['% OF FLEET UTILIZATION']}%\n\n"
    )

    file.write("ROAD SAFETY ANALYSIS\n")
    file.write("-" * 40 + "\n")
    file.write(
        f"Highest accident year: "
        f"{crash.loc[crash['Total_Accidents'].idxmax(), 'Year']}\n"
    )
    file.write(
        f"Highest accident count: "
        f"{crash['Total_Accidents'].max():,.0f}\n"
    )
    file.write(
        f"Validation issue years: "
        f"{', '.join(validation_issues['Year'].astype(int).astype(str))}\n"
    )

print("\nDAY 5 ANALYTICS COMPLETED")
print("=" * 60)

print("\nINTEGRATED MOBILITY KPIs")
print(kpi_df.to_string(index=False))

print("\nROAD SAFETY VALIDATION ISSUES")
print(validation_issues[
    ["Year", "Accident_Total_Match", "Persons_Total_Match"]
].to_string(index=False))

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nALL ANALYTICS FILES GENERATED SUCCESSFULLY!")