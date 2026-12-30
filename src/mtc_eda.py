
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------
# PROJECT PATHS
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "chennai_mtc_cleaned.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "mtc_eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------
# LOAD DATA
# --------------------------------

df = pd.read_csv(INPUT_FILE)

# Convert annual indicators into a wide-format table
wide_df = df.pivot(
    index="Financial_Year",
    columns="Item",
    values="Value"
)

# Maintain chronological order
wide_df = wide_df.sort_index()

print("\nCHENNAI MTC – EDA REPORT")
print("=" * 50)

print("\nFinancial years:")
print(wide_df.index.tolist())

print("\nDataset shape:", wide_df.shape)

print("\nMissing values:")
print(wide_df.isna().sum())

# --------------------------------
# 1. FLEET GROWTH ANALYSIS
# --------------------------------

fleet = wide_df["TOTAL FLEET"]

print("\nTOTAL FLEET:")
print(fleet.to_string())

plt.figure(figsize=(10, 5))
plt.plot(fleet.index, fleet.values, marker="o", linewidth=2)
plt.title("Chennai MTC – Total Bus Fleet")
plt.xlabel("Financial Year")
plt.ylabel("Number of Buses")
plt.xticks(rotation=30)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "mtc_fleet_growth.png", dpi=300)
plt.close()

# --------------------------------
# 2. PASSENGER DEMAND ANALYSIS
# --------------------------------

passengers = wide_df["PASSENGER/DAY (IN LAKHS)"]

print("\nPASSENGERS PER DAY (LAKHS):")
print(passengers.to_string())

plt.figure(figsize=(10, 5))
plt.plot(passengers.index, passengers.values, marker="o", linewidth=2)
plt.title("Chennai MTC – Daily Passenger Demand")
plt.xlabel("Financial Year")
plt.ylabel("Passengers per Day (Lakhs)")
plt.xticks(rotation=30)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "mtc_passenger_demand.png", dpi=300)
plt.close()

# --------------------------------
# 3. FLEET UTILIZATION AND OCCUPANCY
# --------------------------------

utilization = wide_df["% OF FLEET UTILIZATION"]
occupancy = wide_df["% OF OCCUPANCY"]

plt.figure(figsize=(10, 5))
plt.plot(utilization.index, utilization.values,
         marker="o", label="Fleet Utilization")
plt.plot(occupancy.index, occupancy.values,
         marker="s", label="Occupancy")

plt.title("Chennai MTC – Utilization vs Occupancy")
plt.xlabel("Financial Year")
plt.ylabel("Percentage (%)")
plt.xticks(rotation=30)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "mtc_utilization_occupancy.png", dpi=300)
plt.close()

# --------------------------------
# 4. BUS BREAKDOWN ANALYSIS
# --------------------------------

breakdowns = wide_df["BREAKDOWNS"]

plt.figure(figsize=(10, 5))
plt.bar(breakdowns.index, breakdowns.values)
plt.title("Chennai MTC – Annual Bus Breakdowns")
plt.xlabel("Financial Year")
plt.ylabel("Number of Breakdowns")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "mtc_breakdowns.png", dpi=300)
plt.close()

# --------------------------------
# 5. AVERAGE BUS AGE ANALYSIS
# --------------------------------

bus_age = wide_df["AVERAGE AGE OF BUS"]

plt.figure(figsize=(10, 5))
plt.plot(bus_age.index, bus_age.values, marker="o", linewidth=2)
plt.title("Chennai MTC – Average Age of Buses")
plt.xlabel("Financial Year")
plt.ylabel("Average Age (Years)")
plt.xticks(rotation=30)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "mtc_average_bus_age.png", dpi=300)
plt.close()

# --------------------------------
# 6. OPERATIONAL SUMMARY
# --------------------------------

summary_metrics = [
    "TOTAL FLEET",
    "PASSENGER/DAY (IN LAKHS)",
    "% OF FLEET UTILIZATION",
    "% OF OCCUPANCY",
    "BREAKDOWNS",
    "AVERAGE AGE OF BUS",
    "KM EFFICIENCY %"
]

summary = wide_df[summary_metrics].T
summary.columns.name = "Financial_Year"
summary.to_csv(OUTPUT_DIR / "mtc_eda_summary.csv")

# --------------------------------
# 7. KEY FINDINGS
# --------------------------------

print("\nKEY FINDINGS")
print("=" * 50)

print("\nFleet growth:")
print(f"First year: {fleet.iloc[0]:,.0f} buses")
print(f"Latest year: {fleet.iloc[-1]:,.0f} buses")

print("\nPassenger demand:")
print(f"First year: {passengers.iloc[0]:.2f} lakh/day")
print(f"Latest year: {passengers.iloc[-1]:.2f} lakh/day")

print("\nFleet utilization:")
print(f"First year: {utilization.iloc[0]:.2f}%")
print(f"Latest year: {utilization.iloc[-1]:.2f}%")

print("\nOccupancy:")
print(f"First year: {occupancy.iloc[0]:.2f}%")
print(f"Latest year: {occupancy.iloc[-1]:.2f}%")

print("\nBreakdowns:")
print(f"First year: {breakdowns.iloc[0]:.0f}")
print(f"Latest year: {breakdowns.iloc[-1]:.0f}")

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Charts and summary saved in:", OUTPUT_DIR)
