# Chennai Urban Mobility Intelligence System

### An Advanced Data Analytics, Machine Learning & Geospatial Intelligence Platform

**Project Focus:** Chennai, Tamil Nadu, India  
**Domains:** Urban Mobility | Public Transportation | Road Safety | Predictive Analytics

---

## Project Overview

The **Chennai Urban Mobility Intelligence System** is an integrated data analytics and machine learning project designed to analyze Chennai's urban transportation ecosystem.

The platform combines metro ridership analysis, public bus performance evaluation, road safety analytics, geospatial visualization, statistical analysis, and predictive modeling to generate meaningful mobility insights.

It transforms multiple datasets into analytical reports, interactive dashboards, performance indicators, and exploratory forecasting scenarios to support data-driven urban mobility planning.

## Key Features

- **Metro Ridership Analytics:** Passenger trends, ticket-channel analysis, and ridership patterns.
- **Public Bus Performance Analytics:** Fleet utilization, occupancy, passenger volume, and operational efficiency.
- **Road Safety Analytics:** Accident trends, fatalities, injury categories, and historical comparisons.
- **Geospatial Intelligence:** Chennai ward-level geographic analysis and interactive maps.
- **Advanced SQL Analytics:** Relational database integration, analytical queries, and SQL views.
- **Statistical Analysis:** Trend analysis, statistical significance testing, and performance evaluation.
- **Feature Engineering:** Lag features, rolling statistics, growth rates, and temporal features.
- **Machine Learning:** Regression models, Random Forest, Extra Trees, and baseline comparisons.
- **Model Explainability:** Feature importance and permutation importance analysis.
- **Forecast Scenario Analysis:** Exploratory conservative, baseline, and optimistic scenarios.
- **Interactive Dashboards:** Multi-page Streamlit dashboards with Plotly visualizations.
- **Business Intelligence:** KPI scorecards, strategic insights, and priority recommendations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Database | SQLite, SQL |
| Machine Learning | Scikit-learn |
| Visualization | Plotly, Matplotlib, Seaborn |
| Geospatial Analysis | GeoPandas, Folium, Shapely |
| Dashboard Development | Streamlit |
| Development Tools | VS Code, Jupyter Notebook |
| Data Formats | CSV, Excel, GeoJSON, KML |

## Datasets

The project integrates three major transportation datasets:

### 1. Chennai Metro Ridership
- Monthly ridership records.
- April 2023 – June 2026.
- Ticket-channel analysis.
- Passenger flow trends.

### 2. Chennai MTC Bus Performance
- Six financial years of operational data.
- Fleet utilization and occupancy.
- Passenger volume and service efficiency.
- Bus fleet and breakdown indicators.

### 3. Chennai Road Safety
- Annual road accident records.
- 1998 – 2025.
- Fatal accidents and fatalities.
- Grievous, minor, and non-injury accident categories.

**Data quality:** Source-level discrepancies were identified and documented rather than silently modified.

## Project Architecture

```text
Urban-Mobility-Intelligence-System/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── notebooks/
├── src/
├── sql/
├── models/
├── dashboards/
├── reports/
├── outputs/
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Analytics & Machine Learning Workflow

1. Data collection and integration
2. Data cleaning and preprocessing
3. Exploratory data analysis
4. SQL database development and querying
5. Statistical and geospatial analysis
6. Integrated KPI development
7. Advanced feature engineering
8. Predictive model development
9. Model evaluation and explainability
10. Forecast scenario analysis
11. Interactive dashboard development
12. Business insights and recommendations

## Key Analytical Findings

- Metro ridership averaged approximately **8.85 million passengers per month** across the available monthly records.
- Chennai MTC fleet utilization increased from **40.08% to 83.77%** across the reported financial-year observations.
- Reported passenger volume per day increased from **11.32 lakh to 34 lakh**.
- The highest reported annual road accident total was **9,710 in 2013**.
- The lowest reported annual road accident total was **3,453 in 2022**.
- Chennai's ward boundary analysis covered approximately **437.89 square kilometres**.

These findings describe the available datasets and their reporting periods.

## Machine Learning & Model Evaluation

The project evaluates forecasting models against persistence baselines rather than relying only on model accuracy scores.

Models explored include:

- Linear Regression
- Random Forest Regressor
- Extra Trees Regressor
- Persistence Baseline

The metro Random Forest model showed an improvement over its persistence baseline in the selected holdout evaluation.

MTC and road safety models did not consistently outperform their respective baselines.

**Important limitation:** The datasets have different time resolutions and limited historical observations. Forecasts and scenarios are exploratory and require further validation before real-world operational use.

## Interactive Dashboards

The project includes Streamlit dashboards covering:

- Executive mobility overview
- Metro ridership analytics
- MTC bus performance
- Road safety analytics
- Data quality monitoring
- Integrated KPI scorecards
- Strategic mobility insights
- Feature engineering
- Model performance
- Model explainability
- Forecast scenarios
- Business recommendations

## Installation & Execution

### 1. Clone the repository

```bash
git clone https://github.com/Ranjana-0511/Urban-Mobility-Intelligence-System.git
cd Urban-Mobility-Intelligence-System
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the unified dashboard

```bash
python -m streamlit run dashboards/unified_mobility_dashboard.py
```

The dashboard will open in your browser.

**Note:** Raw and processed datasets may be excluded from the GitHub repository. Place the required datasets in their expected folders before running the complete analytics workflows.

## Project Outcomes

- Developed an integrated urban mobility analytics workflow.
- Built interactive multi-page dashboards.
- Created SQL-based analytical datasets and queries.
- Implemented statistical and geospatial analysis.
- Evaluated machine learning models against baseline approaches.
- Generated model explainability and forecast scenario reports.
- Produced strategic insights and mobility performance indicators.

## Future Scope

- Real-time public transportation data integration.
- Live traffic data and congestion monitoring.
- More granular transport demand forecasting.
- Additional geographic and route-level analysis.
- Model improvement using larger historical datasets.
- Deployment as a cloud-hosted mobility intelligence platform.

## Author

**Ranjana S.**

B.Tech – Artificial Intelligence and Data Science

**Areas of Interest:** Data Analytics | Machine Learning | Business Intelligence | Python | SQL

---

*Developed as an end-to-end portfolio project focused on data-driven urban mobility intelligence for Chennai, India.*