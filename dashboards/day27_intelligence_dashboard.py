
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# 1. CONFIGURATION
# =========================================================

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = ROOT / "outputs"

st.set_page_config(
    page_title="Chennai Mobility Intelligence",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Chennai Mobility Intelligence")
st.caption(
    "Advanced analytics | Machine learning | "
    "Explainability | Scenario forecasting"
)

st.markdown("---")


# =========================================================
# 2. DATA LOADING
# =========================================================

@st.cache_data
def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


day23 = OUTPUTS / "day23_feature_engineering"
day24 = OUTPUTS / "day24_advanced_machine_learning"
day25 = OUTPUTS / "day25_model_explainability"
day26 = OUTPUTS / "day26_forecasting_scenarios"

metro_features = load_csv(
    day23 / "metro_engineered_features.csv"
)

mtc_features = load_csv(
    day23 / "mtc_engineered_features.csv"
)

road_features = load_csv(
    day23 / "road_safety_engineered_features.csv"
)

model_results = load_csv(
    day24 / "leakage_free_model_comparison.csv"
)

best_models = load_csv(
    day24 / "leakage_free_best_models.csv"
)

feature_importance = load_csv(
    day25 / "metro_feature_importance.csv"
)

permutation = load_csv(
    day25 / "metro_permutation_importance.csv"
)

actual_predicted = load_csv(
    day25 / "metro_actual_vs_predicted.csv"
)

scenario_forecasts = load_csv(
    day26 / "all_domain_scenario_forecasts.csv"
)

scenario_summary = load_csv(
    day26 / "scenario_comparison_summary.csv"
)


# =========================================================
# 3. SIDEBAR NAVIGATION
# =========================================================

page = st.sidebar.radio(
    "Dashboard Navigation",
    [
        "Executive Overview",
        "Feature Engineering",
        "Model Performance",
        "Model Explainability",
        "Forecast Scenarios",
        "Business Recommendations"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "Chennai-focused mobility analytics platform"
)


# =========================================================
# 4. EXECUTIVE OVERVIEW
# =========================================================

if page == "Executive Overview":

    st.header("Executive Overview")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Metro Latest Ridership",
            "96.39 lakh",
            help="Latest available metro passenger-flow record."
        )

    with c2:
        st.metric(
            "MTC Passenger Demand",
            "34 lakh/day",
            help="Latest available annual MTC passenger-demand figure."
        )

    with c3:
        st.metric(
            "Latest Reported Road Accidents",
            "4,104",
            help="Latest year in the road-crash dataset."
        )

    st.markdown("---")

    st.subheader("Advanced Analytics Progress")

    progress_data = pd.DataFrame({
        "Stage": [
            "Feature Engineering",
            "Machine Learning",
            "Model Explainability",
            "Scenario Forecasting"
        ],
        "Status": ["Completed"] * 4
    })

    st.dataframe(
        progress_data,
        hide_index=True,
        width="stretch"
    )

    st.subheader("Model Performance Summary")

    if not model_results.empty:
        st.dataframe(
            model_results,
            hide_index=True,
            width="stretch"
        )
    else:
        st.warning("Model comparison data is unavailable.")

    st.info(
        "Forecasts and model outputs are exploratory. "
        "They should not be treated as operational guarantees."
    )


# =========================================================
# 5. FEATURE ENGINEERING
# =========================================================

elif page == "Feature Engineering":

    st.header("Advanced Feature Engineering")

    tabs = st.tabs([
        "Metro",
        "MTC Bus",
        "Road Safety"
    ])

    datasets = [
        ("Metro", metro_features),
        ("MTC Bus", mtc_features),
        ("Road Safety", road_features)
    ]

    for tab, (name, data) in zip(tabs, datasets):

        with tab:
            st.subheader(f"{name} Engineered Features")

            if data.empty:
                st.warning("Feature dataset not found.")
            else:
                st.metric(
                    "Available Records",
                    len(data)
                )

                st.dataframe(
                    data,
                    hide_index=True,
                    width="stretch"
                )

                numeric_columns = data.select_dtypes(
                    include="number"
                ).columns.tolist()

                if numeric_columns:
                    selected = st.selectbox(
                        f"Explore a numeric feature - {name}",
                        numeric_columns,
                        key=f"feature_{name}"
                    )

                    fig = px.line(
                        data,
                        y=selected,
                        title=f"{name}: {selected}"
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch"
                    )


# =========================================================
# 6. MODEL PERFORMANCE
# =========================================================

elif page == "Model Performance":

    st.header("Leakage-Free Model Evaluation")

    st.caption(
        "Chronological holdout evaluation using prior-period features."
    )

    if model_results.empty:
        st.warning("Model comparison file not found.")

    else:
        st.subheader("Model Comparison")

        st.dataframe(
            model_results,
            hide_index=True,
            width="stretch"
        )

        if {"Model", "MAE"}.issubset(model_results.columns):

            domain_column = (
                "Domain"
                if "Domain" in model_results.columns
                else None
            )

            if domain_column:
                selected_domain = st.selectbox(
                    "Select mobility domain",
                    model_results["Domain"].dropna().unique()
                )

                filtered = model_results[
                    model_results["Domain"] == selected_domain
                ]
            else:
                filtered = model_results

            fig = px.bar(
                filtered,
                x="Model",
                y="MAE",
                color="Model",
                title="Model MAE Comparison",
                text_auto=".2s"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        if not best_models.empty:
            st.subheader("Selected Models")
            st.dataframe(
                best_models,
                hide_index=True,
                width="stretch"
            )

        st.warning(
            "Metro Random Forest improved on its persistence "
            "baseline in the holdout evaluation. MTC and Road "
            "Safety ML models did not outperform their baselines. "
            "Small test samples limit confidence."
        )


# =========================================================
# 7. MODEL EXPLAINABILITY
# =========================================================

elif page == "Model Explainability":

    st.header("Metro Model Explainability")

    st.caption(
        "Understanding the features used by the Metro Random Forest."
    )

    if not feature_importance.empty:

        st.subheader("Built-in Feature Importance")

        fig = px.bar(
            feature_importance.sort_values("Importance"),
            x="Importance",
            y="Feature",
            orientation="h",
            title="Random Forest Feature Importance",
            text_auto=".3f"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.dataframe(
            feature_importance,
            hide_index=True,
            width="stretch"
        )

    if not permutation.empty:

        st.subheader("Permutation Importance")

        fig = px.bar(
            permutation.sort_values("Importance_Mean"),
            x="Importance_Mean",
            y="Feature",
            orientation="h",
            error_x="Importance_Std",
            title="Holdout Permutation Importance"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.dataframe(
            permutation,
            hide_index=True,
            width="stretch"
        )

    if not actual_predicted.empty:

        st.subheader("Actual vs Predicted Ridership")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=actual_predicted["Month"],
            y=actual_predicted["Actual_Ridership"],
            mode="lines+markers",
            name="Actual"
        ))

        fig.add_trace(go.Scatter(
            x=actual_predicted["Month"],
            y=actual_predicted["Predicted_Ridership"],
            mode="lines+markers",
            name="Random Forest"
        ))

        fig.add_trace(go.Scatter(
            x=actual_predicted["Month"],
            y=actual_predicted["Previous_Month_Ridership"],
            mode="lines",
            name="Persistence Baseline"
        ))

        fig.update_layout(
            title="Metro Ridership Prediction Evaluation",
            xaxis_title="Month",
            yaxis_title="Passenger Flow",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.info(
        "Previous-month ridership contributed approximately "
        "73.49% of built-in feature importance. This is a "
        "model-specific measure, not a causal relationship."
    )


# =========================================================
# 8. FORECAST SCENARIOS
# =========================================================

elif page == "Forecast Scenarios":

    st.header("Mobility Forecast Scenario Analysis")

    if scenario_forecasts.empty:
        st.warning("Scenario forecast file not found.")

    else:
        domain = st.selectbox(
            "Select mobility domain",
            scenario_forecasts["Domain"].unique()
        )

        filtered = scenario_forecasts[
            scenario_forecasts["Domain"] == domain
        ]

        fig = px.line(
            filtered,
            x="Period",
            y="Forecast",
            color="Scenario",
            markers=True,
            title=f"{domain} - Forecast Scenarios"
        )

        fig.update_layout(
            hovermode="x unified",
            xaxis_title="Forecast Period",
            yaxis_title="Forecast Value"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.subheader("Scenario Forecast Values")

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch"
        )

        if not scenario_summary.empty:

            st.subheader("Scenario Summary")

            summary = scenario_summary[
                scenario_summary["Domain"] == domain
            ]

            st.dataframe(
                summary,
                hide_index=True,
                width="stretch"
            )

        st.caption(
            "Scenarios are assumption-driven planning estimates, "
            "not statistical confidence intervals."
        )


# =========================================================
# 9. BUSINESS RECOMMENDATIONS
# =========================================================

elif page == "Business Recommendations":

    st.header("Strategic Mobility Recommendations")

    st.subheader("Metro Rail")

    st.markdown("""
    - Investigate the recent ridership decline.
    - Monitor monthly ticket-channel contributions.
    - Align passenger capacity with observed demand.
    - Track actual ridership against forecast scenarios.
    """)

    st.subheader("MTC Bus Transport")

    st.markdown("""
    - Monitor passenger demand and fleet utilization.
    - Align bus deployment with passenger requirements.
    - Review occupancy and service efficiency.
    - Validate forecasts with additional annual observations.
    """)

    st.subheader("Road Safety")

    st.markdown("""
    - Investigate locations and factors associated with crashes
      using additional location-level data.
    - Monitor fatal and injury accident trends separately.
    - Prioritize evidence-based road safety interventions.
    - Preserve source-data discrepancies during reporting.
    """)

    st.subheader("Machine Learning Governance")

    st.markdown("""
    - Continue chronological model validation.
    - Collect more observations before operational deployment.
    - Compare machine learning against simple baselines.
    - Avoid presenting exploratory scenarios as guaranteed outcomes.
    """)


# =========================================================
# 10. FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "Urban Mobility Intelligence System | Chennai, India | "
    "Advanced Analytics Dashboard"
)
