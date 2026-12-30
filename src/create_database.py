
import sqlite3
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "data"
DATABASE_FILE = DATABASE_DIR / "chennai_mobility.db"

METRO_FILE = BASE_DIR / "data" / "processed" / "chennai_metro_cleaned.csv"
MTC_FILE = BASE_DIR / "data" / "processed" / "chennai_mtc_cleaned.csv"
CRASH_FILE = BASE_DIR / "data" / "processed" / "chennai_road_crashes_cleaned.csv"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# Connect to SQLite database
conn = sqlite3.connect(DATABASE_FILE)

print("\nCHENNAI MOBILITY DATABASE CREATION")
print("=" * 45)

# Load cleaned datasets
metro_df = pd.read_csv(METRO_FILE)
mtc_df = pd.read_csv(MTC_FILE)
crash_df = pd.read_csv(CRASH_FILE)

# Remove validation helper columns from analytical tables.
# Original cleaned CSVs remain unchanged.
metro_db = metro_df.drop(
    columns=["Ridership_Components_Match"],
    errors="ignore"
)

crash_db = crash_df.drop(
    columns=["Accident_Total_Match", "Persons_Total_Match"],
    errors="ignore"
)

# Store datasets in SQLite
metro_db.to_sql(
    "metro_ridership",
    conn,
    if_exists="replace",
    index=False
)

mtc_df.to_sql(
    "mtc_performance",
    conn,
    if_exists="replace",
    index=False
)

crash_db.to_sql(
    "road_crashes",
    conn,
    if_exists="replace",
    index=False
)

# Verify tables
cursor = conn.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    ORDER BY name
""")

tables = cursor.fetchall()

print("\nDATABASE TABLES:")

for table in tables:
    table_name = table[0]

    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]

    print(f"{table_name}: {count} records")

conn.close()

print("\nDATABASE CREATED SUCCESSFULLY!")
print("Database location:", DATABASE_FILE)
