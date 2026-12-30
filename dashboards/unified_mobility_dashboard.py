
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Chennai Mobility Intelligence",
    page_icon="Ã°Å¸Å¡â€ ",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. PATHS AND COLORS
# =========================================================

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

METRO_FILE = DATA_DIR / "chennai_metro_cleaned.csv"
MTC_FILE = DATA_DIR / "chennai_mtc_cleaned.csv"
CRASH_FILE = DATA_DIR / "chennai_road_crashes_cleaned.csv"

NAVY = "#172D3A"
TEAL = "#176B67"
SEA_GREEN = "#65A69A"
GREEN = "#65A69A"
AMBER = "#D5A66F"
MIST = "#F1F4F3"
WHITE = "#FFFFFF"
TEXT = "#263B44"
MUTED = "#718187"
BORDER = "#DCE5E3"
RED = "#C87970"


# =========================================================
# 3. CUSTOM CSS
# =========================================================

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'DM Sans', sans-serif;
    }}

    .stApp {{
        background-color: {MIST};
        color: {TEXT};
    }}

    [data-testid="stSidebar"] {{
        background-color: {NAVY};
    }}

    [data-testid="stSidebar"] * {{
        color: #F3F7F6;
    }}

    .main-title {{
        font-size: 30px;
        font-weight: 700;
        color: {NAVY};
        letter-spacing: -0.8px;
        margin-bottom: 2px;
    }}

    .subtitle {{
        color: {MUTED};
        font-size: 13px;
        margin-bottom: 22px;
    }}

    .section-title {{
        color: {NAVY};
        font-size: 21px;
        font-weight: 700;
        margin-top: 10px;
        margin-bottom: 4px;
    }}

    .section-subtitle {{
        color: {MUTED};
        font-size: 13px;
        margin-bottom: 18px;
    }}

    .kpi-card {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 13px;
        padding: 17px 18px;
        min-height: 112px;
        box-shadow: 0 2px 8px rgba(23,45,58,0.035);
    }}

    .kpi-label {{
        color: {MUTED};
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    .kpi-value {{
        color: {NAVY};
        font-size: 27px;
        font-weight: 700;
        margin-top: 8px;
    }}

    .kpi-note {{
        color: {MUTED};
        font-size: 11px;
        margin-top: 2px;
    }}

    .info-panel {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-left: 4px solid {TEAL};
        padding: 14px 16px;
        border-radius: 9px;
        color: {TEXT};
        font-size: 13px;
    }}

    div[data-testid="stPlotlyChart"] {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 8px;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid {BORDER};
        border-radius: 10px;
    }}

    div.stDownloadButton > button {{
        background-color: {TEAL};
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }}

    div.stDownloadButton > button:hover {{
        background-color: {NAVY};
        color: white;
    }}

    footer {{
        visibility: hidden;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 4. LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    metro = pd.read_csv(METRO_FILE)
    mtc = pd.read_csv(MTC_FILE)
    crashes = pd.read_csv(CRASH_FILE)

    metro["Month"] = pd.to_datetime(
        metro["Month"],
        errors="coerce"
    )

    for col in metro.columns:
        if col not in ["Month", "Ridership_Components_Match"]:
            metro[col] = pd.to_numeric(
                metro[col],
                errors="coerce"
            )

    mtc["Value"] = pd.to_numeric(
        mtc["Value"],
        errors="coerce"
    )

    crashes["Year"] = pd.to_numeric(
        crashes["Year"],
        errors="coerce"
    )

    return metro, mtc, crashes


# =========================================================
# 5. REUSABLE FUNCTIONS
# =========================================================

def format_number(value):

    if value is None or pd.isna(value):
        return "N/A"

    return f"{value:,.0f}"


def kpi(label, value, note="", accent=TEAL):

    st.markdown(
        f"""
        <div class="kpi-card" style="border-top: 3px solid {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def chart_layout(fig, title, height=350):

    fig.update_layout(
        template="plotly_white",
        title=dict(
            text=title,
            font=dict(size=16, color=NAVY)
        ),
        height=height,
        margin=dict(l=20, r=20, t=55, b=35),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(
            family="DM Sans",
            color=TEXT,
            size=12
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER,
        title_text=""
    )

    fig.update_yaxes(
        gridcolor="#E9EFED",
        zeroline=False,
        title_text=""
    )

    return fig


def section_heading(title, description):

    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="section-subtitle">{description}</div>',
        unsafe_allow_html=True
    )


def insight_box(title, message):

    st.markdown(
        f"""
        <div class="info-panel">
            <b>{title}</b><br>
            {message}
        </div>
        """,
        unsafe_allow_html=True
    )


def csv_download(data, filename, label="Download CSV"):

    csv_data = data.to_csv(index=False).encode("utf-8")

    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv",
        key=f"download_{filename}"
    )


def get_mtc_metric(data, keyword):

    rows = data[
        data["Item"].astype(str).str.contains(
            keyword,
            case=False,
            na=False
        )
    ]

    return rows.sort_values("Financial_Year")


# =========================================================
# 6. CHECK DATA FILES
# =========================================================

required_files = [
    METRO_FILE,
    MTC_FILE,
    CRASH_FILE
]

missing_files = [
    file.name for file in required_files
    if not file.exists()
]

if missing_files:

    st.error("Required cleaned datasets are missing.")

    for filename in missing_files:
        st.write(f"- {filename}")

    st.stop()


try:

    metro, mtc, crashes = load_data()

except Exception as error:

    st.error(f"Unable to load datasets: {error}")
    st.stop()


# =========================================================
# 7. SIDEBAR
# =========================================================


# =========================================================
# DAY 19 DATA - INTEGRATED ANALYTICS
# =========================================================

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

@st.cache_data
def load_upgrade_data():
    return (
        pd.read_csv(KPI_FILE),
        pd.read_csv(COVERAGE_FILE),
        pd.read_csv(INSIGHTS_FILE),
        pd.read_csv(PRIORITY_FILE)
    )

required_files = [
    KPI_FILE, COVERAGE_FILE, INSIGHTS_FILE, PRIORITY_FILE
]

missing_files = [str(f) for f in required_files if not f.exists()]

if missing_files:
    st.error("Some Day 17-18 dashboard files are missing.")
    st.write(missing_files)
    st.stop()

kpis, coverage, insights, priorities = load_upgrade_data()

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 12px 2px 20px 2px;">
            <div style="font-size: 27px;">◆</div>
            <div style="font-size: 19px; font-weight: 700;">
                MOBILITY INTELLIGENCE
            </div>
            <div style="font-size: 11px; color: #AFC5C5;">
                CHENNAI | TAMIL NADU
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.caption("ANALYTICS WORKSPACE")

    page = st.radio(
        "Navigate",
        [
            "Overview",
            "Metro Analytics",
            "MTC Bus Analytics",
            "Road Safety",
            "Data Quality",
            "Integrated KPI Scorecard",
            "Strategic Mobility Insights",
            "Priority Matrix",
            "Data Coverage"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.caption("DATA COVERAGE")

    st.write("Metro: Apr 2023 – Jun 2026")
    st.write("MTC: 2020–21 – 2025–26")
    st.write("Road safety: 1998 – 2025")

    st.markdown("---")
    st.caption("PROJECT")
    st.write("Urban Mobility Intelligence System")
    st.caption("Day 21 | Unified Mobility Intelligence")


# =========================================================
# 8. MAIN HEADER
# =========================================================

st.markdown(
    '<div class="main-title">Chennai Mobility Intelligence</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'An integrated view of public transport performance, passenger demand '
    'and urban road safety.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 9. OVERVIEW
# =========================================================

if page == "Overview":

    section_heading(
        "City Mobility Overview",
        "Key indicators from Chennai's available transport datasets."
    )

    metro_avg = metro["Total Passenger Flow"].mean()

    metro_latest = (
        metro.dropna(subset=["Month"])
        .sort_values("Month")
        .iloc[-1]
    )

    fleet_data = get_mtc_metric(mtc, "TOTAL FLEET")
    passenger_data = get_mtc_metric(mtc, "PASSENGER/DAY")
    utilization_data = get_mtc_metric(mtc, "FLEET UTILIZATION")

    mtc_fleet = (
        fleet_data.iloc[-1]["Value"]
        if not fleet_data.empty else None
    )

    mtc_passengers = (
        passenger_data.iloc[-1]["Value"]
        if not passenger_data.empty else None
    )

    mtc_utilization = (
        utilization_data.iloc[-1]["Value"]
        if not utilization_data.empty else None
    )

    latest_crash = crashes.sort_values("Year").iloc[-1]

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi(
            "Avg. monthly metro flow",
            f"{metro_avg / 1_000_000:.2f}M",
            "Passengers per month",
            TEAL
        )

    with c2:
        kpi(
            "Latest metro flow",
            f"{metro_latest['Total Passenger Flow'] / 1_000_000:.2f}M",
            metro_latest["Month"].strftime("%B %Y"),
            SEA_GREEN
        )

    with c3:
        kpi(
            "Latest MTC fleet",
            format_number(mtc_fleet),
            "Buses in reported fleet",
            NAVY
        )

    with c4:
        kpi(
            "Latest road accidents",
            format_number(latest_crash["Total_Accidents"]),
            f"Reported in {int(latest_crash['Year'])}",
            AMBER
        )

    st.markdown("")

    left, right = st.columns([1.35, 1])

    with left:

        metro_chart = metro.dropna(
            subset=["Month"]
        ).sort_values("Month")

        fig = px.area(
            metro_chart,
            x="Month",
            y="Total Passenger Flow",
            color_discrete_sequence=[TEAL]
        )

        fig.update_traces(
            line=dict(width=2.5),
            fillcolor="rgba(23,107,103,0.13)"
        )

        fig = chart_layout(
            fig,
            "Monthly metro passenger flow",
            360
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="overview_metro"
        )

    with right:

        fig = px.line(
            crashes.sort_values("Year"),
            x="Year",
            y="Total_Accidents",
            markers=True,
            color_discrete_sequence=[AMBER]
        )

        fig = chart_layout(
            fig,
            "Annual reported road accidents",
            360
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="overview_crashes"
        )

    left, right = st.columns(2)

    with left:

        if not passenger_data.empty:

            fig = px.bar(
                passenger_data,
                x="Financial_Year",
                y="Value",
                color_discrete_sequence=[SEA_GREEN]
            )

            fig = chart_layout(
                fig,
                "MTC passengers per day (lakhs)",
                320
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="overview_mtc_demand"
            )

    with right:

        snapshot = pd.DataFrame({
            "Indicator": [
                "MTC fleet",
                "Daily passengers (lakhs)",
                "Fleet utilization (%)"
            ],
            "Latest value": [
                mtc_fleet,
                mtc_passengers,
                mtc_utilization
            ]
        })

        st.markdown("#### Transport performance snapshot")

        st.dataframe(
            snapshot,
            hide_index=True,
            width="stretch"
        )

    st.markdown("#### Download project datasets")

    d1, d2, d3 = st.columns(3)

    with d1:
        csv_download(metro, "metro_dataset.csv", "Metro CSV")

    with d2:
        csv_download(mtc, "mtc_dataset.csv", "MTC CSV")

    with d3:
        csv_download(crashes, "road_safety_dataset.csv", "Road Safety CSV")

    insight_box(
        "Mobility overview",
        f"The recorded metro dataset contains {len(metro)} monthly observations. "
        f"The latest MTC fleet value is {format_number(mtc_fleet)}, "
        f"and the latest available road accident record is from "
        f"{int(latest_crash['Year'])}."
    )

    st.caption(
        "Historical indicators only. This dashboard does not represent live traffic."
    )


# =========================================================
# 10. METRO ANALYTICS WITH FILTERS
# =========================================================

elif page == "Metro Analytics":

    section_heading(
        "Chennai Metro Analytics",
        "Explore passenger trends and ticket-channel performance."
    )

    metro_sorted = (
        metro.dropna(subset=["Month"])
        .sort_values("Month")
        .copy()
    )

    available_months = sorted(
        metro_sorted["Month"].dt.strftime("%Y-%m").unique().tolist()
    )

    st.markdown("#### Reporting period filter")

    if available_months:

        selected_months = st.select_slider(
            "Select monthly reporting period",
            options=available_months,
            value=(available_months[0], available_months[-1]),
            key="metro_period_filter"
        )

        start_month, end_month = selected_months

        metro_filtered = metro_sorted[
            (metro_sorted["Month"].dt.strftime("%Y-%m") >= start_month)
            & (metro_sorted["Month"].dt.strftime("%Y-%m") <= end_month)
        ].copy()

    else:
        metro_filtered = metro_sorted.copy()

    if metro_filtered.empty:
        st.warning("No metro records are available for this period.")
        st.stop()

    avg_ridership = metro_filtered["Total Passenger Flow"].mean()
    total_ridership = metro_filtered["Total Passenger Flow"].sum()

    peak = metro_filtered.loc[
        metro_filtered["Total Passenger Flow"].idxmax()
    ]

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi(
            "Selected months",
            str(len(metro_filtered)),
            f"{start_month} to {end_month}",
            NAVY
        )

    with c2:
        kpi(
            "Average monthly ridership",
            f"{avg_ridership / 1_000_000:.2f}M",
            "Selected period",
            TEAL
        )

    with c3:
        kpi(
            "Peak selected month",
            f"{peak['Total Passenger Flow'] / 1_000_000:.2f}M",
            peak["Month"].strftime("%B %Y"),
            AMBER
        )

    fig = px.line(
        metro_filtered,
        x="Month",
        y="Total Passenger Flow",
        markers=True,
        color_discrete_sequence=[TEAL]
    )

    fig.update_traces(line=dict(width=3))

    fig = chart_layout(
        fig,
        "Monthly metro ridership trend",
        400
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="metro_filtered_trend"
    )

    channel_columns = {
        "Closed Loop": "Closed Loop (Ridership)",
        "QR Tickets": "QR Tickets (Ridership)",
        "NCMC": "NCMC (Ridership)"
    }

    channel_totals = []

    for label, column in channel_columns.items():

        if column in metro_filtered.columns:

            channel_totals.append({
                "Ticket channel": label,
                "Passenger count": metro_filtered[column].sum(skipna=True)
            })

    channel_df = pd.DataFrame(channel_totals)

    st.markdown("#### Ticket channel comparison")

    selected_channel = st.selectbox(
        "Choose ticket channel",
        ["All Channels"] + channel_df["Ticket channel"].tolist(),
        key="metro_channel_filter"
    )

    if selected_channel != "All Channels":
        channel_df = channel_df[
            channel_df["Ticket channel"] == selected_channel
        ].copy()

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            channel_df,
            x="Ticket channel",
            y="Passenger count",
            color="Ticket channel",
            color_discrete_map={
                "Closed Loop": NAVY,
                "QR Tickets": TEAL,
                "NCMC": SEA_GREEN
            }
        )

        fig.update_layout(showlegend=False)

        fig = chart_layout(
            fig,
            "Passenger volume by ticket channel",
            350
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="metro_filtered_channels"
        )

    with right:

        fig = px.pie(
            channel_df,
            names="Ticket channel",
            values="Passenger count",
            hole=0.58,
            color="Ticket channel",
            color_discrete_map={
                "Closed Loop": NAVY,
                "QR Tickets": TEAL,
                "NCMC": SEA_GREEN
            }
        )

        fig = chart_layout(
            fig,
            "Ticket-channel contribution",
            350
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="metro_filtered_share"
        )

    st.markdown("#### Automated metro insights")

    insight_box(
        "Highest ridership",
        f"{peak['Month'].strftime('%B %Y')} recorded the highest passenger "
        f"flow in the selected period, at "
        f"{format_number(peak['Total Passenger Flow'])} passengers."
    )

    st.markdown("#### Download filtered metro data")

    csv_download(
        metro_filtered,
        "filtered_metro_analytics.csv",
        "Download filtered metro CSV"
    )

    st.markdown("#### Filtered monthly records")

    st.dataframe(
        metro_filtered.sort_values("Month", ascending=False),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "June 2026 has a missing Closed Loop count in the source data. "
        "Missing values are not treated as zero."
    )


# =========================================================
# 11. MTC ANALYTICS WITH FINANCIAL YEAR FILTER
# =========================================================

elif page == "MTC Bus Analytics":

    section_heading(
        "MTC Bus Performance",
        "Explore annual fleet, passenger demand and operational indicators."
    )

    years = sorted(
        mtc["Financial_Year"].dropna().unique().tolist()
    )

    st.markdown("#### Financial year filter")

    selected_year = st.selectbox(
        "Select financial year",
        ["All Financial Years"] + years,
        key="mtc_year_filter"
    )

    if selected_year == "All Financial Years":
        mtc_filtered = mtc.copy()
    else:
        mtc_filtered = mtc[
            mtc["Financial_Year"] == selected_year
        ].copy()

    st.markdown("#### Multi-year performance comparison")

    comparison_metrics = {
        "Total fleet": "TOTAL FLEET",
        "Daily passenger demand": "PASSENGER/DAY",
        "Fleet utilization": "FLEET UTILIZATION",
        "Passenger occupancy": "OCCUPANCY"
    }

    comparison_label = st.selectbox(
        "Choose indicator to compare",
        list(comparison_metrics.keys()),
        key="mtc_comparison_metric"
    )

    comparison_years = st.multiselect(
        "Choose financial years to compare",
        years,
        default=years[-3:] if len(years) >= 3 else years,
        key="mtc_comparison_years"
    )

    comparison_data = get_mtc_metric(
        mtc,
        comparison_metrics[comparison_label]
    )

    comparison_data = comparison_data[
        comparison_data["Financial_Year"].isin(comparison_years)
    ].copy()

    if not comparison_data.empty:

        fig = px.bar(
            comparison_data,
            x="Financial_Year",
            y="Value",
            text="Value",
            color_discrete_sequence=[TEAL]
        )

        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")

        fig = chart_layout(
            fig,
            f"{comparison_label} ? Financial Year Comparison",
            380
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="mtc_multi_year_comparison"
        )

    else:
        st.info("Select at least one financial year to display the comparison.")

    fleet = get_mtc_metric(mtc_filtered, "TOTAL FLEET")
    passengers = get_mtc_metric(mtc_filtered, "PASSENGER/DAY")
    utilization = get_mtc_metric(mtc_filtered, "FLEET UTILIZATION")
    occupancy = get_mtc_metric(mtc_filtered, "OCCUPANCY")

    def latest_value(data):
        return data.iloc[-1]["Value"] if not data.empty else None

    fleet_value = latest_value(fleet)
    passenger_value = latest_value(passengers)
    utilization_value = latest_value(utilization)

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi(
            "Total fleet",
            format_number(fleet_value),
            selected_year,
            NAVY
        )

    with c2:
        kpi(
            "Daily passenger demand",
            f"{passenger_value:.2f} lakh"
            if passenger_value is not None else "N/A",
            selected_year,
            TEAL
        )

    with c3:
        kpi(
            "Fleet utilization",
            f"{utilization_value:.2f}%"
            if utilization_value is not None else "N/A",
            selected_year,
            SEA_GREEN
        )

    left, right = st.columns(2)

    with left:

        if not fleet.empty:

            fig = px.bar(
                fleet,
                x="Financial_Year",
                y="Value",
                color_discrete_sequence=[NAVY]
            )

            fig = chart_layout(
                fig,
                "Total MTC fleet",
                350
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="mtc_filtered_fleet"
            )

        if not passengers.empty:

            fig = px.line(
                passengers,
                x="Financial_Year",
                y="Value",
                markers=True,
                color_discrete_sequence=[TEAL]
            )

            fig = chart_layout(
                fig,
                "Daily passenger demand (lakhs)",
                350
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="mtc_filtered_demand"
            )

    with right:

        if not utilization.empty:

            fig = px.line(
                utilization,
                x="Financial_Year",
                y="Value",
                markers=True,
                color_discrete_sequence=[SEA_GREEN]
            )

            fig = chart_layout(
                fig,
                "Fleet utilization (%)",
                350
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="mtc_filtered_utilization"
            )

        if not occupancy.empty:

            fig = px.line(
                occupancy,
                x="Financial_Year",
                y="Value",
                markers=True,
                color_discrete_sequence=[AMBER]
            )

            fig = chart_layout(
                fig,
                "Passenger occupancy (%)",
                350
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="mtc_filtered_occupancy"
            )

    if selected_year == "All Financial Years":

        insight_box(
            "MTC historical overview",
            "The charts show the available annual performance history. "
            "Select an individual financial year to inspect its reported values."
        )

    else:

        insight_box(
            f"MTC insight – {selected_year}",
            f"The selected financial year reports a fleet of "
            f"{format_number(fleet_value)}, daily passenger demand of "
            f"{passenger_value:.2f} lakh and fleet utilization of "
            f"{utilization_value:.2f}%."
            if all(v is not None for v in [
                fleet_value, passenger_value, utilization_value
            ])
            else "Some indicators are unavailable for this financial year."
        )

    st.markdown("#### Download filtered MTC data")

    csv_download(
        mtc_filtered,
        "filtered_mtc_analytics.csv",
        "Download filtered MTC CSV"
    )

    st.markdown("#### Filtered MTC records")

    st.dataframe(
        mtc_filtered.sort_values(
            ["Item", "Financial_Year"]
        ),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "MTC data contains annual aggregate indicators, not route-level or daily records."
    )


# =========================================================
# 12. ROAD SAFETY WITH YEAR FILTER
# =========================================================

elif page == "Road Safety":

    section_heading(
        "Chennai Road Safety Analytics",
        "Explore historical accident patterns and injury-related indicators."
    )

    crash_sorted = crashes.dropna(
        subset=["Year"]
    ).sort_values("Year").copy()

    min_year = int(crash_sorted["Year"].min())
    max_year = int(crash_sorted["Year"].max())

    st.markdown("#### Reporting year filter")

    selected_range = st.slider(
        "Select accident reporting years",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        key="road_year_filter"
    )

    crash_filtered = crash_sorted[
        (crash_sorted["Year"] >= selected_range[0])
        & (crash_sorted["Year"] <= selected_range[1])
    ].copy()

    st.markdown("#### Accident category comparison")

    accident_categories = {
        "All Categories": "Total_Accidents",
        "Fatal accidents": "Fatal_Accidents",
        "Grievous injury accidents": "Grievous_Injury_Accidents",
        "Minor injury accidents": "Minor_Injury_Accidents",
        "Non-injury accidents": "Non_Injury_Accidents"
    }

    selected_category = st.selectbox(
        "Choose accident category",
        list(accident_categories.keys()),
        key="road_category_filter"
    )

    if selected_category != "All Categories":

        selected_column = accident_categories[selected_category]

        category_chart = crash_filtered[
            ["Year", selected_column]
        ].copy()

        fig = px.bar(
            category_chart,
            x="Year",
            y=selected_column,
            text=selected_column,
            color_discrete_sequence=[AMBER]
        )

        fig = chart_layout(
            fig,
            f"{selected_category} by year",
            350
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="road_category_comparison"
        )

    else:
        st.info(
            "Choose an individual category to view its annual comparison."
        )

    if crash_filtered.empty:
        st.warning("No records available for this year range.")
        st.stop()

    highest = crash_filtered.loc[
        crash_filtered["Total_Accidents"].idxmax()
    ]

    latest = crash_filtered.iloc[-1]

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi(
            "Years selected",
            str(len(crash_filtered)),
            f"{selected_range[0]}–{selected_range[1]}",
            NAVY
        )

    with c2:
        kpi(
            "Highest accident count",
            format_number(highest["Total_Accidents"]),
            f"Recorded in {int(highest['Year'])}",
            AMBER
        )

    with c3:
        kpi(
            "Last selected year",
            format_number(latest["Total_Accidents"]),
            f"Reported in {int(latest['Year'])}",
            TEAL
        )

    fig = px.line(
        crash_filtered,
        x="Year",
        y="Total_Accidents",
        markers=True,
        color_discrete_sequence=[TEAL]
    )

    fig.update_traces(line=dict(width=2.5))

    fig = chart_layout(
        fig,
        "Total reported road accidents",
        380
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="road_filtered_accidents"
    )

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=crash_filtered["Year"],
                y=crash_filtered["Fatal_Accidents"],
                name="Fatal accidents",
                mode="lines+markers",
                line=dict(color=RED, width=2.5)
            )
        )

        fig.add_trace(
            go.Scatter(
                x=crash_filtered["Year"],
                y=crash_filtered["Fatal_Killed"],
                name="Fatalities",
                mode="lines+markers",
                line=dict(color=NAVY, width=2.5)
            )
        )

        fig = chart_layout(
            fig,
            "Fatal accidents and fatalities",
            350
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="road_filtered_fatalities"
        )

    with right:

        injury_data = crash_filtered[
            [
                "Year",
                "Grievous_Injury_Accidents",
                "Minor_Injury_Accidents"
            ]
        ].melt(
            id_vars="Year",
            var_name="Injury category",
            value_name="Accidents"
        )

        injury_data["Injury category"] = injury_data[
            "Injury category"
        ].replace({
            "Grievous_Injury_Accidents": "Grievous injury",
            "Minor_Injury_Accidents": "Minor injury"
        })

        fig = px.line(
            injury_data,
            x="Year",
            y="Accidents",
            color="Injury category",
            markers=True,
            color_discrete_sequence=[TEAL, AMBER]
        )

        fig = chart_layout(
            fig,
            "Injury-related accidents",
            350
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="road_filtered_injuries"
        )

    st.markdown("#### Year-over-year accident comparison")

    available_years = sorted(
        crash_filtered["Year"].dropna().astype(int).unique().tolist()
    )

    if len(available_years) >= 2:

        col1, col2 = st.columns(2)

        with col1:
            year_one = st.selectbox(
                "First year",
                available_years,
                index=len(available_years) - 2,
                key="road_yoy_year_one"
            )

        with col2:
            year_two = st.selectbox(
                "Second year",
                available_years,
                index=len(available_years) - 1,
                key="road_yoy_year_two"
            )

        value_one = int(
            crash_filtered.loc[
                crash_filtered["Year"] == year_one,
                "Total_Accidents"
            ].iloc[0]
        )

        value_two = int(
            crash_filtered.loc[
                crash_filtered["Year"] == year_two,
                "Total_Accidents"
            ].iloc[0]
        )

        difference = value_two - value_one

        percentage_change = (
            (difference / value_one) * 100
            if value_one != 0 else None
        )

        col_a, col_b, col_c = st.columns(3)

        with col_a:
            kpi(
                f"Accidents in {year_one}",
                format_number(value_one),
                "First selected year",
                NAVY
            )

        with col_b:
            kpi(
                f"Accidents in {year_two}",
                format_number(value_two),
                "Second selected year",
                TEAL
            )

        with col_c:
            kpi(
                "Numerical change",
                f"{difference:+,}",
                "Increase" if difference > 0 else
                "Decrease" if difference < 0 else "No change",
                RED if difference > 0 else SEA_GREEN
            )

        if percentage_change is not None:
            st.metric(
                "Percentage change",
                f"{percentage_change:+.2f}%",
                help="Change from the first selected year to the second."
            )

        comparison_chart = crash_filtered[
            crash_filtered["Year"].isin([year_one, year_two])
        ].copy()

        fig = px.bar(
            comparison_chart,
            x="Year",
            y="Total_Accidents",
            text="Total_Accidents",
            color_discrete_sequence=[TEAL]
        )

        fig = chart_layout(
            fig,
            "Selected-year accident comparison",
            350
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="road_yoy_comparison"
        )

        yoy_report = pd.DataFrame([{
            "First_Year": year_one,
            "Second_Year": year_two,
            "First_Year_Accidents": value_one,
            "Second_Year_Accidents": value_two,
            "Numerical_Change": difference,
            "Percentage_Change": percentage_change,
            "Change_Status": (
                "Increase" if difference > 0 else
                "Decrease" if difference < 0 else "No change"
            )
        }])

        st.download_button(
            "Download Year-over-Year Comparison CSV",
            data=yoy_report.to_csv(index=False).encode("utf-8"),
            file_name="chennai_road_safety_year_comparison.csv",
            mime="text/csv",
            key="road_yoy_download"
        )

    else:
        st.info(
            "Select a reporting year range containing at least two years."
        )

    insight_box(
        "Road safety insight",
        f"The highest accident count in the selected period was "
        f"{format_number(highest['Total_Accidents'])}, recorded in "
        f"{int(highest['Year'])}."
    )

    st.markdown("#### Download filtered road safety data")

    csv_download(
        crash_filtered,
        "filtered_road_safety_analytics.csv",
        "Download filtered road safety CSV"
    )

    st.markdown("#### Filtered road safety records")

    st.dataframe(
        crash_filtered,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Historical annual records only. They do not represent live road-risk measurements."
    )


# =========================================================
# 13. DATA QUALITY
# =========================================================

elif page == "Data Quality":

    section_heading(
        "Data Quality & Validation",
        "Dataset coverage, missing values and source-total consistency checks."
    )

    metro_missing = int(metro.isna().sum().sum())
    mtc_missing = int(mtc.isna().sum().sum())
    crash_missing = int(crashes.isna().sum().sum())

    overview = pd.DataFrame([
        {
            "Dataset": "Chennai Metro",
            "Records": len(metro),
            "Columns": len(metro.columns),
            "Missing cells": metro_missing,
            "Coverage": "Apr 2023 – Jun 2026"
        },
        {
            "Dataset": "MTC Performance",
            "Records": len(mtc),
            "Columns": len(mtc.columns),
            "Missing cells": mtc_missing,
            "Coverage": "2020–21 – 2025–26"
        },
        {
            "Dataset": "Road Crashes",
            "Records": len(crashes),
            "Columns": len(crashes.columns),
            "Missing cells": crash_missing,
            "Coverage": "1998 – 2025"
        }
    ])

    st.markdown("#### Dataset health summary")

    st.dataframe(
        overview,
        hide_index=True,
        width="stretch"
    )

    crash_check = crashes.copy()

    crash_check["Accident_Component_Sum"] = (
        crash_check["Fatal_Accidents"]
        + crash_check["Grievous_Injury_Accidents"]
        + crash_check["Minor_Injury_Accidents"]
        + crash_check["Non_Injury_Accidents"]
    )

    crash_check["Persons_Component_Sum"] = (
        crash_check["Fatal_Killed"]
        + crash_check["Grievous_Injury_Injured"]
        + crash_check["Minor_Injury_Injured"]
    )

    crash_check["Accident_Total_Match"] = (
        crash_check["Accident_Component_Sum"]
        == crash_check["Total_Accidents"]
    )

    crash_check["Persons_Total_Match"] = (
        crash_check["Persons_Component_Sum"]
        == crash_check["Total_Persons_Involved"]
    )

    issue_rows = crash_check[
        (~crash_check["Accident_Total_Match"])
        | (~crash_check["Persons_Total_Match"])
    ]

    st.markdown("#### Road crash source-total validation")

    a, b, c = st.columns(3)

    with a:
        kpi(
            "Crash records checked",
            str(len(crash_check)),
            "Annual records",
            NAVY
        )

    with b:
        kpi(
            "Validation issue years",
            str(issue_rows["Year"].nunique()),
            "Records requiring review",
            RED
        )

    with c:
        kpi(
            "Missing cells in crash data",
            str(crash_missing),
            "After cleaning",
            TEAL
        )

    if not issue_rows.empty:

        st.warning(
            "Some source totals do not match their component fields. "
            "Original source values have been retained."
        )

        display_columns = [
            "Year",
            "Accident_Component_Sum",
            "Total_Accidents",
            "Accident_Total_Match",
            "Persons_Component_Sum",
            "Total_Persons_Involved",
            "Persons_Total_Match"
        ]

        st.dataframe(
            issue_rows[display_columns],
            hide_index=True,
            width="stretch"
        )

    else:
        st.success("No validation discrepancies detected.")

    st.markdown("#### Missing-value profile")

    missing_profile = pd.DataFrame({
        "Dataset": ["Metro", "MTC", "Road crashes"],
        "Missing cells": [
            metro_missing,
            mtc_missing,
            crash_missing
        ]
    })

    fig = px.bar(
        missing_profile,
        x="Dataset",
        y="Missing cells",
        color="Dataset",
        color_discrete_map={
            "Metro": TEAL,
            "MTC": SEA_GREEN,
            "Road crashes": AMBER
        }
    )

    fig.update_layout(showlegend=False)

    fig = chart_layout(
        fig,
        "Missing values by dataset",
        320
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="quality_missing_values"
    )

    st.markdown("#### Download validation report")

    csv_download(
        crash_check,
        "road_safety_validation_report.csv",
        "Download validation report"
    )

    insight_box(
        "Data integrity",
        f"The road crash dataset contains {len(issue_rows)} records with "
        "at least one source-total discrepancy. Original reported values "
        "are preserved for transparent analysis."
    )


# =========================================================
# DAY 19 - ADDITIONAL ANALYTICS PAGES

elif page == "Integrated KPI Scorecard":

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



# 14. FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    f"""
    <div style="text-align:center; color:{MUTED}; font-size:11px; padding:8px;">
        URBAN MOBILITY INTELLIGENCE SYSTEM
        &nbsp;Â·&nbsp; CHENNAI, INDIA
        <br>
        Interactive historical transport and road safety analytics
    </div>
    """,
    unsafe_allow_html=True
)




