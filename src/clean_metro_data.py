
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "cmrl-metro-ridership-2023-26.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "chennai_metro_cleaned.csv"

# Load original dataset
df = pd.read_csv(RAW_FILE)

# Convert Indian comma-separated numbers into numeric values
numeric_columns = [
    "Closed Loop (Ridership)",
    "QR Tickets (Ridership)",
    "NCMC (Ridership)",
    "Total Passenger Flow"
]

for col in numeric_columns:
    df[col] = (
        df[col]
        .astype("string")
        .str.replace(",", "", regex=False)
        .replace("-", pd.NA)
    )
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert percentage columns into numeric percentages
percentage_columns = ["Closed Loop %", "QR %", "NCMC %"]

for col in percentage_columns:
    df[col] = (
        df[col]
        .astype("string")
        .str.replace("%", "", regex=False)
    )
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert month into datetime
df["Month"] = pd.to_datetime(
    df["Month"],
    format="%b-%y",
    errors="coerce"
)

# Sort by month
df = df.sort_values("Month").reset_index(drop=True)

# Add validation column
df["Ridership_Components_Match"] = (
    df[numeric_columns[:3]].sum(axis=1, min_count=3)
    == df["Total Passenger Flow"]
)

# Save cleaned dataset
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("METRO DATA CLEANING COMPLETED")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Date range:", df["Month"].min(), "to", df["Month"].max())
print("\nMissing values:")
print(df.isna().sum())
print("\nComponent validation:")
print(df["Ridership_Components_Match"].value_counts(dropna=False))
print("\nSaved file:", OUTPUT_FILE)
