
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "chennai_mtc_performance_2020_2026.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "chennai_mtc_cleaned.csv"

# Load original data
df = pd.read_csv(RAW_FILE)

# Remove unnecessary serial number
df = df.drop(columns=["Sl No."])

# Clean indicator names
df["Item"] = df["Item"].astype(str).str.strip()

# Convert wide format into long format
cleaned_df = df.melt(
    id_vars=["Item"],
    var_name="Financial_Year",
    value_name="Value"
)

# Convert values to numeric
cleaned_df["Value"] = pd.to_numeric(
    cleaned_df["Value"], errors="coerce"
)

# Sort records
cleaned_df = cleaned_df.sort_values(
    ["Item", "Financial_Year"]
).reset_index(drop=True)

# Save cleaned dataset
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
cleaned_df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("MTC DATA CLEANING COMPLETED")
print("Rows:", len(cleaned_df))
print("Columns:", cleaned_df.columns.tolist())
print("\nMissing values:")
print(cleaned_df.isna().sum())
print("\nFinancial years:")
print(cleaned_df["Financial_Year"].unique())
print("\nSample records:")
print(cleaned_df.head(10).to_string(index=False))
print("\nSaved file:", OUTPUT_FILE)
