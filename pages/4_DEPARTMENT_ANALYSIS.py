import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import pandas as pd
import plotly.express as px
import streamlit as st

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis | Department Analysis",
    layout="wide",
)

apply_styles()


PLOTLY_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False,
    "scrollZoom": False,
    "responsive": True,
}


def format_indian_currency(value: float) -> str:
    if pd.isna(value):
        return "₹0"

    if value >= 10_000_000:
        return f"₹{value / 10_000_000:.2f} Cr"

    if value >= 100_000:
        return f"₹{value / 100_000:.2f} Lakh"

    if value >= 1_000:
        return f"₹{value / 1_000:.1f}K"

    return f"₹{value:,.0f}"


# ---------------------------------------------------------
# PAGE HEADING
# ---------------------------------------------------------

st.title("DEPARTMENT ANALYSIS")

st.write(
    "Compare departments using workload, waiting time, cost, "
    "satisfaction and patient outcomes."
)


# ---------------------------------------------------------
# LOAD MYSQL DATA
# ---------------------------------------------------------

try:
    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine(),
    )

except Exception as error:
    st.error(
        f"Unable to load department data: {error}"
    )
    st.stop()


if df.empty:
    st.warning(
        "No hospital records are available for analysis."
    )
    st.stop()


# ---------------------------------------------------------
# DEPARTMENT SUMMARY
# ---------------------------------------------------------

summary = (
    df.groupby("department")
    .agg(
        patients=(
            "patient_id",
            "nunique",
        ),
        average_waiting=(
            "waiting_time_minutes",
            "mean",
        ),
        average_cost=(
            "treatment_cost",
            "mean",
        ),
        treatment_value=(
            "treatment_cost",
            "sum",
        ),
        satisfaction=(
            "satisfaction_score",
            "mean",
        ),
        readmissions=(
            "outcome",
            lambda values: (
                values == "Readmitted"
            ).sum(),
        ),
    )
    .reset_index()
)


display_summary = summary.copy()

display_summary["average_waiting"] = (
    display_summary["average_waiting"]
    .round(1)
)

display_summary["average_cost"] = (
    display_summary["average_cost"]
    .apply(format_indian_currency)
)

display_summary["treatment_value"] = (
    display_summary["treatment_value"]
    .apply(format_indian_currency)
)

display_summary["satisfaction"] = (
    display_summary["satisfaction"]
    .round(1)
)


st.subheader("DEPARTMENT PERFORMANCE SUMMARY")

st.dataframe(
    display_summary,
    use_container_width=True,
    hide_index=True,
)

# ---------------------------------------------------------
# INTERACTIVE METRIC SELECTION
# ---------------------------------------------------------

selected_metric = st.selectbox(
    "CHOOSE COMPARISON METRIC",
    options=[
        "patients",
        "average_waiting",
        "average_cost",
        "treatment_value",
        "satisfaction",
        "readmissions",
    ],
    format_func=lambda value: (
        value.replace("_", " ").title()
    ),
)


# ---------------------------------------------------------
# INTERACTIVE GRAPHS
# ---------------------------------------------------------

chart1, chart2 = st.columns(2)


with chart1:
    bar_chart = px.bar(
        summary.sort_values(
            selected_metric,
            ascending=False,
        ),
        x="department",
        y=selected_metric,
        color=selected_metric,
        color_continuous_scale="Teal",
        text_auto=".2s",
        title=(
            "Department Comparison: "
            + selected_metric
            .replace("_", " ")
            .title()
        ),
        labels={
            "department": "Department",
            selected_metric: (
                selected_metric
                .replace("_", " ")
                .title()
            ),
        },
    )

    bar_chart.update_layout(
        height=390,
        template="plotly_white",
        coloraxis_showscale=False,
        dragmode=False,
        margin=dict(
            l=20,
            r=20,
            t=65,
            b=70,
        ),
        title_x=0.03,
    )

    bar_chart.update_xaxes(
        tickangle=-25,
    )

    st.plotly_chart(
        bar_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="department_metric_bar",
    )


with chart2:
    scatter_chart = px.scatter(
        summary,
        x="average_waiting",
        y="satisfaction",
        size="patients",
        color="treatment_value",
        hover_name="department",
        color_continuous_scale="Tealgrn",
        title=(
            "Waiting Time, Satisfaction "
            "and Patient Volume"
        ),
        labels={
            "average_waiting":
                "Average Waiting Time (Minutes)",
            "satisfaction":
                "Average Satisfaction Score",
            "patients":
                "Number of Patients",
            "treatment_value":
                "Treatment Revenue",
        },
    )

    scatter_chart.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>"
            "Waiting time: %{x:.1f} min<br>"
            "Satisfaction: %{y:.1f}/5<br>"
            "Patient volume: %{marker.size}"
            "<extra></extra>"
        )
    )

    scatter_chart.add_hline(
        y=4,
        line_dash="dash",
        annotation_text="Satisfaction target: 4",
    )

    scatter_chart.add_vline(
        x=45,
        line_dash="dash",
        annotation_text="Waiting target: 45 min",
    )

    scatter_chart.update_layout(
        height=390,
        template="plotly_white",
        dragmode=False,
        margin=dict(
            l=20,
            r=20,
            t=65,
            b=55,
        ),
        title_x=0.03,
    )

    st.plotly_chart(
        scatter_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="department_scatter_chart",
    )


# ---------------------------------------------------------
# SIDE-BY-SIDE DEPARTMENT COMPARISON
# ---------------------------------------------------------

st.header("COMPARE TWO DEPARTMENTS")

department_options = sorted(
    summary["department"]
    .dropna()
    .unique()
)

comparison1, comparison2 = st.columns(2)

department_1 = comparison1.selectbox(
    "DEPARTMENT 1",
    options=department_options,
    key="department_comparison_1",
)

department_2 = comparison2.selectbox(
    "DEPARTMENT 2",
    options=department_options,
    index=min(
        1,
        len(department_options) - 1,
    ),
    key="department_comparison_2",
)


comparison_df = summary[
    summary["department"].isin(
        [
            department_1,
            department_2,
        ]
    )
].copy()


comparison_display = comparison_df.copy()

comparison_display["average_waiting"] = (
    comparison_display["average_waiting"]
    .round(1)
)

comparison_display["average_cost"] = (
    comparison_display["average_cost"]
    .apply(format_indian_currency)
)

comparison_display["treatment_value"] = (
    comparison_display["treatment_value"]
    .apply(format_indian_currency)
)

comparison_display["satisfaction"] = (
    comparison_display["satisfaction"]
    .round(1)
)


st.dataframe(
    comparison_display,
    use_container_width=True,
    hide_index=True,
)