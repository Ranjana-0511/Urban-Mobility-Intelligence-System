
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "chennai_road_crashes_cleaned.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "road_crashes_eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned data
df = pd.read_csv(INPUT_FILE)
df = df.sort_values("Year").reset_index(drop=True)

print("\nCHENNAI ROAD CRASHES – EDA REPORT")
print("=" * 50)

print("\nYear range:", df["Year"].min(), "to", df["Year"].max())
print("Total records:", len(df))

print("\nMissing values:")
print(df.isna().sum())

# --------------------------------
# 1. TOTAL ACCIDENTS TREND
# --------------------------------

plt.figure(figsize=(12, 5))
plt.plot(df["Year"], df["Total_Accidents"], marker="o")
plt.title("Chennai – Total Road Accidents (1998–2025)")
plt.xlabel("Year")
plt.ylabel("Total Accidents")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "total_accidents_trend.png", dpi=300)
plt.close()

# --------------------------------
# 2. FATAL ACCIDENTS AND DEATHS
# --------------------------------

plt.figure(figsize=(12, 5))
plt.plot(df["Year"], df["Fatal_Accidents"],
         marker="o", label="Fatal Accidents")
plt.plot(df["Year"], df["Fatal_Killed"],
         marker="s", label="Fatalities")

plt.title("Chennai – Fatal Accidents and Fatalities")
plt.xlabel("Year")
plt.ylabel("Count")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "fatal_accidents_and_deaths.png", dpi=300)
plt.close()

# --------------------------------
# 3. INJURY ACCIDENT TRENDS
# --------------------------------

plt.figure(figsize=(12, 5))
plt.plot(df["Year"], df["Grievous_Injury_Accidents"],
         marker="o", label="Grievous Injury Accidents")
plt.plot(df["Year"], df["Minor_Injury_Accidents"],
         marker="s", label="Minor Injury Accidents")

plt.title("Chennai – Injury Accident Trends")
plt.xlabel("Year")
plt.ylabel("Number of Accidents")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "injury_accident_trends.png", dpi=300)
plt.close()

# --------------------------------
# 4. NON-INJURY ACCIDENTS
# --------------------------------

plt.figure(figsize=(12, 5))
plt.bar(df["Year"], df["Non_Injury_Accidents"])
plt.title("Chennai – Non-Injury Road Accidents")
plt.xlabel("Year")
plt.ylabel("Number of Accidents")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "non_injury_accidents.png", dpi=300)
plt.close()

# --------------------------------
# 5. PERSONS INVOLVED
# --------------------------------

plt.figure(figsize=(12, 5))
plt.plot(df["Year"], df["Total_Persons_Involved"], marker="o")
plt.title("Chennai – Total Persons Involved in Road Accidents")
plt.xlabel("Year")
plt.ylabel("Persons Involved")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "persons_involved_trend.png", dpi=300)
plt.close()

# --------------------------------
# 6. YEARLY SUMMARY
# --------------------------------

summary = df[
    [
        "Year",
        "Total_Accidents",
        "Fatal_Accidents",
        "Fatal_Killed",
        "Grievous_Injury_Accidents",
        "Grievous_Injury_Injured",
        "Minor_Injury_Accidents",
        "Minor_Injury_Injured",
        "Non_Injury_Accidents",
        "Total_Persons_Involved",
        "Accident_Total_Match",
        "Persons_Total_Match"
    ]
].copy()

summary.to_csv(
    OUTPUT_DIR / "road_crashes_eda_summary.csv",
    index=False
)

# --------------------------------
# 7. KEY FINDINGS
# --------------------------------

print("\nKEY FINDINGS")
print("=" * 50)

highest = df.loc[df["Total_Accidents"].idxmax()]
lowest = df.loc[df["Total_Accidents"].idxmin()]
highest_fatal = df.loc[df["Fatal_Killed"].idxmax()]

print(
    f"\nHighest accidents: {int(highest['Total_Accidents']):,} "
    f"in {int(highest['Year'])}"
)

print(
    f"Lowest accidents: {int(lowest['Total_Accidents']):,} "
    f"in {int(lowest['Year'])}"
)

print(
    f"Highest fatalities: {int(highest_fatal['Fatal_Killed']):,} "
    f"in {int(highest_fatal['Year'])}"
)

print("\nAccident validation:")
print(df["Accident_Total_Match"].value_counts(dropna=False))

print("\nPersons validation:")
print(df["Persons_Total_Match"].value_counts(dropna=False))

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Charts and summary saved in:", OUTPUT_DIR)
