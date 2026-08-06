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


# ---------------------------------------------------
# HEADER
# ---------------------------------------------------

st.title("PATIENT RECORDS")

st.caption(
    "Search, filter, inspect, and download hospital records stored in MySQL."
)



# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------

try:

    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine(),
    )

except Exception as error:

    st.error(
        f"Unable to load patient records: {error}"
    )

    st.stop()



if df.empty:

    st.warning(
        "No patient records are available."
    )

    st.stop()



# ---------------------------------------------------
# DATA CLEANING
# ---------------------------------------------------

df["admission_date"] = pd.to_datetime(
    df["admission_date"],
    errors="coerce"
)


df["discharge_date"] = pd.to_datetime(
    df["discharge_date"],
    errors="coerce"
)



# calculate stay if needed

if "length_of_stay_days" in df.columns:

    df["length_of_stay"] = df["length_of_stay_days"]

else:

    df["length_of_stay"] = (
        df["discharge_date"]
        -
        df["admission_date"]
    ).dt.days



# ---------------------------------------------------
# SEARCH
# ---------------------------------------------------

search_text = st.text_input(
    "SEARCH PATIENT ID OR DOCTOR NAME"
)



# ---------------------------------------------------
# FILTERS
# ---------------------------------------------------

col1, col2, col3 = st.columns(3)



department_filter = col1.multiselect(

    "DEPARTMENT",

    sorted(
        df["department"]
        .dropna()
        .unique()
    )

)



doctor_filter = col2.multiselect(

    "DOCTOR",

    sorted(
        df["doctor_name"]
        .dropna()
        .unique()
    )

)



readmission_filter = col3.multiselect(

    "READMISSION STATUS",

    sorted(
        df["readmitted"]
        .dropna()
        .unique()
    )

)



filtered_df = df.copy()



# ---------------------------------------------------
# APPLY SEARCH
# ---------------------------------------------------

if search_text:

    text_value = search_text.lower().strip()


    filtered_df = filtered_df[

        filtered_df["patient_id"]
        .astype(str)
        .str.lower()
        .str.contains(
            text_value,
            na=False
        )

        |

        filtered_df["doctor_name"]
        .astype(str)
        .str.lower()
        .str.contains(
            text_value,
            na=False
        )

    ]



# ---------------------------------------------------
# APPLY FILTERS
# ---------------------------------------------------

if department_filter:

    filtered_df = filtered_df[

        filtered_df["department"]
        .isin(department_filter)

    ]



if doctor_filter:

    filtered_df = filtered_df[

        filtered_df["doctor_name"]
        .isin(doctor_filter)

    ]



if readmission_filter:

    filtered_df = filtered_df[

        filtered_df["readmitted"]
        .isin(readmission_filter)

    ]



# ---------------------------------------------------
# KPI
# ---------------------------------------------------

k1,k2,k3,k4 = st.columns(4)



k1.metric(
    "TOTAL RECORDS",
    f"{len(filtered_df):,}"
)


k2.metric(
    "UNIQUE PATIENTS",
    f"{filtered_df['patient_id'].nunique():,}"
)


k3.metric(
    "AVG STAY",
    f"{filtered_df['length_of_stay'].mean():.1f} days"
)


k4.metric(
    "READMISSIONS",
    f"{filtered_df['readmitted'].sum():,}"
)



# ---------------------------------------------------
# TABLE
# ---------------------------------------------------

st.markdown(
"## PATIENT DATA"
)



st.dataframe(

    filtered_df,

    use_container_width=True,

    hide_index=True

)



# ---------------------------------------------------
# DOWNLOAD
# ---------------------------------------------------

csv = filtered_df.to_csv(
    index=False
)



st.download_button(

    "DOWNLOAD FILTERED RECORDS",

    data=csv.encode("utf-8"),

    file_name="filtered_hospital_records.csv",

    mime="text/csv",

    use_container_width=True

)