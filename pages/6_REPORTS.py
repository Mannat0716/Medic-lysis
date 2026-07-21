import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis | Reports",
    layout="wide",
)

apply_styles()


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


st.title("REPORTS")
st.write(
    "Create filtered management reports using live MySQL data."
)

try:
    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine(),
    )
except Exception as error:
    st.error(f"Unable to load report data: {error}")
    st.stop()

if df.empty:
    st.warning("No report data is available.")
    st.stop()

df["admission_date"] = pd.to_datetime(
    df["admission_date"],
    errors="coerce",
)

filter1, filter2, filter3 = st.columns(3)

department_filter = filter1.multiselect(
    "DEPARTMENT",
    sorted(df["department"].dropna().unique()),
)

payment_filter = filter2.multiselect(
    "PAYMENT STATUS",
    sorted(df["payment_status"].dropna().unique()),
)

outcome_filter = filter3.multiselect(
    "PATIENT OUTCOME",
    sorted(df["outcome"].dropna().unique()),
)

filtered_df = df.copy()

if department_filter:
    filtered_df = filtered_df[
        filtered_df["department"].isin(department_filter)
    ]

if payment_filter:
    filtered_df = filtered_df[
        filtered_df["payment_status"].isin(payment_filter)
    ]

if outcome_filter:
    filtered_df = filtered_df[
        filtered_df["outcome"].isin(outcome_filter)
    ]

st.header("REPORT SUMMARY")

records = len(filtered_df)
treatment_value = filtered_df["treatment_cost"].sum()
average_waiting = filtered_df["waiting_time_minutes"].mean()
average_cost = filtered_df["treatment_cost"].mean()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("RECORDS", f"{records:,}")
kpi2.metric(
    "TREATMENT VALUE",
    format_indian_currency(treatment_value),
)
kpi3.metric(
    "AVERAGE WAITING",
    f"{average_waiting:.1f} min",
)
kpi4.metric(
    "AVERAGE COST",
    format_indian_currency(average_cost),
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True,
)

st.download_button(
    label="DOWNLOAD REPORT AS CSV",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="medic_lysis_report.csv",
    mime="text/csv",
    use_container_width=True,
)
