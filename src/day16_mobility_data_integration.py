
from pathlib import Path
import json
import pandas as pd

# ============================================================
# DAY 16 - CHENNAI MOBILITY DATA INTEGRATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs" / "day16_mobility_integration"
TABLE_DIR = OUTPUT_DIR / "tables"
REPORT_DIR = OUTPUT_DIR / "reports"

for folder in [TABLE_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("DAY 16 - CHENNAI MOBILITY DATA INTEGRATION")
print("=" * 65)

# ------------------------------------------------------------
# 1. LOAD SOURCE DATASETS
# ------------------------------------------------------------

metro_path = BASE_DIR / "data/processed/chennai_metro_cleaned.csv"
mtc_path = BASE_DIR / "data/processed/chennai_mtc_cleaned.csv"
road_path = BASE_DIR / "data/processed/chennai_road_crashes_cleaned.csv"
geojson_path = (
    BASE_DIR
    / "outputs/day14_geospatial_analysis/maps/chennai_gcc_zones.geojson"
)

metro = pd.read_csv(metro_path)
mtc = pd.read_csv(mtc_path)
road = pd.read_csv(road_path)

with open(geojson_path, "r", encoding="utf-8") as file:
    geojson = json.load(file)

print("\n1. SOURCE DATASETS LOADED")
print("-" * 50)
print("Metro records:", len(metro))
print("MTC records:", len(mtc))
print("Road safety records:", len(road))
print("Geographic features:", len(geojson["features"]))

# ------------------------------------------------------------
# 2. STANDARDIZE METRO FACT TABLE
# ------------------------------------------------------------

print("\n2. PREPARING METRO ANALYTICS LAYER")

metro_fact = metro.copy()

metro_fact["Month"] = pd.to_datetime(
    metro_fact["Month"], errors="coerce"
)

metro_fact = metro_fact.sort_values("Month").reset_index(drop=True)

metro_fact["Year"] = metro_fact["Month"].dt.year
metro_fact["Month_Number"] = metro_fact["Month"].dt.month
metro_fact["Quarter"] = (
    "Q" + metro_fact["Month"].dt.quarter.astype("Int64").astype(str)
)

metro_fact["Reporting_Period"] = "Monthly"

metro_fact.to_csv(
    TABLE_DIR / "integrated_metro_fact.csv",
    index=False
)

# ------------------------------------------------------------
# 3. TRANSFORM MTC INTO ANNUAL WIDE FACT TABLE
# ------------------------------------------------------------

print("\n3. PREPARING MTC ANALYTICS LAYER")

mtc_fact = mtc.pivot(
    index="Financial_Year",
    columns="Item",
    values="Value"
).reset_index()

mtc_fact.columns.name = None

mtc_fact = mtc_fact.sort_values(
    "Financial_Year"
).reset_index(drop=True)

mtc_fact["Reporting_Period"] = "Annual Financial Year"

mtc_fact.to_csv(
    TABLE_DIR / "integrated_mtc_fact.csv",
    index=False
)

# ------------------------------------------------------------
# 4. STANDARDIZE ROAD SAFETY FACT TABLE
# ------------------------------------------------------------

print("\n4. PREPARING ROAD SAFETY ANALYTICS LAYER")

road_fact = road.copy()

road_fact["Year"] = pd.to_numeric(
    road_fact["Year"], errors="coerce"
).astype("Int64")

road_fact = road_fact.sort_values("Year").reset_index(drop=True)

road_fact["Reporting_Period"] = "Annual Calendar Year"

road_fact.to_csv(
    TABLE_DIR / "integrated_road_safety_fact.csv",
    index=False
)

# ------------------------------------------------------------
# 5. CREATE GCC GEOGRAPHIC DIMENSION
# ------------------------------------------------------------

print("\n5. PREPARING GCC GEOGRAPHIC DIMENSION")

zone_records = []

for feature in geojson["features"]:

    properties = feature.get("properties", {})
    geometry = feature.get("geometry", {})

    zone_records.append({
        "Zone_Name": properties.get(
            "Zone_Name", "Unidentified boundary"
        ) or "Unidentified boundary",

        "Zone_Number": properties.get(
            "Zone_Number", "Unknown"
        ) or "Unknown",

        "Region": properties.get(
            "Region", "Unknown"
        ) or "Unknown",

        "Area_Sq_Km": properties.get("Area_Sq_Km"),

        "Geometry_Type": geometry.get("type", "Unknown"),

        "Geometry_Available": bool(geometry),

        "Is_Identified": (
            properties.get("Region", "Unknown") != "Unknown"
            and bool(properties.get("Zone_Name"))
        )
    })

zone_dimension = pd.DataFrame(zone_records)

zone_dimension.to_csv(
    TABLE_DIR / "integrated_gcc_zone_dimension.csv",
    index=False
)

# ------------------------------------------------------------
# 6. CREATE DATA DOMAIN REGISTRY
# ------------------------------------------------------------

print("\n6. BUILDING INTEGRATED DATA DOMAIN REGISTRY")

domain_registry = pd.DataFrame([
    {
        "Domain": "Metro",
        "Analytical_Table": "integrated_metro_fact",
        "Grain": "One record per month",
        "Records": len(metro_fact),
        "Coverage_Start": str(metro_fact["Month"].min().date()),
        "Coverage_End": str(metro_fact["Month"].max().date()),
        "Primary_Time_Key": "Month",
        "Geographic_Granularity": "City-level"
    },
    {
        "Domain": "MTC",
        "Analytical_Table": "integrated_mtc_fact",
        "Grain": "One record per financial year",
        "Records": len(mtc_fact),
        "Coverage_Start": str(mtc_fact["Financial_Year"].min()),
        "Coverage_End": str(mtc_fact["Financial_Year"].max()),
        "Primary_Time_Key": "Financial_Year",
        "Geographic_Granularity": "City-level"
    },
    {
        "Domain": "Road Safety",
        "Analytical_Table": "integrated_road_safety_fact",
        "Grain": "One record per calendar year",
        "Records": len(road_fact),
        "Coverage_Start": str(road_fact["Year"].min()),
        "Coverage_End": str(road_fact["Year"].max()),
        "Primary_Time_Key": "Year",
        "Geographic_Granularity": "City-level"
    },
    {
        "Domain": "GCC Geography",
        "Analytical_Table": "integrated_gcc_zone_dimension",
        "Grain": "One record per geographic feature",
        "Records": len(zone_dimension),
        "Coverage_Start": "Not applicable",
        "Coverage_End": "Not applicable",
        "Primary_Time_Key": "Zone_Name",
        "Geographic_Granularity": "Zone-level"
    }
])

domain_registry.to_csv(
    TABLE_DIR / "mobility_data_domain_registry.csv",
    index=False
)

# ------------------------------------------------------------
# 7. DATA QUALITY VALIDATION
# ------------------------------------------------------------

print("\n7. RUNNING INTEGRATION QUALITY CHECKS")

quality_results = []


def add_check(domain, check_name, passed, details):
    quality_results.append({
        "Domain": domain,
        "Check": check_name,
        "Status": "PASS" if passed else "REVIEW",
        "Details": str(details)
    })


# Metro checks
add_check(
    "Metro",
    "Monthly date completeness",
    metro_fact["Month"].notna().all(),
    f"Valid dates: {metro_fact['Month'].notna().sum()}"
)

add_check(
    "Metro",
    "Unique monthly records",
    not metro_fact["Month"].duplicated().any(),
    f"Duplicate months: {metro_fact['Month'].duplicated().sum()}"
)

add_check(
    "Metro",
    "Passenger flow non-negative",
    (metro_fact["Total Passenger Flow"].dropna() >= 0).all(),
    "Passenger flow values checked"
)

add_check(
    "Metro",
    "Source component validation",
    metro_fact["Ridership_Components_Match"].astype(str)
    .str.lower().eq("true").all(),
    "Checks original channel totals against passenger flow"
)

# MTC checks
mtc_duplicates = mtc.duplicated(
    subset=["Item", "Financial_Year"]
).sum()

add_check(
    "MTC",
    "Unique indicator-year combinations",
    mtc_duplicates == 0,
    f"Duplicate combinations: {mtc_duplicates}"
)

add_check(
    "MTC",
    "No missing indicator values",
    not mtc["Value"].isna().any(),
    f"Missing values: {mtc['Value'].isna().sum()}"
)

add_check(
    "MTC",
    "Annual pivot record count",
    len(mtc_fact) == mtc["Financial_Year"].nunique(),
    f"Annual records: {len(mtc_fact)}"
)

# Road checks
add_check(
    "Road Safety",
    "Unique annual records",
    not road_fact["Year"].duplicated().any(),
    f"Duplicate years: {road_fact['Year'].duplicated().sum()}"
)

add_check(
    "Road Safety",
    "No missing years",
    road_fact["Year"].notna().all(),
    f"Valid years: {road_fact['Year'].notna().sum()}"
)

add_check(
    "Road Safety",
    "Accident component consistency",
    road_fact["Accident_Total_Match"].astype(str)
    .str.lower().eq("true").all(),
    "Source validation flags retained"
)

add_check(
    "Road Safety",
    "Person component consistency",
    road_fact["Persons_Total_Match"].astype(str)
    .str.lower().eq("true").all(),
    "Source validation flags retained"
)

# Geographic checks
known_zone_count = int(zone_dimension["Is_Identified"].sum())

add_check(
    "GCC Geography",
    "GeoJSON feature completeness",
    len(zone_dimension) == len(geojson["features"]),
    f"Features retained: {len(zone_dimension)}"
)

add_check(
    "GCC Geography",
    "Identified zone metadata",
    known_zone_count == 15,
    f"Identified zones: {known_zone_count}"
)

add_check(
    "GCC Geography",
    "Unidentified boundary retained",
    len(zone_dimension) - known_zone_count == 1,
    f"Unidentified features: {len(zone_dimension) - known_zone_count}"
)

quality_df = pd.DataFrame(quality_results)

quality_df.to_csv(
    TABLE_DIR / "mobility_integration_quality_checks.csv",
    index=False
)

# ------------------------------------------------------------
# 8. INTEGRATION SUMMARY
# ------------------------------------------------------------

print("\n8. INTEGRATION SUMMARY")

total_records = (
    len(metro_fact)
    + len(mtc_fact)
    + len(road_fact)
    + len(zone_dimension)
)

passed_checks = (quality_df["Status"] == "PASS").sum()
review_checks = (quality_df["Status"] == "REVIEW").sum()

summary = f"""
=================================================================
DAY 16 - CHENNAI MOBILITY DATA INTEGRATION REPORT
=================================================================

1. INTEGRATED DATA DOMAINS
-----------------------------------------------------------------
{domain_registry.to_string(index=False)}

2. INTEGRATION RECORDS
-----------------------------------------------------------------
Metro monthly records:       {len(metro_fact)}
MTC annual records:          {len(mtc_fact)}
Road safety annual records:  {len(road_fact)}
GCC geographic features:     {len(zone_dimension)}
Total integrated records:    {total_records}

3. GEOGRAPHIC COVERAGE
-----------------------------------------------------------------
Identified GCC zones:        {known_zone_count}
Unidentified boundaries:     {len(zone_dimension) - known_zone_count}

4. DATA QUALITY
-----------------------------------------------------------------
Total validation checks: {len(quality_df)}
Passed checks:           {passed_checks}
Review checks:           {review_checks}

{quality_df.to_string(index=False)}

5. DATA INTEGRATION DESIGN
-----------------------------------------------------------------
The four analytical domains retain their original reporting grain.

Metro: monthly
MTC: financial-year
Road safety: calendar-year
GCC geography: zone-level

No unsupported zone-level ridership or road-safety values were
created. Different time periods and geographic granularities
remain separate to avoid misleading joins.

Original road-safety validation flags are retained.

=================================================================
DAY 16 INTEGRATION COMPLETED
=================================================================
"""

report_path = REPORT_DIR / "day16_integration_report.txt"

report_path.write_text(summary, encoding="utf-8")

print(summary)

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)
