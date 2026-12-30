
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)

# ============================================================
# 1. PROJECT PATHS AND CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs" / "day9_advanced_analytics"
CHART_DIR = OUTPUT_DIR / "charts"
TABLE_DIR = OUTPUT_DIR / "tables"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)

METRO_FILE = DATA_DIR / "chennai_metro_cleaned.csv"
MTC_FILE = DATA_DIR / "chennai_mtc_cleaned.csv"
ROAD_FILE = DATA_DIR / "chennai_road_crashes_cleaned.csv"

plt.rcParams.update({
    "figure.figsize": (12, 6),
    "figure.dpi": 120,
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False
})

print("=" * 65)
print("CHENNAI URBAN MOBILITY - ADVANCED ANALYTICS")
print("=" * 65)


# ============================================================
# 2. LOAD DATASETS
# ============================================================

def load_datasets():

    required_files = [METRO_FILE, MTC_FILE, ROAD_FILE]

    for file in required_files:
        if not file.exists():
            raise FileNotFoundError(f"Required dataset not found: {file}")

    metro = pd.read_csv(METRO_FILE)
    mtc = pd.read_csv(MTC_FILE)
    road = pd.read_csv(ROAD_FILE)

    metro["Month"] = pd.to_datetime(metro["Month"])
    road["Year"] = pd.to_numeric(road["Year"], errors="coerce")

    mtc["Value"] = pd.to_numeric(mtc["Value"], errors="coerce")

    metro = metro.sort_values("Month").reset_index(drop=True)
    road = road.sort_values("Year").reset_index(drop=True)

    print("\nDATASETS LOADED")
    print("-" * 65)
    print(f"Metro records       : {len(metro)}")
    print(f"MTC records         : {len(mtc)}")
    print(f"Road safety records : {len(road)}")

    return metro, mtc, road


# ============================================================
# 3. METRO ADVANCED ANALYTICS
# ============================================================

def analyze_metro(metro):

    print("\n1. METRO ADVANCED ANALYTICS")
    print("-" * 65)

    df = metro.copy()

    df["Year"] = df["Month"].dt.year
    df["Calendar_Month"] = df["Month"].dt.month
    df["Month_Name"] = df["Month"].dt.strftime("%B")

    df["Monthly_Growth_Pct"] = (
        df["Total Passenger Flow"].pct_change() * 100
    )

    df["Year_Over_Year_Growth_Pct"] = (
        df["Total Passenger Flow"].pct_change(periods=12) * 100
    )

    df["Three_Month_Rolling_Average"] = (
        df["Total Passenger Flow"].rolling(3, min_periods=3).mean()
    )

    df["Channel_Total"] = (
        df["Closed Loop (Ridership)"]
        + df["QR Tickets (Ridership)"]
        + df["NCMC (Ridership)"]
    )

    # Calendar-month averages across available years
    seasonality = (
        df.groupby(["Calendar_Month", "Month_Name"])
        ["Total Passenger Flow"]
        .mean()
        .reset_index()
        .sort_values("Calendar_Month")
    )

    overall_average = df["Total Passenger Flow"].mean()

    seasonality["Seasonality_Index"] = (
        seasonality["Total Passenger Flow"] / overall_average * 100
    )

    # Annual performance
    yearly = (
        df.groupby("Year")
        .agg(
            Total_Ridership=("Total Passenger Flow", "sum"),
            Average_Monthly_Ridership=("Total Passenger Flow", "mean"),
            Highest_Monthly_Ridership=("Total Passenger Flow", "max"),
            Lowest_Monthly_Ridership=("Total Passenger Flow", "min"),
            Recorded_Months=("Month", "count")
        )
        .reset_index()
    )

    yearly["Annual_Growth_Pct"] = (
        yearly["Total_Ridership"].pct_change() * 100
    )

    # Ticket channel analysis
    channel_summary = pd.DataFrame({
        "Ticket_Channel": [
            "Closed Loop",
            "QR Tickets",
            "NCMC"
        ],
        "Total_Ridership": [
            df["Closed Loop (Ridership)"].sum(),
            df["QR Tickets (Ridership)"].sum(),
            df["NCMC (Ridership)"].sum()
        ]
    })

    channel_summary["Share_Pct"] = (
        channel_summary["Total_Ridership"]
        / channel_summary["Total_Ridership"].sum() * 100
    )

    # Export tables
    df.to_csv(TABLE_DIR / "metro_advanced_monthly.csv", index=False)
    yearly.to_csv(TABLE_DIR / "metro_yearly_performance.csv", index=False)
    seasonality.to_csv(TABLE_DIR / "metro_seasonality.csv", index=False)
    channel_summary.to_csv(TABLE_DIR / "metro_channel_analysis.csv", index=False)

    # Chart 1: Monthly ridership and rolling average
    fig, ax = plt.subplots()

    ax.plot(
        df["Month"],
        df["Total Passenger Flow"],
        marker="o",
        markersize=3,
        label="Monthly Ridership"
    )

    ax.plot(
        df["Month"],
        df["Three_Month_Rolling_Average"],
        linewidth=2.5,
        label="3-Month Rolling Average"
    )

    ax.set_title("Chennai Metro - Monthly Ridership Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Passenger Flow")
    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "metro_advanced_trend.png")
    plt.close(fig)

    # Chart 2: Seasonality
    fig, ax = plt.subplots()

    ax.bar(
        seasonality["Month_Name"],
        seasonality["Total Passenger Flow"]
    )

    ax.axhline(
        overall_average,
        linestyle="--",
        label="Overall Monthly Average"
    )

    ax.set_title("Metro Ridership - Calendar Month Seasonality")
    ax.set_xlabel("Calendar Month")
    ax.set_ylabel("Average Passenger Flow")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "metro_seasonality.png")
    plt.close(fig)

    # Chart 3: Channel contribution
    fig, ax = plt.subplots()

    ax.pie(
        channel_summary["Total_Ridership"],
        labels=channel_summary["Ticket_Channel"],
        autopct="%1.1f%%",
        startangle=90
    )

    ax.set_title("Metro Ticket Channel Contribution")

    fig.tight_layout()
    fig.savefig(CHART_DIR / "metro_channel_contribution.png")
    plt.close(fig)

    latest = df.iloc[-1]
    highest = df.loc[df["Total Passenger Flow"].idxmax()]
    lowest = df.loc[df["Total Passenger Flow"].idxmin()]

    print(f"Average monthly ridership : {overall_average:,.0f}")
    print(f"Latest monthly ridership  : {latest['Total Passenger Flow']:,.0f}")
    print(f"Highest month             : {highest['Month'].strftime('%b %Y')}")
    print(f"Lowest month              : {lowest['Month'].strftime('%b %Y')}")

    return {
        "monthly": df,
        "yearly": yearly,
        "seasonality": seasonality,
        "channels": channel_summary
    }


# ============================================================
# 4. MTC ADVANCED OPERATIONAL ANALYTICS
# ============================================================

def analyze_mtc(mtc):

    print("\n2. MTC ADVANCED OPERATIONAL ANALYTICS")
    print("-" * 65)

    df = mtc.copy()

    # Convert long format into analytical wide format
    wide = df.pivot_table(
        index="Financial_Year",
        columns="Item",
        values="Value",
        aggfunc="first"
    ).reset_index()

    wide = wide.sort_values("Financial_Year").reset_index(drop=True)

    # Important operational indicators
    important_metrics = [
        "% OF FLEET UTILIZATION",
        "% OF OCCUPANCY",
        "TOTAL FLEET",
        "PASSENGER/DAY (IN LAKHS)",
        "AVERAGE AGE OF BUS",
        "BREAKDOWNS",
        "KM EFFICIENCY %",
        "KM/BUS/DAY",
        "ACCT/1,00,000 KM",
        "NEW BUSES PUT ON ROAD"
    ]

    available_metrics = [
        metric for metric in important_metrics
        if metric in wide.columns
    ]

    # Year-over-year changes
    changes = wide[["Financial_Year"] + available_metrics].copy()

    for metric in available_metrics:
        changes[f"{metric}_Change"] = changes[metric].diff()

        changes[f"{metric}_Growth_Pct"] = (
            changes[metric].pct_change() * 100
        )

    # Operational efficiency summary
    summary_rows = []

    for metric in available_metrics:

        values = wide[metric].dropna()

        if values.empty:
            continue

        summary_rows.append({
            "Indicator": metric,
            "First_Year_Value": values.iloc[0],
            "Latest_Value": values.iloc[-1],
            "Absolute_Change": values.iloc[-1] - values.iloc[0],
            "Minimum": values.min(),
            "Maximum": values.max(),
            "Average": values.mean()
        })

    operational_summary = pd.DataFrame(summary_rows)

    # Correlation analysis across financial-year indicators
    correlation_data = wide[available_metrics].corr(
        method="pearson",
        min_periods=3
    )

    # Export tables
    wide.to_csv(TABLE_DIR / "mtc_advanced_performance.csv", index=False)
    changes.to_csv(TABLE_DIR / "mtc_yearly_changes.csv", index=False)

    operational_summary.to_csv(
        TABLE_DIR / "mtc_operational_summary.csv",
        index=False
    )

    correlation_data.to_csv(
        TABLE_DIR / "mtc_correlation_matrix.csv"
    )

    # Chart 4: Fleet and passenger demand
    fig, ax1 = plt.subplots()

    ax1.plot(
        wide["Financial_Year"],
        wide["TOTAL FLEET"],
        marker="o",
        linewidth=2,
        label="Total Fleet"
    )

    ax1.set_ylabel("Total Fleet")
    ax1.set_xlabel("Financial Year")

    ax2 = ax1.twinx()

    ax2.plot(
        wide["Financial_Year"],
        wide["PASSENGER/DAY (IN LAKHS)"],
        marker="s",
        linestyle="--",
        label="Passengers Per Day"
    )

    ax2.set_ylabel("Passengers Per Day (Lakhs)")

    ax1.set_title("MTC Fleet Size vs Passenger Demand")
    ax1.tick_params(axis="x", rotation=30)
    ax1.grid(alpha=0.2)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "mtc_fleet_vs_demand.png")
    plt.close(fig)

    # Chart 5: Utilization and occupancy
    fig, ax = plt.subplots()

    ax.plot(
        wide["Financial_Year"],
        wide["% OF FLEET UTILIZATION"],
        marker="o",
        label="Fleet Utilization"
    )

    ax.plot(
        wide["Financial_Year"],
        wide["% OF OCCUPANCY"],
        marker="s",
        label="Occupancy"
    )

    ax.set_title("MTC Fleet Utilization vs Occupancy")
    ax.set_xlabel("Financial Year")
    ax.set_ylabel("Percentage")
    ax.set_ylim(bottom=0)
    ax.tick_params(axis="x", rotation=30)
    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "mtc_utilization_occupancy.png")
    plt.close(fig)

    # Chart 6: Operational efficiency
    fig, ax = plt.subplots()

    ax.plot(
        wide["Financial_Year"],
        wide["KM EFFICIENCY %"],
        marker="o",
        label="KM Efficiency"
    )

    ax.set_title("MTC Kilometre Efficiency Trend")
    ax.set_xlabel("Financial Year")
    ax.set_ylabel("Efficiency (%)")
    ax.tick_params(axis="x", rotation=30)
    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "mtc_km_efficiency.png")
    plt.close(fig)

    # Chart 7: Correlation matrix
    fig, ax = plt.subplots(figsize=(12, 9))

    image = ax.imshow(
        correlation_data,
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        aspect="auto"
    )

    ax.set_xticks(range(len(correlation_data.columns)))
    ax.set_yticks(range(len(correlation_data.index)))

    ax.set_xticklabels(
        correlation_data.columns,
        rotation=90,
        fontsize=8
    )

    ax.set_yticklabels(
        correlation_data.index,
        fontsize=8
    )

    ax.set_title("MTC Operational Indicator Correlations")

    fig.colorbar(image, ax=ax, label="Pearson Correlation")

    fig.tight_layout()
    fig.savefig(CHART_DIR / "mtc_correlation_heatmap.png")
    plt.close(fig)

    latest = wide.iloc[-1]

    print(f"Latest financial year : {latest['Financial_Year']}")
    print(f"Latest fleet size     : {latest['TOTAL FLEET']:,.0f}")
    print(
        f"Fleet utilization     : "
        f"{latest['% OF FLEET UTILIZATION']:.2f}%"
    )
    print(
        f"Occupancy             : "
        f"{latest['% OF OCCUPANCY']:.2f}%"
    )

    return {
        "wide": wide,
        "changes": changes,
        "summary": operational_summary,
        "correlation": correlation_data
    }


# ============================================================
# 5. ROAD SAFETY ADVANCED ANALYTICS
# ============================================================

def analyze_road_safety(road):

    print("\n3. ROAD SAFETY ADVANCED ANALYTICS")
    print("-" * 65)

    df = road.copy()

    df["Year"] = df["Year"].astype(int)

    # Accident severity percentages
    df["Fatal_Accident_Share_Pct"] = (
        df["Fatal_Accidents"] / df["Total_Accidents"] * 100
    )

    df["Grievous_Accident_Share_Pct"] = (
        df["Grievous_Injury_Accidents"]
        / df["Total_Accidents"] * 100
    )

    df["Minor_Accident_Share_Pct"] = (
        df["Minor_Injury_Accidents"]
        / df["Total_Accidents"] * 100
    )

    df["Non_Injury_Accident_Share_Pct"] = (
        df["Non_Injury_Accidents"]
        / df["Total_Accidents"] * 100
    )

    # Fatalities per 1,000 reported accidents
    df["Fatalities_Per_1000_Accidents"] = (
        df["Fatal_Killed"] / df["Total_Accidents"] * 1000
    )

    # Year-over-year changes
    df["Accident_Growth_Pct"] = (
        df["Total_Accidents"].pct_change() * 100
    )

    df["Fatality_Growth_Pct"] = (
        df["Fatal_Killed"].pct_change() * 100
    )

    df["Five_Year_Accident_Average"] = (
        df["Total_Accidents"].rolling(5, min_periods=3).mean()
    )

    # Severity summary
    severity_summary = pd.DataFrame({
        "Accident_Type": [
            "Fatal",
            "Grievous Injury",
            "Minor Injury",
            "Non Injury"
        ],
        "Total_Accidents": [
            df["Fatal_Accidents"].sum(),
            df["Grievous_Injury_Accidents"].sum(),
            df["Minor_Injury_Accidents"].sum(),
            df["Non_Injury_Accidents"].sum()
        ]
    })

    severity_summary["Share_Pct"] = (
        severity_summary["Total_Accidents"]
        / severity_summary["Total_Accidents"].sum() * 100
    )

    # Data validation issues are preserved
    validation_issues = df[
        (~df["Accident_Total_Match"].astype(bool))
        | (~df["Persons_Total_Match"].astype(bool))
    ].copy()

    # Export tables
    df.to_csv(TABLE_DIR / "road_safety_advanced_analysis.csv", index=False)

    severity_summary.to_csv(
        TABLE_DIR / "road_accident_severity_summary.csv",
        index=False
    )

    validation_issues.to_csv(
        TABLE_DIR / "road_safety_validation_issues.csv",
        index=False
    )

    # Chart 8: Accident and fatality trends
    fig, ax1 = plt.subplots()

    ax1.plot(
        df["Year"],
        df["Total_Accidents"],
        label="Total Accidents",
        linewidth=2
    )

    ax1.set_xlabel("Year")
    ax1.set_ylabel("Total Accidents")

    ax2 = ax1.twinx()

    ax2.plot(
        df["Year"],
        df["Fatal_Killed"],
        linestyle="--",
        label="Fatalities"
    )

    ax2.set_ylabel("Fatalities")

    ax1.set_title("Chennai Road Accidents and Fatalities")
    ax1.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "road_accident_fatality_trends.png")
    plt.close(fig)

    # Chart 9: Accident severity
    fig, ax = plt.subplots()

    ax.bar(
        severity_summary["Accident_Type"],
        severity_summary["Total_Accidents"]
    )

    ax.set_title("Road Accidents by Severity Category")
    ax.set_xlabel("Accident Category")
    ax.set_ylabel("Recorded Accidents")
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "road_accident_severity.png")
    plt.close(fig)

    # Chart 10: Fatalities per 1,000 accidents
    fig, ax = plt.subplots()

    ax.plot(
        df["Year"],
        df["Fatalities_Per_1000_Accidents"],
        marker="o"
    )

    ax.set_title("Fatalities per 1,000 Reported Accidents")
    ax.set_xlabel("Year")
    ax.set_ylabel("Fatalities per 1,000 Accidents")
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(CHART_DIR / "road_fatality_rate.png")
    plt.close(fig)

    highest_accidents = df.loc[df["Total_Accidents"].idxmax()]
    highest_fatalities = df.loc[df["Fatal_Killed"].idxmax()]

    print(f"Highest accident year : {int(highest_accidents['Year'])}")
    print(f"Highest fatalities    : {int(highest_fatalities['Year'])}")
    print(f"Validation issue years: {len(validation_issues)}")

    return {
        "annual": df,
        "severity": severity_summary,
        "validation": validation_issues
    }


# ============================================================
# 6. INTEGRATED STATISTICAL ANALYSIS
# ============================================================

def integrated_analysis(metro_results, mtc_results, road_results):

    print("\n4. INTEGRATED STATISTICAL ANALYSIS")
    print("-" * 65)

    metro = metro_results["monthly"]
    mtc = mtc_results["wide"]
    road = road_results["annual"]

    # Metro correlation between monthly ticket channels
    metro_metrics = metro[
        [
            "Closed Loop (Ridership)",
            "QR Tickets (Ridership)",
            "NCMC (Ridership)",
            "Total Passenger Flow"
        ]
    ]

    metro_correlation = metro_metrics.corr()

    metro_correlation.to_csv(
        TABLE_DIR / "metro_correlation_matrix.csv"
    )

    # MTC correlation already uses the six financial-year observations.
    # Small sample size means results are exploratory, not causal.

    # Road safety correlations
    road_metrics = road[
        [
            "Total_Accidents",
            "Fatal_Accidents",
            "Fatal_Killed",
            "Grievous_Injury_Accidents",
            "Minor_Injury_Accidents",
            "Non_Injury_Accidents"
        ]
    ]

    road_correlation = road_metrics.corr()

    road_correlation.to_csv(
        TABLE_DIR / "road_safety_correlation_matrix.csv"
    )

    print("Metro correlation matrix generated.")
    print("MTC correlation matrix generated.")
    print("Road safety correlation matrix generated.")

    return {
        "metro_correlation": metro_correlation,
        "mtc_correlation": mtc_results["correlation"],
        "road_correlation": road_correlation
    }


# ============================================================
# 7. AUTOMATED ANALYTICAL INSIGHTS
# ============================================================

def generate_insights(metro_results, mtc_results, road_results):

    print("\n5. GENERATING AUTOMATED INSIGHTS")
    print("-" * 65)

    metro = metro_results["monthly"]
    mtc = mtc_results["wide"]
    road = road_results["annual"]

    insights = []

    # Metro insights
    latest_metro = metro.iloc[-1]

    highest_metro = metro.loc[
        metro["Total Passenger Flow"].idxmax()
    ]

    lowest_metro = metro.loc[
        metro["Total Passenger Flow"].idxmin()
    ]

    insights.append(
        "METRO RIDERSHIP: The latest recorded monthly passenger flow "
        f"was {latest_metro['Total Passenger Flow']:,.0f} "
        f"in {latest_metro['Month'].strftime('%B %Y')}."
    )

    insights.append(
        "METRO PEAK: The highest monthly passenger flow was "
        f"{highest_metro['Total Passenger Flow']:,.0f} "
        f"in {highest_metro['Month'].strftime('%B %Y')}."
    )

    insights.append(
        "METRO LOW: The lowest monthly passenger flow was "
        f"{lowest_metro['Total Passenger Flow']:,.0f} "
        f"in {lowest_metro['Month'].strftime('%B %Y')}."
    )

    # MTC insights
    first_mtc = mtc.iloc[0]
    latest_mtc = mtc.iloc[-1]

    fleet_change = (
        latest_mtc["TOTAL FLEET"] - first_mtc["TOTAL FLEET"]
    )

    utilization_change = (
        latest_mtc["% OF FLEET UTILIZATION"]
        - first_mtc["% OF FLEET UTILIZATION"]
    )

    passenger_change = (
        latest_mtc["PASSENGER/DAY (IN LAKHS)"]
        - first_mtc["PASSENGER/DAY (IN LAKHS)"]
    )

    insights.append(
        "MTC FLEET: Total fleet changed by "
        f"{fleet_change:+,.0f} buses between "
        f"{first_mtc['Financial_Year']} and "
        f"{latest_mtc['Financial_Year']}."
    )

    insights.append(
        "MTC UTILIZATION: Fleet utilization changed by "
        f"{utilization_change:+.2f} percentage points "
        "over the recorded financial years."
    )

    insights.append(
        "MTC PASSENGER DEMAND: Daily passenger volume changed by "
        f"{passenger_change:+.2f} lakh passengers "
        "between the first and latest recorded financial years."
    )

    # Road safety insights
    highest_accidents = road.loc[
        road["Total_Accidents"].idxmax()
    ]

    highest_fatalities = road.loc[
        road["Fatal_Killed"].idxmax()
    ]

    latest_road = road.iloc[-1]

    insights.append(
        "ROAD SAFETY: The highest recorded accident total was "
        f"{highest_accidents['Total_Accidents']:,.0f} "
        f"in {int(highest_accidents['Year'])}."
    )

    insights.append(
        "ROAD FATALITIES: The highest recorded fatalities were "
        f"{highest_fatalities['Fatal_Killed']:,.0f} "
        f"in {int(highest_fatalities['Year'])}."
    )

    insights.append(
        "LATEST ROAD DATA: The latest recorded year was "
        f"{int(latest_road['Year'])}, with "
        f"{latest_road['Total_Accidents']:,.0f} reported accidents."
    )

    # Data quality insight
    issues = road_results["validation"]

    insights.append(
        "DATA QUALITY: "
        f"{len(issues)} road-safety years contain discrepancies "
        "between reported totals and component fields. "
        "Original source values have been retained."
    )

    # Save report
    report_path = OUTPUT_DIR / "advanced_mobility_insights.txt"

    with open(report_path, "w", encoding="utf-8") as file:

        file.write("=" * 70 + "\n")
        file.write("CHENNAI URBAN MOBILITY - ADVANCED ANALYTICAL INSIGHTS\n")
        file.write("=" * 70 + "\n\n")

        for index, insight in enumerate(insights, start=1):
            file.write(f"{index}. {insight}\n\n")

        file.write("\nANALYTICAL LIMITATIONS\n")
        file.write("-" * 70 + "\n")
        file.write(
            "The datasets have different reporting frequencies "
            "and coverage periods.\n"
        )
        file.write(
            "MTC correlations use only six annual observations "
            "and should be interpreted cautiously.\n"
        )
        file.write(
            "Correlation does not establish causation.\n"
        )
        file.write(
            "The road-safety dataset contains known source-total "
            "discrepancies. Original values have been preserved.\n"
        )
        file.write(
            "Metro calendar-month seasonality is descriptive and "
            "based on the available historical observations.\n"
        )

    print(f"Generated {len(insights)} automated insights.")

    for insight in insights:
        print("\n" + insight)

    return insights


# ============================================================
# 8. FINAL EXECUTION
# ============================================================

def main():

    metro, mtc, road = load_datasets()

    metro_results = analyze_metro(metro)
    mtc_results = analyze_mtc(mtc)
    road_results = analyze_road_safety(road)

    statistical_results = integrated_analysis(
        metro_results,
        mtc_results,
        road_results
    )

    insights = generate_insights(
        metro_results,
        mtc_results,
        road_results
    )

    print("\n" + "=" * 65)
    print("DAY 9 ADVANCED ANALYTICS COMPLETED")
    print("=" * 65)

    print(f"\nOutput directory: {OUTPUT_DIR}")
    print(f"Charts directory: {CHART_DIR}")
    print(f"Tables directory: {TABLE_DIR}")

    print("\nGenerated analytical charts: 10")
    print("Generated analytical insight report: 1")
    print("Advanced analytics execution successful.")


if __name__ == "__main__":
    main()
