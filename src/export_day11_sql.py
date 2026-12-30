
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("data/chennai_mobility.db")
OUTPUT_DIR = Path("outputs/day11_sql_analytics")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

views = [
    "vw_metro_monthly_growth",
    "vw_metro_channel_contribution",
    "vw_metro_yearly_performance",
    "vw_mtc_operational_performance",
    "vw_mtc_yearly_comparison",
    "vw_road_safety_trends",
    "vw_road_safety_severity",
    "vw_road_safety_data_quality"
]

conn = sqlite3.connect(DB_PATH)

print("\n" + "=" * 60)
print("DAY 11 - SQL BUSINESS INTELLIGENCE EXPORT")
print("=" * 60)

summary = []

for view in views:
    df = pd.read_sql_query(f'SELECT * FROM "{view}"', conn)

    filename = f"{view}.csv"
    output_path = OUTPUT_DIR / filename

    df.to_csv(output_path, index=False)

    summary.append({
        "View": view,
        "Records": len(df),
        "Columns": len(df.columns),
        "Export_File": filename
    })

    print(f"\nExported: {filename}")
    print(f"Records: {len(df)}")
    print(f"Columns: {len(df.columns)}")

conn.close()

summary_df = pd.DataFrame(summary)
summary_df.to_csv(
    OUTPUT_DIR / "sql_export_summary.csv",
    index=False
)

print("\n" + "=" * 60)
print("EXPORT SUMMARY")
print("=" * 60)
print(summary_df.to_string(index=False))

print("\nTotal views exported:", len(summary))
print("Output folder:", OUTPUT_DIR)
print("\nDAY 11 SQL EXPORT COMPLETED!")
