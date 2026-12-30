
from pathlib import Path
import shutil
import pandas as pd
from datetime import datetime

# =========================================================
# DAY 29 - FINAL PROJECT INTEGRATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs" / "day29_final_deliverables"

REPORT_DIR = OUTPUT_DIR / "documentation"
DASHBOARD_DIR = OUTPUT_DIR / "dashboards"
ANALYTICS_DIR = OUTPUT_DIR / "analytics"

for folder in [REPORT_DIR, DASHBOARD_DIR, ANALYTICS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DAY 29 - FINAL PROJECT INTEGRATION")
print("=" * 70)

# ---------------------------------------------------------
# 1. COLLECT PROJECT DOCUMENTATION
# ---------------------------------------------------------

documentation_files = [
    "project_architecture.md",
    "technical_methodology.md",
    "machine_learning_evaluation.md",
    "model_explainability.md",
    "forecast_scenario_documentation.md",
    "portfolio_project_summary.md",
    "dataset_summary.csv",
    "project_file_inventory.csv",
    "day28_documentation_report.txt",
]

copied_docs = []

for filename in documentation_files:
    source = BASE_DIR / "reports" / filename

    if source.exists():
        shutil.copy2(source, REPORT_DIR / filename)
        copied_docs.append(filename)

# ---------------------------------------------------------
# 2. COLLECT DASHBOARD APPLICATIONS
# ---------------------------------------------------------

dashboard_files = [
    "mobility_dashboard.py",
    "day19_dashboard_upgrade.py",
    "unified_mobility_dashboard.py",
    "day27_intelligence_dashboard.py",
]

copied_dashboards = []

for filename in dashboard_files:
    source = BASE_DIR / "dashboards" / filename

    if source.exists():
        shutil.copy2(source, DASHBOARD_DIR / filename)
        copied_dashboards.append(filename)

# ---------------------------------------------------------
# 3. COLLECT IMPORTANT ANALYTICS OUTPUTS
# ---------------------------------------------------------

analytics_folders = [
    "day10_predictive_analytics",
    "day20_forecast_validation",
    "day23_feature_engineering",
    "day24_advanced_machine_learning",
    "day25_model_explainability",
    "day26_forecasting_scenarios",
]

copied_analytics = []

for folder_name in analytics_folders:
    source = BASE_DIR / "outputs" / folder_name

    if source.exists():
        destination = ANALYTICS_DIR / folder_name

        shutil.copytree(
            source,
            destination,
            dirs_exist_ok=True
        )

        copied_analytics.append(folder_name)

# ---------------------------------------------------------
# 4. COPY IMPORTANT ROOT PROJECT FILES
# ---------------------------------------------------------

for filename in ["README.md", "requirements.txt"]:
    source = BASE_DIR / filename

    if source.exists():
        shutil.copy2(source, OUTPUT_DIR / filename)

# ---------------------------------------------------------
# 5. CREATE FINAL FILE INVENTORY
# ---------------------------------------------------------

inventory = []

for file_path in OUTPUT_DIR.rglob("*"):
    if file_path.is_file():
        inventory.append({
            "File": str(file_path.relative_to(OUTPUT_DIR)),
            "File_Type": file_path.suffix.lower(),
            "Size_KB": round(file_path.stat().st_size / 1024, 2)
        })

inventory_df = pd.DataFrame(inventory)

inventory_path = OUTPUT_DIR / "final_deliverables_inventory.csv"
inventory_df.to_csv(inventory_path, index=False)

# ---------------------------------------------------------
# 6. CREATE EXECUTIVE PROJECT REPORT
# ---------------------------------------------------------

report = f"""
CHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM
FINAL PROJECT INTEGRATION REPORT
============================================================

Project Focus:
Integrated data analytics and machine learning analysis
of Chennai's urban mobility ecosystem.

PROJECT DOMAINS
------------------------------------------------------------
1. Chennai Metro Ridership
2. Metropolitan Transport Corporation (MTC) Bus Performance
3. Chennai Road Safety and Accident Trends
4. Geospatial Mobility Analysis
5. Integrated Mobility KPIs
6. Predictive Analytics and Scenario Analysis

PROJECT CAPABILITIES
------------------------------------------------------------
- Data cleaning and preprocessing
- Exploratory data analysis
- SQL-based analytical queries
- Statistical analysis
- Geospatial visualization
- Feature engineering
- Machine learning model evaluation
- Model explainability
- Forecast scenario analysis
- Interactive Streamlit dashboards
- Strategic business recommendations

DOCUMENTATION FILES COPIED: {len(copied_docs)}
DASHBOARD FILES COPIED: {len(copied_dashboards)}
ANALYTICS FOLDERS COPIED: {len(copied_analytics)}
FINAL FILES INVENTORIED: {len(inventory_df)}

IMPORTANT MODEL LIMITATIONS
------------------------------------------------------------
- Metro forecasting showed improvement over its persistence
  baseline, but the holdout sample is small.
- MTC and road safety models did not consistently outperform
  persistence baselines.
- MTC has only six annual observations.
- Road safety forecasts require further validation.
- Forecast scenarios are exploratory, not guaranteed outcomes.
- Historical trends do not establish causation.

DATA QUALITY NOTES
------------------------------------------------------------
Source-level discrepancies identified in the road accident
dataset for 2013 and 2015 have been retained and documented.
They should not be silently treated as corrected values.

FINAL DELIVERABLES
------------------------------------------------------------
Documentation, dashboard applications, selected analytics
outputs, and a file inventory are organized in:

outputs/day29_final_deliverables/

Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

============================================================
END OF REPORT
============================================================
"""

report_path = OUTPUT_DIR / "final_executive_project_report.txt"
report_path.write_text(report.strip(), encoding="utf-8")

# ---------------------------------------------------------
# 7. DISPLAY COMPLETION SUMMARY
# ---------------------------------------------------------

print("\nINTEGRATION SUMMARY")
print("-" * 40)
print(f"Documentation files: {len(copied_docs)}")
print(f"Dashboard files:     {len(copied_dashboards)}")
print(f"Analytics folders:   {len(copied_analytics)}")
print(f"Total files:         {len(inventory_df)}")

print("\nFinal deliverables location:")
print(OUTPUT_DIR)

print("\nCreated:")
print("- final_executive_project_report.txt")
print("- final_deliverables_inventory.csv")
print("- documentation/")
print("- dashboards/")
print("- analytics/")

print("\n" + "=" * 70)
print("DAY 29 FINAL INTEGRATION COMPLETED")
print("=" * 70)
