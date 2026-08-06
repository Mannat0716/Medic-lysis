import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import pandas as pd
import streamlit as st
import plotly.express as px

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis | Reports",
    layout="wide",
)


apply_styles()


# -----------------------------
# LOAD DATA
# -----------------------------

try:

    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine()
    )

except Exception as error:

    st.error(
        f"Database error: {error}"
    )

    st.stop()



if df.empty:

    st.warning(
        "No records available."
    )

    st.stop()



# -----------------------------
# CLEAN DATA
# -----------------------------

df["admission_date"] = pd.to_datetime(
    df["admission_date"],
    errors="coerce"
)


df["discharge_date"] = pd.to_datetime(
    df["discharge_date"],
    errors="coerce"
)



df["calculated_stay"] = (

    df["discharge_date"]
    -
    df["admission_date"]

).dt.days



df["calculated_stay"] = (

    df["calculated_stay"]
    .fillna(
        df["length_of_stay_days"]
    )

)



# -----------------------------
# SIDEBAR FILTERS
# -----------------------------

st.sidebar.title(
    "REPORT FILTERS"
)


department_filter = st.sidebar.multiselect(

    "DEPARTMENT",

    sorted(
        df["department"]
        .dropna()
        .unique()
    )

)



doctor_filter = st.sidebar.multiselect(

    "DOCTOR",

    sorted(
        df["doctor_name"]
        .dropna()
        .unique()
    )

)



admission_filter = st.sidebar.multiselect(

    "ADMISSION TYPE",

    sorted(
        df["admission_type"]
        .dropna()
        .unique()
    )

)



readmission_filter = st.sidebar.multiselect(

    "READMISSION STATUS",

    sorted(
        df["readmitted"]
        .dropna()
        .unique()
    )

)



# DATE FILTER

date_range = st.sidebar.date_input(

    "ADMISSION DATE RANGE",

    value=(

        df["admission_date"]
        .min()
        .date(),

        df["admission_date"]
        .max()
        .date()

    )

)



# -----------------------------
# APPLY FILTERS
# -----------------------------


filtered_df = df.copy()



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



if admission_filter:

    filtered_df = filtered_df[

        filtered_df["admission_type"]
        .isin(admission_filter)

    ]



if readmission_filter:

    filtered_df = filtered_df[

        filtered_df["readmitted"]
        .isin(readmission_filter)

    ]



if len(date_range)==2:

    start = pd.Timestamp(
        date_range[0]
    )

    end = pd.Timestamp(
        date_range[1]
    )


    filtered_df = filtered_df[

        filtered_df["admission_date"]
        .between(
            start,
            end
        )

    ]



if filtered_df.empty:

    st.warning(
        "No records match filters."
    )

    st.stop()



# -----------------------------
# HEADER
# -----------------------------

st.title(
    "HOSPITAL REPORTS"
)


st.caption(
    "Dynamic management reports generated from live MySQL hospital data."
)



# -----------------------------
# KPI
# -----------------------------


total_patients = (

    filtered_df["patient_id"]
    .nunique()

)



avg_stay = (

    filtered_df["calculated_stay"]
    .mean()

)



readmitted = (

    filtered_df["readmitted"]
    .sum()

)



previous_admission = (

    filtered_df["previous_admissions"]
    .mean()

)



c1,c2,c3,c4 = st.columns(4)



c1.metric(
    "TOTAL PATIENTS",
    f"{total_patients:,}"
)


c2.metric(
    "AVG LENGTH OF STAY",
    f"{avg_stay:.1f} days"
)


c3.metric(
    "READMISSIONS",
    f"{readmitted:,}"
)


c4.metric(
    "AVG PREVIOUS ADMISSIONS",
    f"{previous_admission:.1f}"
)




# -----------------------------
# VISUAL REPORTS
# -----------------------------


st.subheader(
    "REPORT VISUALIZATION"
)



chart1,chart2 = st.columns(2)



with chart1:


    dept = (

        filtered_df
        .groupby("department")
        .size()
        .reset_index(
            name="patients"
        )

    )


    fig = px.bar(

        dept,

        x="department",

        y="patients",

        title="Patients By Department",

        text="patients"

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )



with chart2:


    admission = (

        filtered_df
        ["admission_type"]
        .value_counts()
        .reset_index()

    )


    admission.columns=[

        "type",
        "count"

    ]



    fig = px.pie(

        admission,

        names="type",

        values="count",

        title="Admission Type Distribution"

    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )





# -----------------------------
# TABLE
# -----------------------------


st.subheader(
    "FILTERED REPORT DATA"
)



st.dataframe(

    filtered_df,

    use_container_width=True,

    hide_index=True

)



# -----------------------------
# DOWNLOAD
# -----------------------------


csv = filtered_df.to_csv(
    index=False
).encode("utf-8")



st.download_button(

    "DOWNLOAD REPORT CSV",

    csv,

    "medic_lysis_report.csv",

    "text/csv",

    use_container_width=True

)