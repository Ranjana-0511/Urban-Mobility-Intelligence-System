
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "chennai-road-crashes-1998-2025.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "chennai_road_crashes_cleaned.csv"

# Load raw dataset
df = pd.read_csv(RAW_FILE)

# Standardize column names
df.columns = [
    "Year",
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

# Convert all columns to numeric
for col in df.columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Sort by year
df = df.sort_values("Year").reset_index(drop=True)

# Validate accident totals
df["Accident_Total_Match"] = (
    df["Fatal_Accidents"]
    + df["Grievous_Injury_Accidents"]
    + df["Minor_Injury_Accidents"]
    + df["Non_Injury_Accidents"]
    == df["Total_Accidents"]
)

# Validate persons involved
df["Persons_Total_Match"] = (
    df["Fatal_Killed"]
    + df["Grievous_Injury_Injured"]
    + df["Minor_Injury_Injured"]
    == df["Total_Persons_Involved"]
)

# Save cleaned dataset
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("ROAD CRASH DATA CLEANING COMPLETED")
print("Rows:", len(df))
print("Columns:", df.columns.tolist())

print("\nYear range:")
print(df["Year"].min(), "to", df["Year"].max())

print("\nMissing values:")
print(df.isna().sum())

print("\nAccident total validation:")
print(df["Accident_Total_Match"].value_counts(dropna=False))

print("\nPersons involved validation:")
print(df["Persons_Total_Match"].value_counts(dropna=False))

print("\nSample cleaned data:")
print(df.head().to_string(index=False))

print("\nSaved file:", OUTPUT_FILE)
