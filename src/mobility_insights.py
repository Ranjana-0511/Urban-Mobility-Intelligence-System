
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs" / "mobility_insights"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

metro = pd.read_csv(DATA_DIR / "chennai_metro_cleaned.csv")
mtc = pd.read_csv(DATA_DIR / "chennai_mtc_cleaned.csv")
crashes = pd.read_csv(DATA_DIR / "chennai_road_crashes_cleaned.csv")

# ==========================================
# 3. VALIDATE REQUIRED COLUMNS
# ==========================================

required = {
    "metro": ["Month", "Total Passenger Flow"],
    "mtc": ["Item", "Financial_Year", "Value"],
    "crashes": ["Year", "Total_Accidents", "Fatal_Accidents", "Fatal_Killed"]
}

datasets = {
    "metro": metro,
    "mtc": mtc,
    "crashes": crashes
}

for name, columns in required.items():
    missing = [col for col in columns if col not in datasets[name].columns]

    if missing:
        raise ValueError(
            f"Missing columns in {name} dataset: {missing}"
        )

# ==========================================
# 4. CLEAN AND SORT
# ==========================================

metro["Month"] = pd.to_datetime(metro["Month"])
metro["Total Passenger Flow"] = pd.to_numeric(
    metro["Total Passenger Flow"], errors="coerce"
)
metro = metro.sort_values("Month")

mtc["Value"] = pd.to_numeric(mtc["Value"], errors="coerce")
mtc = mtc.sort_values("Financial_Year")

crashes["Year"] = pd.to_numeric(crashes["Year"], errors="coerce")
crashes = crashes.sort_values("Year")

# ==========================================
# 5. KPI CALCULATION
# ==========================================

kpis = []

def add_kpi(name, category, latest_period, latest_value,
            previous_period, previous_value):

    latest_value = float(latest_value)
    previous_value = float(previous_value)

    change = latest_value - previous_value

    percentage_change = (
        (change / abs(previous_value)) * 100
        if previous_value != 0 else None
    )

    kpis.append({
        "Category": category,
        "KPI": name,
        "Latest_Period": str(latest_period),
        "Latest_Value": round(latest_value, 2),
        "Previous_Period": str(previous_period),
        "Previous_Value": round(previous_value, 2),
        "Absolute_Change": round(change, 2),
        "Percentage_Change": (
            round(percentage_change, 2)
            if percentage_change is not None else None
        )
    })

# ==========================================
# 6. METRO ANALYSIS
# ==========================================

metro_valid = metro.dropna(
    subset=["Month", "Total Passenger Flow"]
)

first = metro_valid.iloc[0]
latest = metro_valid.iloc[-1]

add_kpi(
    "Monthly Metro Passenger Flow",
    "Metro",
    latest["Month"].date(),
    latest["Total Passenger Flow"],
    first["Month"].date(),
    first["Total Passenger Flow"]
)

# ==========================================
# 7. MTC BUS ANALYSIS
# ==========================================

mtc_indicators = [
    ("TOTAL FLEET", "Total Bus Fleet"),
    ("% OF FLEET UTILIZATION", "Fleet Utilization"),
    ("PASSENGER/DAY (IN LAKHS)", "Passengers Per Day (Lakhs)"),
    ("BREAKDOWNS", "Bus Breakdowns")
]

for item, label in mtc_indicators:

    data = mtc[mtc["Item"] == item].dropna(
        subset=["Value"]
    ).sort_values("Financial_Year")

    if data.empty:
        print(f"WARNING: MTC indicator not found: {item}")
        continue

    first = data.iloc[0]
    latest = data.iloc[-1]

    add_kpi(
        label,
        "MTC Bus",
        latest["Financial_Year"],
        latest["Value"],
        first["Financial_Year"],
        first["Value"]
    )

# ==========================================
# 8. ROAD SAFETY ANALYSIS
# ==========================================

crash_metrics = [
    ("Total_Accidents", "Total Road Accidents"),
    ("Fatal_Accidents", "Fatal Accidents"),
    ("Fatal_Killed", "Road Accident Fatalities")
]

for column, label in crash_metrics:

    data = crashes.dropna(
        subset=["Year", column]
    )

    first = data.iloc[0]
    latest = data.iloc[-1]

    add_kpi(
        label,
        "Road Safety",
        int(latest["Year"]),
        latest[column],
        int(first["Year"]),
        first[column]
    )

# ==========================================
# 9. SAVE KPI SUMMARY
# ==========================================

kpi_df = pd.DataFrame(kpis)

kpi_df.to_csv(
    OUTPUT_DIR / "mobility_kpi_summary.csv",
    index=False
)

# ==========================================
# 10. SAVE TEXT REPORT
# ==========================================

with open(
    OUTPUT_DIR / "mobility_insights_report.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("CHENNAI URBAN MOBILITY INTELLIGENCE\n")
    file.write("=" * 55 + "\n\n")

    file.write("DATASET COVERAGE\n")
    file.write("-" * 55 + "\n")

    file.write(
        f"Metro: {metro['Month'].min()} to "
        f"{metro['Month'].max()}\n"
    )

    file.write(
        f"MTC: {mtc['Financial_Year'].min()} to "
        f"{mtc['Financial_Year'].max()}\n"
    )

    file.write(
        f"Road Crashes: {int(crashes['Year'].min())} to "
        f"{int(crashes['Year'].max())}\n\n"
    )

    file.write("KEY PERFORMANCE INDICATORS\n")
    file.write("-" * 55 + "\n")

    for _, row in kpi_df.iterrows():

        file.write(f"\n{row['KPI']}\n")
        file.write(
            f"Latest: {row['Latest_Value']} "
            f"({row['Latest_Period']})\n"
        )
        file.write(
            f"Previous: {row['Previous_Value']} "
            f"({row['Previous_Period']})\n"
        )
        file.write(
            f"Change: {row['Absolute_Change']}\n"
        )
        file.write(
            f"Percentage change: "
            f"{row['Percentage_Change']}%\n"
        )

    file.write(
        "\nNote: These are first-versus-last observation "
        "comparisons, not causal relationships.\n"
    )

# ==========================================
# 11. CREATE MTC KPI CHART
# ==========================================

chart_metrics = kpi_df[
    kpi_df["KPI"].isin([
        "Total Bus Fleet",
        "Fleet Utilization",
        "Passengers Per Day (Lakhs)",
        "Bus Breakdowns"
    ])
]

fig, axes = plt.subplots(2, 2, figsize=(14, 9))

for ax, (_, row) in zip(
    axes.flatten(), chart_metrics.iterrows()
):

    values = [
        row["Previous_Value"],
        row["Latest_Value"]
    ]

    labels = [
        row["Previous_Period"],
        row["Latest_Period"]
    ]

    ax.bar(labels, values)
    ax.set_title(row["KPI"])
    ax.grid(axis="y", alpha=0.25)

    for i, value in enumerate(values):
        ax.text(
            i, value,
            f"{value:,.2f}",
            ha="center",
            va="bottom"
        )

plt.suptitle(
    "Chennai MTC Operational KPI Comparison",
    fontsize=15
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "mtc_operational_kpi_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 12. FINAL OUTPUT
# ==========================================

print("\nCHENNAI URBAN MOBILITY INTELLIGENCE")
print("=" * 55)

print("\nCOMBINED KPI RESULTS:\n")

print(
    kpi_df[
        ["Category", "KPI", "Latest_Value",
         "Percentage_Change"]
    ].to_string(index=False)
)

print("\nGENERATED FILES:")

for output_file in sorted(OUTPUT_DIR.iterdir()):
    print(output_file.name)

print("\nDAY 5 ANALYSIS COMPLETED SUCCESSFULLY!")
