
import sqlite3
import re
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "chennai_mobility.db"
SQL_FILE = BASE_DIR / "sql" / "chennai_mobility_analysis.sql"

if not DB_FILE.exists():
    raise FileNotFoundError(f"Database not found: {DB_FILE}")

if not SQL_FILE.exists():
    raise FileNotFoundError(f"SQL file not found: {SQL_FILE}")

sql_text = SQL_FILE.read_text(encoding="utf-8")

# Split SQL file into numbered query sections
sections = re.split(r"(?m)^--\s*\d+\.\s*(.+)$", sql_text)

conn = sqlite3.connect(DB_FILE)

print("\nCHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM")
print("DAY 4: SQL ANALYSIS")
print("=" * 65)

successful_queries = 0
failed_queries = 0

for i in range(1, len(sections), 2):

    query_name = sections[i].strip()
    query = sections[i + 1].strip()

    if not query:
        continue

    print(f"\nQUERY {((i + 1) // 2)}: {query_name}")
    print("-" * 65)

    try:
        result = pd.read_sql_query(query, conn)

        if result.empty:
            print("No records found.")
        else:
            print(result.to_string(index=False))

        print(f"\nRows returned: {len(result)}")
        successful_queries += 1

    except Exception as error:
        print(f"ERROR: {error}")
        failed_queries += 1

conn.close()

print("\n" + "=" * 65)
print("SQL ANALYSIS SUMMARY")
print("=" * 65)
print(f"Successful queries: {successful_queries}")
print(f"Failed queries: {failed_queries}")
print(f"Total queries: {successful_queries + failed_queries}")

if failed_queries == 0 and successful_queries == 9:
    print("\nALL 9 SQL QUERIES EXECUTED SUCCESSFULLY!")
else:
    print("\nPLEASE CHECK THE FAILED QUERIES.")

