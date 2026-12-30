
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "chennai_metro_cleaned.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "metro_eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned data
df = pd.read_csv(INPUT_FILE)

# Convert Month to datetime
df["Month"] = pd.to_datetime(df["Month"])

# Sort chronologically
df = df.sort_values("Month").reset_index(drop=True)

# Columns used in analysis
ridership_columns = [
    "Closed Loop (Ridership)",
    "QR Tickets (Ridership)",
    "NCMC (Ridership)"
]

# --------------------------------
# 1. DATASET OVERVIEW
# --------------------------------

print("\nCHENNAI METRO – EDA REPORT")
print("=" * 45)

print("Total records:", len(df))
print("Period:", df["Month"].min().strftime("%b %Y"),
      "to", df["Month"].max().strftime("%b %Y"))

print("\nMissing values:")
print(df.isna().sum())

print("\nRIDERSHIP SUMMARY:")
print(df["Total Passenger Flow"].describe())

print("\nTOP 5 MONTHS BY PASSENGER FLOW:")
print(
    df.nlargest(5, "Total Passenger Flow")[
        ["Month", "Total Passenger Flow"]
    ].to_string(index=False)
)

print("\nLOWEST 5 MONTHS BY PASSENGER FLOW:")
print(
    df.nsmallest(5, "Total Passenger Flow")[
        ["Month", "Total Passenger Flow"]
    ].to_string(index=False)
)

# --------------------------------
# 2. MONTHLY RIDERSHIP TREND
# --------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    df["Month"],
    df["Total Passenger Flow"],
    marker="o",
    linewidth=2
)

plt.title("Chennai Metro – Monthly Ridership Trend")
plt.xlabel("Month")
plt.ylabel("Total Passenger Flow")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "monthly_ridership_trend.png",
    dpi=300
)
plt.close()

# --------------------------------
# 3. TICKET CHANNEL ANALYSIS
# --------------------------------

channel_totals = df[ridership_columns].sum(min_count=1)

print("\nRIDERSHIP BY TICKET CHANNEL:")
print(channel_totals)

plt.figure(figsize=(9, 6))

channel_totals.plot(
    kind="bar"
)

plt.title("Chennai Metro – Ridership by Ticket Channel")
plt.xlabel("Ticket Channel")
plt.ylabel("Total Ridership")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "ticket_channel_analysis.png",
    dpi=300
)
plt.close()

# --------------------------------
# 4. MONTHLY TICKET CHANNEL TRENDS
# --------------------------------

plt.figure(figsize=(12, 6))

for col in ridership_columns:
    plt.plot(
        df["Month"],
        df[col],
        marker="o",
        label=col
    )

plt.title("Monthly Ridership by Ticket Channel")
plt.xlabel("Month")
plt.ylabel("Ridership")
plt.xticks(rotation=45)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "monthly_ticket_channel_trends.png",
    dpi=300
)
plt.close()

# --------------------------------
# 5. EXPORT SUMMARY
# --------------------------------

summary = pd.DataFrame({
    "Metric": [
        "Total Passenger Flow",
        "Average Monthly Passenger Flow",
        "Highest Monthly Passenger Flow",
        "Lowest Monthly Passenger Flow",
        "Number of Months"
    ],
    "Value": [
        df["Total Passenger Flow"].sum(),
        df["Total Passenger Flow"].mean(),
        df["Total Passenger Flow"].max(),
        df["Total Passenger Flow"].min(),
        len(df)
    ]
})

summary.to_csv(
    OUTPUT_DIR / "metro_eda_summary.csv",
    index=False
)

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Charts and summary saved in:", OUTPUT_DIR)
