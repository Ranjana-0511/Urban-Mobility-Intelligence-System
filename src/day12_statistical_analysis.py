import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy import stats
import warnings

warnings.filterwarnings("ignore")

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

METRO_PATH = Path("data/processed/chennai_metro_cleaned.csv")
MTC_PATH = Path("data/processed/chennai_mtc_cleaned.csv")
ROAD_PATH = Path("data/processed/chennai_road_crashes_cleaned.csv")

OUTPUT_DIR = Path("outputs/day12_statistical_analysis")
CHART_DIR = OUTPUT_DIR / "charts"
TABLE_DIR = OUTPUT_DIR / "tables"

CHART_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")

# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------

print("\n" + "=" * 70)
print("DAY 12 - ADVANCED STATISTICAL ANALYSIS")
print("=" * 70)

metro = pd.read_csv(METRO_PATH)
mtc = pd.read_csv(MTC_PATH)
road = pd.read_csv(ROAD_PATH)

metro["Month"] = pd.to_datetime(metro["Month"])
metro = metro.sort_values("Month")

road = road.sort_values("Year")

print("\nDATASETS LOADED")
print("-" * 50)
print("Metro records:", len(metro))
print("MTC records:", len(mtc))
print("Road safety records:", len(road))

# ---------------------------------------------------------
# 1. METRO STATISTICAL ANALYSIS
# ---------------------------------------------------------

print("\n1. METRO STATISTICAL ANALYSIS")
print("-" * 50)

metro_flow = metro["Total Passenger Flow"].dropna()

metro_stats = metro_flow.describe().to_frame(name="Passenger_Flow")
metro_stats.to_csv(TABLE_DIR / "metro_descriptive_statistics.csv")

metro_summary = {
    "Mean": metro_flow.mean(),
    "Median": metro_flow.median(),
    "Standard_Deviation": metro_flow.std(),
    "Variance": metro_flow.var(),
    "Minimum": metro_flow.min(),
    "Maximum": metro_flow.max(),
    "Skewness": metro_flow.skew(),
    "Kurtosis": metro_flow.kurt()
}

pd.DataFrame([metro_summary]).to_csv(
    TABLE_DIR / "metro_statistical_summary.csv",
    index=False
)

print("Mean ridership:", round(metro_flow.mean()))
print("Median ridership:", round(metro_flow.median()))
print("Standard deviation:", round(metro_flow.std()))
print("Skewness:", round(metro_flow.skew(), 3))

# Metro year-wise variability
metro["Year"] = metro["Month"].dt.year

metro_yearly_stats = (
    metro.groupby("Year")["Total Passenger Flow"]
    .agg(["count", "mean", "median", "std", "min", "max"])
    .reset_index()
)

metro_yearly_stats.to_csv(
    TABLE_DIR / "metro_yearly_statistical_analysis.csv",
    index=False
)

# Metro monthly growth distribution
metro["Monthly_Growth"] = (
    metro["Total Passenger Flow"].pct_change() * 100
)

metro_growth = metro["Monthly_Growth"].dropna()

metro_growth_stats = pd.DataFrame([{
    "Average_Monthly_Growth_Percent": metro_growth.mean(),
    "Median_Monthly_Growth_Percent": metro_growth.median(),
    "Growth_Standard_Deviation": metro_growth.std(),
    "Maximum_Growth_Percent": metro_growth.max(),
    "Minimum_Growth_Percent": metro_growth.min()
}])

metro_growth_stats.to_csv(
    TABLE_DIR / "metro_growth_statistics.csv",
    index=False
)

# ---------------------------------------------------------
# 2. MTC STATISTICAL ANALYSIS
# ---------------------------------------------------------

print("\n2. MTC STATISTICAL ANALYSIS")
print("-" * 50)

mtc_pivot = mtc.pivot_table(
    index="Financial_Year",
    columns="Item",
    values="Value",
    aggfunc="first"
).reset_index()

numeric_mtc = mtc_pivot.select_dtypes(include=np.number)

mtc_descriptive = numeric_mtc.describe().T
mtc_descriptive.to_csv(
    TABLE_DIR / "mtc_descriptive_statistics.csv"
)

mtc_correlation = numeric_mtc.corr(method="pearson")

mtc_correlation.to_csv(
    TABLE_DIR / "mtc_correlation_matrix.csv"
)

print("MTC indicators analysed:", len(numeric_mtc.columns))
print("Correlation matrix generated.")

# Correlation pairs
correlation_pairs = []

columns = numeric_mtc.columns.tolist()

for i in range(len(columns)):
    for j in range(i + 1, len(columns)):
        x = numeric_mtc[columns[i]]
        y = numeric_mtc[columns[j]]

        valid = pd.concat([x, y], axis=1).dropna()

        if len(valid) >= 3:
            r, p = stats.pearsonr(
                valid.iloc[:, 0],
                valid.iloc[:, 1]
            )

            correlation_pairs.append({
                "Metric_1": columns[i],
                "Metric_2": columns[j],
                "Pearson_Correlation": r,
                "P_Value": p,
                "Sample_Size": len(valid)
            })

pd.DataFrame(correlation_pairs).to_csv(
    TABLE_DIR / "mtc_correlation_significance.csv",
    index=False
)

# ---------------------------------------------------------
# 3. ROAD SAFETY STATISTICAL ANALYSIS
# ---------------------------------------------------------

print("\n3. ROAD SAFETY STATISTICAL ANALYSIS")
print("-" * 50)

road_metrics = [
    "Total_Accidents",
    "Fatal_Accidents",
    "Fatal_Killed",
    "Grievous_Injury_Accidents",
    "Minor_Injury_Accidents",
    "Non_Injury_Accidents"
]

available_road_metrics = [
    col for col in road_metrics if col in road.columns
]

road_descriptive = road[available_road_metrics].describe().T

road_descriptive.to_csv(
    TABLE_DIR / "road_safety_descriptive_statistics.csv"
)

road_correlation = road[available_road_metrics].corr()

road_correlation.to_csv(
    TABLE_DIR / "road_safety_correlation_matrix.csv"
)

road_summary = []

for metric in available_road_metrics:
    series = road[metric].dropna()

    road_summary.append({
        "Metric": metric,
        "Mean": series.mean(),
        "Median": series.median(),
        "Standard_Deviation": series.std(),
        "Variance": series.var(),
        "Skewness": series.skew(),
        "Minimum": series.min(),
        "Maximum": series.max()
    })

pd.DataFrame(road_summary).to_csv(
    TABLE_DIR / "road_safety_statistical_summary.csv",
    index=False
)

print("Road safety metrics analysed:", len(available_road_metrics))

# ---------------------------------------------------------
# 4. STATISTICAL TREND TESTING
# ---------------------------------------------------------

print("\n4. STATISTICAL TREND TESTING")
print("-" * 50)

trend_results = []

trend_datasets = [
    ("Metro Passenger Flow", metro, "Total Passenger Flow", "Month"),
    ("Road Total Accidents", road, "Total_Accidents", "Year"),
    ("Road Fatalities", road, "Fatal_Killed", "Year")
]

for name, df, value_col, time_col in trend_datasets:

    valid = df[[time_col, value_col]].dropna()

    if len(valid) >= 3:
        x = np.arange(len(valid))
        y = valid[value_col].to_numpy()

        slope, intercept, r_value, p_value, std_err = (
            stats.linregress(x, y)
        )

        trend_results.append({
            "Metric": name,
            "Slope_Per_Record": slope,
            "R_Squared": r_value ** 2,
            "P_Value": p_value,
            "Standard_Error": std_err,
            "Records": len(valid),
            "Trend": (
                "Increasing" if slope > 0
                else "Decreasing" if slope < 0
                else "Stable"
            ),
            "Statistically_Significant_At_5_Percent": (
                p_value < 0.05
            )
        })

trend_df = pd.DataFrame(trend_results)

trend_df.to_csv(
    TABLE_DIR / "statistical_trend_tests.csv",
    index=False
)

print(trend_df.to_string(index=False))

# ---------------------------------------------------------
# 5. VISUALIZATIONS
# ---------------------------------------------------------

print("\n5. GENERATING STATISTICAL CHARTS")
print("-" * 50)

# Metro distribution
plt.figure(figsize=(11, 6))
sns.histplot(metro_flow, kde=True, bins=12)
plt.title("Chennai Metro Passenger Flow Distribution")
plt.xlabel("Monthly Passenger Flow")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig(CHART_DIR / "metro_ridership_distribution.png", dpi=300)
plt.close()

# Metro boxplot
plt.figure(figsize=(10, 5))
sns.boxplot(x=metro_flow)
plt.title("Metro Monthly Ridership Variability")
plt.xlabel("Passenger Flow")
plt.tight_layout()
plt.savefig(CHART_DIR / "metro_ridership_boxplot.png", dpi=300)
plt.close()

# MTC correlation heatmap
plt.figure(figsize=(14, 10))
sns.heatmap(
    mtc_correlation,
    annot=True,
    cmap="vlag",
    center=0,
    fmt=".2f"
)
plt.title("MTC Operational Metrics - Correlation Analysis")
plt.tight_layout()
plt.savefig(CHART_DIR / "mtc_correlation_heatmap.png", dpi=300)
plt.close()

# Road accident distribution
plt.figure(figsize=(11, 6))
sns.histplot(road["Total_Accidents"].dropna(), kde=True, bins=10)
plt.title("Chennai Road Accident Distribution")
plt.xlabel("Annual Total Accidents")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig(CHART_DIR / "road_accident_distribution.png", dpi=300)
plt.close()

# Road safety correlation
plt.figure(figsize=(11, 8))
sns.heatmap(
    road_correlation,
    annot=True,
    cmap="vlag",
    center=0,
    fmt=".2f"
)
plt.title("Road Safety Metrics - Correlation Analysis")
plt.tight_layout()
plt.savefig(CHART_DIR / "road_safety_correlation_heatmap.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# 6. STATISTICAL REPORT
# ---------------------------------------------------------

report_path = OUTPUT_DIR / "day12_statistical_report.txt"

with open(report_path, "w", encoding="utf-8") as file:

    file.write("=" * 70 + "\n")
    file.write("CHENNAI URBAN MOBILITY - DAY 12 STATISTICAL REPORT\n")
    file.write("=" * 70 + "\n\n")

    file.write("METRO STATISTICS\n")
    file.write("-" * 50 + "\n")

    for key, value in metro_summary.items():
        file.write(f"{key}: {value:.3f}\n")

    file.write("\nMTC CORRELATION ANALYSIS\n")
    file.write("-" * 50 + "\n")
    file.write(
        "Pearson correlation matrix generated from annual MTC indicators.\n"
    )
    file.write(
        "Interpret correlations cautiously because the dataset contains only six financial years.\n"
    )

    file.write("\nROAD SAFETY STATISTICS\n")
    file.write("-" * 50 + "\n")

    for metric in available_road_metrics:
        file.write(
            f"{metric}: mean = {road[metric].mean():.2f}, "
            f"median = {road[metric].median():.2f}\n"
        )

    file.write("\nSTATISTICAL TREND TESTS\n")
    file.write("-" * 50 + "\n")

    for _, row in trend_df.iterrows():
        file.write(
            f"{row['Metric']}: {row['Trend']}; "
            f"R-squared = {row['R_Squared']:.3f}; "
            f"p-value = {row['P_Value']:.4f}\n"
        )

    file.write("\nINTERPRETATION NOTES\n")
    file.write("-" * 50 + "\n")
    file.write(
        "Correlation does not establish causation.\n"
    )
    file.write(
        "MTC correlation and significance tests are exploratory due to the small sample size.\n"
    )
    file.write(
        "Trend tests assume a linear relationship over the observed records.\n"
    )
    file.write(
        "Statistical significance does not necessarily imply practical importance.\n"
    )

# ---------------------------------------------------------
# COMPLETION
# ---------------------------------------------------------

print("\n" + "=" * 70)
print("DAY 12 STATISTICAL ANALYSIS COMPLETED")
print("=" * 70)

print("\nCharts generated:", len(list(CHART_DIR.glob("*.png"))))
print("Tables generated:", len(list(TABLE_DIR.glob("*.csv"))))
print("Report:", report_path)
print("Output folder:", OUTPUT_DIR)