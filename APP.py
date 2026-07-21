import pandas as pd
import streamlit as st

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_styles()

st.markdown(
    """
    <style>
    .home-hero {
        padding: 28px;
        border: 1px solid #cfe2e6;
        border-radius: 18px;
        background:
            radial-gradient(circle at top right, rgba(20,140,145,.20), transparent 38%),
            linear-gradient(135deg, rgba(255,255,255,.96), rgba(229,245,247,.94));
        margin-bottom: 20px;
    }
    .home-hero h1 {
        margin: 0 0 8px 0;
        font-size: 2.5rem;
    }
    .home-hero p {
        color: #58717b;
        margin: 0;
    }
    .problem-card {
        background: rgba(255,255,255,.90);
        border: 1px solid #d5e3e8;
        border-radius: 16px;
        padding: 22px;
        min-height: 190px;
    }
    .problem-title {
        font-size: 1.1rem;
        font-weight: 800;
        color: #12374a;
    }
    .problem-value {
        margin-top: 24px;
        font-size: 1.75rem;
        font-weight: 900;
        color: #148c91;
    }
    .problem-description {
        margin-top: 24px;
        color: #5b707a;
        font-size: .9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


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


st.markdown(
    """
    <div class="home-hero">
        <h1>MEDIC-LYSIS</h1>
        <p>
            Hospital operations intelligence powered by Python,
            Streamlit and live MySQL data.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine(),
    )
except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()

if df.empty:
    st.warning(
        "No records are available. Use UPLOAD DATA or "
        "ADD NEW RECORD to insert hospital data."
    )
    st.stop()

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

with st.expander("REAL-TIME FILTERS", expanded=False):
    filter1, filter2, filter3 = st.columns(3)

    selected_departments = filter1.multiselect(
        "DEPARTMENT",
        sorted(df["department"].dropna().unique()),
    )

    selected_admission_types = filter2.multiselect(
        "ADMISSION TYPE",
        sorted(df["admission_type"].dropna().unique()),
    )

    selected_payment_status = filter3.multiselect(
        "PAYMENT STATUS",
        sorted(df["payment_status"].dropna().unique()),
    )

    filter4, filter5 = st.columns(2)

    selected_outcomes = filter4.multiselect(
        "PATIENT OUTCOME",
        sorted(df["outcome"].dropna().unique()),
    )

    valid_dates = df["admission_date"].dropna()

    if valid_dates.empty:
        selected_dates = None
        filter5.warning("No valid admission dates.")
    else:
        minimum_date = valid_dates.min().date()
        maximum_date = valid_dates.max().date()

        selected_dates = filter5.date_input(
            "ADMISSION DATE RANGE",
            value=(minimum_date, maximum_date),
            min_value=minimum_date,
            max_value=maximum_date,
        )

filtered_df = df.copy()

if selected_departments:
    filtered_df = filtered_df[
        filtered_df["department"].isin(selected_departments)
    ]

if selected_admission_types:
    filtered_df = filtered_df[
        filtered_df["admission_type"].isin(
            selected_admission_types
        )
    ]

if selected_payment_status:
    filtered_df = filtered_df[
        filtered_df["payment_status"].isin(
            selected_payment_status
        )
    ]

if selected_outcomes:
    filtered_df = filtered_df[
        filtered_df["outcome"].isin(selected_outcomes)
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
    st.warning("No records match the selected filters.")
    st.stop()

total_patients = filtered_df["patient_id"].nunique()
total_revenue = filtered_df["treatment_cost"].sum()
average_waiting = filtered_df["waiting_time_minutes"].mean()
average_satisfaction = filtered_df["satisfaction_score"].mean()
pending_revenue = filtered_df.loc[
    filtered_df["payment_status"].eq("Pending"),
    "treatment_cost",
].sum()

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

kpi1.metric("TOTAL PATIENTS", f"{total_patients:,}")
kpi2.metric(
    "TOTAL REVENUE",
    format_indian_currency(total_revenue),
)
kpi3.metric(
    "AVERAGE WAITING",
    f"{average_waiting:.1f} min",
)
kpi4.metric(
    "SATISFACTION",
    f"{average_satisfaction:.1f}/5",
)
kpi5.metric(
    "PENDING REVENUE",
    format_indian_currency(pending_revenue),
)

st.header("WHAT THIS SYSTEM SOLVES")

department_counts = (
    filtered_df["department"]
    .dropna()
    .value_counts()
)

waiting_summary = (
    filtered_df
    .dropna(subset=["department"])
    .groupby("department")["waiting_time_minutes"]
    .mean()
    .sort_values(ascending=False)
)

revenue_summary = (
    filtered_df
    .dropna(subset=["department"])
    .groupby("department")["treatment_cost"]
    .sum()
    .sort_values(ascending=False)
)

if (
    department_counts.empty
    or waiting_summary.empty
    or revenue_summary.empty
):
    st.info("Not enough department data to create operational insights.")
else:
    problem1, problem2, problem3 = st.columns(3)

    problem_cards = [
        (
            problem1,
            "Waiting-Time Control",
            f"{waiting_summary.iloc[0]:.1f} min",
            f"{waiting_summary.index[0]} currently has the highest average waiting time.",
        ),
        (
            problem2,
            "Department Workload",
            f"{department_counts.iloc[0]:,} patients",
            f"{department_counts.index[0]} currently handles the highest patient volume.",
        ),
        (
            problem3,
            "Financial Visibility",
            format_indian_currency(revenue_summary.iloc[0]),
            f"{revenue_summary.index[0]} currently contributes the highest treatment revenue.",
        ),
    ]

    for container, title, value, description in problem_cards:
        with container:
            st.markdown(
                f"""
                <div class="problem-card">
                    <div class="problem-title">{title}</div>
                    <div class="problem-value">{value}</div>
                    <div class="problem-description">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.header("RECENT PATIENT RECORDS")

recent_columns = [
    "patient_id",
    "patient_name",
    "department",
    "doctor_name",
    "admission_date",
    "treatment_cost",
    "payment_status",
    "outcome",
]

available_columns = [
    column
    for column in recent_columns
    if column in filtered_df.columns
]

recent_records = (
    filtered_df[available_columns]
    .sort_values("admission_date", ascending=False)
    .head(10)
)

st.dataframe(
    recent_records,
    use_container_width=True,
    hide_index=True,
)
