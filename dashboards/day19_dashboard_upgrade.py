
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"

KPI_FILE = (
    OUTPUTS / "day17_mobility_kpi_framework"
    / "tables" / "integrated_mobility_kpi_scorecard.csv"
)

COVERAGE_FILE = (
    OUTPUTS / "day17_mobility_kpi_framework"
    / "tables" / "mobility_data_coverage_summary.csv"
)

INSIGHTS_FILE = (
    OUTPUTS / "day18_strategic_mobility_insights"
    / "tables" / "strategic_mobility_insights.csv"
)

PRIORITY_FILE = (
    OUTPUTS / "day18_strategic_mobility_insights"
    / "tables" / "strategic_priority_matrix.csv"
)

NAVY = "#172D3A"
TEAL = "#176B67"
GREEN = "#65A69A"
AMBER = "#D5A66F"


@st.cache_data
def load_upgrade_data():
    kpis = pd.read_csv(KPI_FILE)
    coverage = pd.read_csv(COVERAGE_FILE)
    insights = pd.read_csv(INSIGHTS_FILE)
    priorities = pd.read_csv(PRIORITY_FILE)

    return kpis, coverage, insights, priorities


required_files = [
    KPI_FILE,
    COVERAGE_FILE,
    INSIGHTS_FILE,
    PRIORITY_FILE
]

missing = [str(f.relative_to(ROOT)) for f in required_files if not f.exists()]

if missing:
    st.error("Required Day 17–18 files are missing.")
    st.write(missing)
    st.stop()

kpis, coverage, insights, priorities = load_upgrade_data()

st.title("Chennai Mobility Intelligence")
st.caption("Day 19 | Integrated Mobility Intelligence & Strategic Decisions")

page = st.sidebar.radio(
    "Day 19 Analytics",
    [
        "Integrated KPI Scorecard",
        "Strategic Mobility Insights",
        "Priority Matrix",
        "Data Coverage"
    ]
)

if page == "Integrated KPI Scorecard":

    st.subheader("Integrated Mobility KPI Scorecard")

    domains = ["All"] + sorted(kpis["Domain"].dropna().unique())

    selected = st.selectbox("Select mobility domain", domains)

    filtered = (
        kpis.copy()
        if selected == "All"
        else kpis[kpis["Domain"] == selected].copy()
    )

    st.metric("KPIs displayed", len(filtered))
    st.dataframe(filtered, hide_index=True, width="stretch")

    fig = px.bar(
        filtered,
        x="KPI",
        y="Value",
        color="Domain",
        title="Mobility KPI comparison",
        color_discrete_sequence=[TEAL, GREEN, AMBER]
    )

    fig.update_layout(
        template="plotly_white",
        xaxis_title="",
        yaxis_title="Recorded value",
        xaxis_tickangle=-30
    )

    st.plotly_chart(fig, width="stretch")

    st.download_button(
        "Download KPI scorecard",
        filtered.to_csv(index=False),
        "mobility_kpi_scorecard.csv",
        "text/csv"
    )


elif page == "Strategic Mobility Insights":

    st.subheader("Strategic Mobility Insights")

    domains = ["All"] + sorted(insights["Domain"].dropna().unique())

    selected = st.selectbox("Select domain", domains)

    filtered = (
        insights.copy()
        if selected == "All"
        else insights[insights["Domain"] == selected].copy()
    )

    for _, row in filtered.iterrows():

        with st.container(border=True):
            st.markdown(f"**{row['Domain']} – {row['Insight_Category']}**")
            st.write(row["Finding"])

            st.markdown("**Business implication**")
            st.write(row["Business_Implication"])

            st.markdown("**Recommended action**")
            st.write(row["Recommendation"])

    st.download_button(
        "Download strategic insights",
        filtered.to_csv(index=False),
        "strategic_mobility_insights.csv",
        "text/csv"
    )


elif page == "Priority Matrix":

    st.subheader("Strategic Priority Matrix")

    priorities_order = ["High", "Medium", "Low"]

    selected = st.selectbox(
        "Filter by priority",
        ["All"] + priorities_order
    )

    filtered = (
        priorities.copy()
        if selected == "All"
        else priorities[priorities["Priority"] == selected].copy()
    )

    for priority in priorities_order:

        group = filtered[filtered["Priority"] == priority]

        if not group.empty:

            st.markdown(f"### {priority} Priority")

            for _, row in group.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{row['Area']}**")
                    st.write(row["Action"])
                    st.caption(row["Reason"])

    st.dataframe(filtered, hide_index=True, width="stretch")

    st.download_button(
        "Download priority matrix",
        filtered.to_csv(index=False),
        "strategic_priority_matrix.csv",
        "text/csv"
    )


elif page == "Data Coverage":

    st.subheader("Mobility Data Coverage")

    st.dataframe(coverage, hide_index=True, width="stretch")

    fig = px.bar(
        coverage,
        x="Domain",
        y="Records",
        color="Domain",
        title="Records available by mobility domain",
        color_discrete_sequence=[TEAL, GREEN, AMBER]
    )

    fig.update_layout(template="plotly_white")

    st.plotly_chart(fig, width="stretch")

    st.info(
        "Metro data is monthly, MTC data is financial-year based, "
        "and road safety data is calendar-year based. "
        "These different reporting periods should not be directly "
        "combined into a single time series."
    )

    st.download_button(
        "Download coverage report",
        coverage.to_csv(index=False),
        "mobility_data_coverage.csv",
        "text/csv"
    )

st.divider()

st.caption(
    "Urban Mobility Intelligence System | Chennai | Historical analytical data"
)
