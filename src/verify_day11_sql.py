
import sqlite3
from pathlib import Path

DB_PATH = Path("data/chennai_mobility.db")

conn = sqlite3.connect(DB_PATH)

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

print("\n" + "=" * 65)
print("DAY 11 - ADVANCED SQL ANALYTICS VERIFICATION")
print("=" * 65)

for view in views:
    print(f"\nVIEW: {view}")
    print("-" * 55)

    cursor = conn.execute(f'SELECT * FROM "{view}"')
    rows = cursor.fetchall()

    columns = [description[0] for description in cursor.description]

    print("Columns:", columns)
    print("Records:", len(rows))

    for row in rows[:5]:
        print(row)

    if len(rows) > 5:
        print("...")

print("\n" + "=" * 65)
print("DAY 11 SQL VERIFICATION COMPLETED")
print("=" * 65)

conn.close()
