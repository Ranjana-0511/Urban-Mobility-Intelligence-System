import pandas as pd

files = {
    "METRO": "data/processed/chennai_metro_cleaned.csv",
    "MTC": "data/processed/chennai_mtc_cleaned.csv",
    "ROAD SAFETY": "data/processed/chennai_road_crashes_cleaned.csv"
}

for name, path in files.items():
    df = pd.read_csv(path)
    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)
    print("Columns:", df.columns.tolist())
    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))
