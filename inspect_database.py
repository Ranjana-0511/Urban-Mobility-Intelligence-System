
import sqlite3

conn = sqlite3.connect("data/chennai_mobility.db")

for table in ["metro_ridership", "mtc_performance", "road_crashes"]:
    print(f"\nTABLE: {table}")
    columns = conn.execute(
        f'PRAGMA table_info("{table}")'
    ).fetchall()

    for column in columns:
        print(repr(column[1]))

conn.close()
