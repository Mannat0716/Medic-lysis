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
    page_title="Medic-Lysis | Patient Records",
    layout="wide",
)

apply_styles()

st.title("PATIENT RECORDS")
st.caption(
    "Search, filter, inspect, and download records stored in MySQL."
)

try:
    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine(),
    )
except Exception as error:
    st.error(f"Unable to load patient records: {error}")
    st.stop()

if df.empty:
    st.warning("No patient records are available.")
    st.stop()

df["admission_date"] = pd.to_datetime(
    df["admission_date"],
    errors="coerce",
)

search_text = st.text_input(
    "SEARCH PATIENT ID OR PATIENT NAME"
)

a, b, c = st.columns(3)

department_filter = a.multiselect(
    "DEPARTMENT",
    sorted(df["department"].dropna().unique()),
)

payment_filter = b.multiselect(
    "PAYMENT STATUS",
    sorted(df["payment_status"].dropna().unique()),
)

outcome_filter = c.multiselect(
    "OUTCOME",
    sorted(df["outcome"].dropna().unique()),
)

filtered_df = df.copy()

if search_text:
    text_value = search_text.strip().lower()

    filtered_df = filtered_df[
        filtered_df["patient_name"]
        .astype(str)
        .str.lower()
        .str.contains(text_value, na=False)
        |
        filtered_df["patient_id"]
        .astype(str)
        .str.contains(text_value, na=False)
    ]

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

st.metric("MATCHING RECORDS", f"{len(filtered_df):,}")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True,
)

st.download_button(
    "DOWNLOAD FILTERED RECORDS",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="filtered_hospital_records.csv",
    mime="text/csv",
)
