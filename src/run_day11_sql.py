import sqlite3
from pathlib import Path

db_path = Path("data/chennai_mobility.db")
sql_path = Path("sql/day11_advanced_analytics.sql")

conn = sqlite3.connect(db_path)

try:
    sql = sql_path.read_text(encoding="utf-8-sig")
    conn.executescript(sql)
    conn.commit()

    print("\nDAY 11 SQL ANALYTICS")
    print("=" * 45)
    print("SQL views created successfully!")

    views = conn.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'view'
        AND name LIKE 'vw_%'
        ORDER BY name
    """).fetchall()

    for view in views:
        print("  ", view[0])

    print(f"\nTotal views: {len(views)}")

except Exception as e:
    conn.rollback()
    print("SQL execution failed:", e)

finally:
    conn.close()
