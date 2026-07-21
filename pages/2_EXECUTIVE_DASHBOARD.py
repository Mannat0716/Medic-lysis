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
    page_title="Medic-Lysis | Executive Dashboard",
    layout="wide",
)

apply_styles()


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def format_indian_currency(value: float) -> str:
    """Display revenue in ₹, K, Lakh, or Crore."""

    if pd.isna(value):
        return "₹0"

    if value >= 10_000_000:
        return f"₹{value / 10_000_000:.2f} Cr"

    if value >= 100_000:
        return f"₹{value / 100_000:.2f} Lakh"

    if value >= 1_000:
        return f"₹{value / 1_000:.1f}K"

    return f"₹{value:,.0f}"


PLOTLY_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False,
    "scrollZoom": False,
    "responsive": True,
    "staticPlot": False,
}


def style_chart(
    figure,
    hovermode="closest",
    show_legend=True,
):

    figure.update_layout(
        template="plotly_white",
        transition_duration=500,
        hovermode=hovermode,
        dragmode=False,
        margin=dict(
            l=30,
            r=30,
            t=80,
            b=35,
        ),
        title_x=0.03,
        legend_title_text="",
        showlegend=show_legend,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
    )

    return figure


# ---------------------------------------------------------
# PAGE HEADING
# ---------------------------------------------------------

st.title("EXECUTIVE DASHBOARD")

st.caption(
    "Use the filters to interact with live hospital data stored in MySQL."
)


# ---------------------------------------------------------
# LOAD MYSQL DATA
# ---------------------------------------------------------

try:
    engine = get_engine()

    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        engine,
    )

except Exception as error:
    st.error(f"Unable to connect to MySQL: {error}")
    st.stop()


if df.empty:
    st.warning(
        "No hospital records are available. "
        "Use UPLOAD DATA or ADD NEW RECORD to insert data."
    )
    st.stop()


# ---------------------------------------------------------
# DATA PREPARATION
# ---------------------------------------------------------

df["admission_date"] = pd.to_datetime(
    df["admission_date"],
    errors="coerce",
)

df["discharge_date"] = pd.to_datetime(
    df["discharge_date"],
    errors="coerce",
)

df["length_of_stay"] = (
    df["discharge_date"] - df["admission_date"]
).dt.days


# ---------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------

with st.sidebar:

    st.markdown("## DASHBOARD FILTERS")

    department_filter = st.multiselect(
        "DEPARTMENT",
        options=sorted(
            df["department"]
            .dropna()
            .unique()
            .tolist()
        ),
    )

    doctor_filter = st.multiselect(
        "DOCTOR",
        options=sorted(
            df["doctor_name"]
            .dropna()
            .unique()
            .tolist()
        ),
    )

    admission_type_filter = st.multiselect(
        "ADMISSION TYPE",
        options=sorted(
            df["admission_type"]
            .dropna()
            .unique()
            .tolist()
        ),
    )

    payment_status_filter = st.multiselect(
        "PAYMENT STATUS",
        options=sorted(
            df["payment_status"]
            .dropna()
            .unique()
            .tolist()
        ),
    )

    outcome_filter = st.multiselect(
        "PATIENT OUTCOME",
        options=sorted(
            df["outcome"]
            .dropna()
            .unique()
            .tolist()
        ),
    )

    valid_dates = df["admission_date"].dropna()

    if not valid_dates.empty:

        minimum_date = valid_dates.min().date()
        maximum_date = valid_dates.max().date()

        selected_dates = st.date_input(
            "ADMISSION DATE RANGE",
            value=(
                minimum_date,
                maximum_date,
            ),
            min_value=minimum_date,
            max_value=maximum_date,
        )

    else:
        selected_dates = None


# ---------------------------------------------------------
# APPLY FILTERS
# ---------------------------------------------------------

filtered_df = df.copy()


if department_filter:
    filtered_df = filtered_df[
        filtered_df["department"].isin(
            department_filter
        )
    ]


if doctor_filter:
    filtered_df = filtered_df[
        filtered_df["doctor_name"].isin(
            doctor_filter
        )
    ]


if admission_type_filter:
    filtered_df = filtered_df[
        filtered_df["admission_type"].isin(
            admission_type_filter
        )
    ]


if payment_status_filter:
    filtered_df = filtered_df[
        filtered_df["payment_status"].isin(
            payment_status_filter
        )
    ]


if outcome_filter:
    filtered_df = filtered_df[
        filtered_df["outcome"].isin(
            outcome_filter
        )
    ]


if (
    selected_dates is not None
    and isinstance(selected_dates, tuple)
    and len(selected_dates) == 2
):

    start_date = pd.Timestamp(selected_dates[0])
    end_date = pd.Timestamp(selected_dates[1])

    filtered_df = filtered_df[
        filtered_df["admission_date"].between(
            start_date,
            end_date,
        )
    ]


if filtered_df.empty:
    st.warning(
        "No hospital records match the selected filters."
    )
    st.stop()


# ---------------------------------------------------------
# KPI CALCULATIONS
# ---------------------------------------------------------

total_patients = filtered_df[
    "patient_id"
].nunique()


total_revenue = filtered_df[
    "treatment_cost"
].sum()


average_waiting = filtered_df[
    "waiting_time_minutes"
].mean()


average_satisfaction = filtered_df[
    "satisfaction_score"
].mean()


average_cost = filtered_df[
    "treatment_cost"
].mean()


readmitted_patients = (
    filtered_df["outcome"]
    .eq("Readmitted")
    .sum()
)


pending_revenue = filtered_df.loc[
    filtered_df["payment_status"].eq("Pending"),
    "treatment_cost",
].sum()


average_length_of_stay = filtered_df[
    "length_of_stay"
].mean()


emergency_admissions = (
    filtered_df["admission_type"]
    .eq("Emergency")
    .sum()
)


recovered_patients = (
    filtered_df["outcome"]
    .eq("Recovered")
    .sum()
)


active_doctors = filtered_df[
    "doctor_name"
].nunique()


total_departments = filtered_df[
    "department"
].nunique()


# ---------------------------------------------------------
# KPI DISPLAY
# ---------------------------------------------------------

st.markdown("## KEY PERFORMANCE INDICATORS")


row1 = st.columns(4)

row1[0].metric(
    "TOTAL PATIENTS",
    f"{total_patients:,}",
    help="Unique patients in the selected data.",
)

row1[1].metric(
    "TOTAL REVENUE",
    format_indian_currency(total_revenue),
    help="Total treatment value for the selected data.",
)

row1[2].metric(
    "AVERAGE WAITING TIME",
    f"{average_waiting:.1f} min",
    help="Average waiting time before treatment.",
)

row1[3].metric(
    "AVERAGE SATISFACTION",
    f"{average_satisfaction:.1f}/5",
    help="Average patient satisfaction score.",
)


row2 = st.columns(4)

row2[0].metric(
    "AVERAGE COST PER PATIENT",
    f"₹{average_cost:,.0f}",
    help="Average treatment cost per patient.",
)

row2[1].metric(
    "READMITTED PATIENTS",
    f"{readmitted_patients:,}",
)

row2[2].metric(
    "PENDING REVENUE",
    format_indian_currency(pending_revenue),
)

row2[3].metric(
    "AVERAGE LENGTH OF STAY",
    f"{average_length_of_stay:.1f} days",
)


row3 = st.columns(4)

row3[0].metric(
    "EMERGENCY ADMISSIONS",
    f"{emergency_admissions:,}",
)

row3[1].metric(
    "RECOVERED PATIENTS",
    f"{recovered_patients:,}",
)

row3[2].metric(
    "ACTIVE DOCTORS",
    f"{active_doctors:,}",
)

row3[3].metric(
    "DEPARTMENTS",
    f"{total_departments:,}",
)


# ---------------------------------------------------------
# OPERATIONAL INSIGHTS
# ---------------------------------------------------------

st.markdown("## OPERATIONAL INSIGHTS")


insight1, insight2, insight3 = st.columns(3)


with insight1:

    if average_waiting > 60:

        st.error(
            "HIGH WAITING TIME: "
            "Average waiting time is above 60 minutes."
        )

    elif average_waiting > 45:

        st.warning(
            "MODERATE DELAY: "
            "Average waiting time is above the 45-minute target."
        )

    else:

        st.success(
            "WAITING TIME: "
            "Average waiting time is within the target."
        )


with insight2:

    if pending_revenue > 0:

        st.warning(
            "PENDING PAYMENTS: "
            f"{format_indian_currency(pending_revenue)} "
            "is still pending."
        )

    else:

        st.success(
            "PAYMENTS: No pending revenue."
        )


with insight3:

    if readmitted_patients > 0:

        st.info(
            "READMISSIONS: "
            f"{readmitted_patients:,} patients were readmitted."
        )

    else:

        st.success(
            "READMISSIONS: No readmitted patients."
        )


# ---------------------------------------------------------
# PREPARE GRAPH DATA
# ---------------------------------------------------------

filtered_df["admission_month"] = (
    filtered_df["admission_date"]
    .dt.to_period("M")
    .astype(str)
)


monthly_data = (
    filtered_df
    .groupby("admission_month")
    .size()
    .reset_index(name="admissions")
)


department_data = (
    filtered_df
    .groupby("department")
    .size()
    .reset_index(name="patients")
)


waiting_data = (
    filtered_df
    .groupby(
        "department",
        as_index=False,
    )["waiting_time_minutes"]
    .mean()
    .sort_values(
        "waiting_time_minutes",
        ascending=False,
    )
)


waiting_data["performance"] = waiting_data[
    "waiting_time_minutes"
].apply(
    lambda value: (
        "High delay"
        if value > 60
        else "Moderate delay"
        if value > 45
        else "Within target"
    )
)


revenue_data = (
    filtered_df
    .groupby(
        "department",
        as_index=False,
    )["treatment_cost"]
    .sum()
    .sort_values(
        "treatment_cost",
        ascending=False,
    )
)


outcome_data = (
    filtered_df["outcome"]
    .value_counts()
    .reset_index()
)

outcome_data.columns = [
    "outcome",
    "patients",
]


payment_data = (
    filtered_df["payment_status"]
    .value_counts()
    .reset_index()
)

payment_data.columns = [
    "payment_status",
    "records",
]


satisfaction_data = (
    filtered_df
    .groupby(
        "department",
        as_index=False,
    )["satisfaction_score"]
    .mean()
    .sort_values(
        "satisfaction_score",
        ascending=False,
    )
)


# ---------------------------------------------------------
# VISUAL ANALYSIS
# ---------------------------------------------------------

st.markdown("## INTERACTIVE VISUAL ANALYSIS")


# ROW 1

chart1, chart2 = st.columns(2)


with chart1:

    monthly_chart = px.area(
        monthly_data,
        x="admission_month",
        y="admissions",
        markers=True,
        title="Monthly Patient Admission Trend",
        labels={
            "admission_month": "Month",
            "admissions": "Admissions",
        },
    )

    monthly_chart.update_traces(
        line=dict(
            width=4,
            color="#148C91",
        ),
        fillcolor="rgba(20, 140, 145, 0.20)",
        marker=dict(
            size=9,
            color="#0E6170",
        ),
        hovertemplate=(
            "<b>Month: %{x}</b><br>"
            "Admissions: %{y:,}"
            "<extra></extra>"
        ),
    )

    style_chart(
        monthly_chart,
        hovermode="x unified",
        show_legend=False,
    )

    st.plotly_chart(
        monthly_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="monthly_admissions_chart",
    )


with chart2:

    department_chart = px.bar(
        department_data.sort_values("patients"),
        x="patients",
        y="department",
        orientation="h",
        text="patients",
        color="patients",
        color_continuous_scale="Teal",
        title="Patient Workload by Department",
        labels={
            "patients": "Number of Patients",
            "department": "Department",
        },
    )

    department_chart.update_traces(
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Patients: %{x:,}"
            "<extra></extra>"
        ),
    )

    style_chart(
        department_chart,
        show_legend=False,
    )

    department_chart.update_layout(
        coloraxis_showscale=False,
    )

    st.plotly_chart(
        department_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="department_workload_chart",
    )


# ROW 2

chart3, chart4 = st.columns(2)


with chart3:

    waiting_chart = px.bar(
        waiting_data,
        x="waiting_time_minutes",
        y="department",
        orientation="h",
        text_auto=".1f",
        color="performance",
        title="Average Waiting Time by Department",
        labels={
            "waiting_time_minutes":
                "Average Waiting Time (Minutes)",
            "department":
                "Department",
            "performance":
                "Performance",
        },
        category_orders={
            "performance": [
                "High delay",
                "Moderate delay",
                "Within target",
            ],
        },
    )

    waiting_chart.add_vline(
        x=45,
        line_dash="dash",
        line_width=2,
        line_color="#D97706",
        annotation_text="45-minute target",
        annotation_position="top",
    )

    waiting_chart.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Average Waiting: %{x:.1f} min"
            "<extra></extra>"
        ),
    )

    style_chart(waiting_chart)

    st.plotly_chart(
        waiting_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="waiting_time_chart",
    )


with chart4:

    revenue_chart = px.treemap(
        revenue_data,
        path=["department"],
        values="treatment_cost",
        color="treatment_cost",
        color_continuous_scale="Tealgrn",
        title="Revenue Contribution by Department",
        custom_data=[
            "treatment_cost",
        ],
    )

    revenue_chart.update_traces(
        texttemplate=(
            "<b>%{label}</b><br>"
            "₹%{customdata[0]:,.0f}"
        ),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Revenue: ₹%{customdata[0]:,.0f}"
            "<extra></extra>"
        ),
    )

    revenue_chart.update_layout(
        transition_duration=500,
        margin=dict(
            l=10,
            r=10,
            t=80,
            b=10,
        ),
        title_x=0.03,
        paper_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        revenue_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="revenue_treemap_chart",
    )


# ROW 3

chart5, chart6 = st.columns(2)


with chart5:

    outcome_chart = px.pie(
        outcome_data,
        names="outcome",
        values="patients",
        hole=0.58,
        title="Patient Outcome Distribution",
    )

    outcome_chart.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Patients: %{value:,}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        ),
        pull=[
            0.04
            if index == 0
            else 0
            for index in range(len(outcome_data))
        ],
    )

    style_chart(outcome_chart)

    st.plotly_chart(
        outcome_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="outcome_donut_chart",
    )


with chart6:

    payment_chart = px.pie(
        payment_data,
        names="payment_status",
        values="records",
        hole=0.58,
        title="Payment Status Distribution",
    )

    payment_chart.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Records: %{value:,}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        ),
    )

    style_chart(payment_chart)

    st.plotly_chart(
        payment_chart,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key="payment_donut_chart",
    )


# ROW 4

st.markdown("### PATIENT SATISFACTION BY DEPARTMENT")


satisfaction_chart = px.scatter(
    satisfaction_data,
    x="department",
    y="satisfaction_score",
    size="satisfaction_score",
    color="satisfaction_score",
    color_continuous_scale="Teal",
    title="Average Satisfaction Score Across Departments",
    labels={
        "department": "Department",
        "satisfaction_score": "Average Satisfaction Score",
    },
)


satisfaction_chart.update_traces(
    marker=dict(
        line=dict(
            width=1,
            color="white",
        )
    ),
    hovertemplate=(
        "<b>%{x}</b><br>"
        "Average Satisfaction: %{y:.2f}/5"
        "<extra></extra>"
    ),
)


satisfaction_chart.add_hline(
    y=4,
    line_dash="dash",
    line_color="#148C91",
    annotation_text="Target score: 4",
)


style_chart(
    satisfaction_chart,
    show_legend=False,
)


satisfaction_chart.update_layout(
    coloraxis_showscale=False,
)


st.plotly_chart(
    satisfaction_chart,
    use_container_width=True,
    config=PLOTLY_CONFIG,
    key="satisfaction_scatter_chart",
)


# ---------------------------------------------------------
# FILTERED RECORDS
# ---------------------------------------------------------

st.markdown("## FILTERED PATIENT RECORDS")


display_columns = [
    "patient_id",
    "patient_name",
    "department",
    "doctor_name",
    "admission_date",
    "admission_type",
    "waiting_time_minutes",
    "treatment_cost",
    "payment_status",
    "outcome",
    "satisfaction_score",
]


display_df = (
    filtered_df[display_columns]
    .sort_values(
        "admission_date",
        ascending=False,
    )
)


st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
)


csv_data = display_df.to_csv(
    index=False,
).encode("utf-8")


st.download_button(
    label="DOWNLOAD FILTERED DASHBOARD DATA",
    data=csv_data,
    file_name="medic_lysis_dashboard_data.csv",
    mime="text/csv",
    use_container_width=True,
)