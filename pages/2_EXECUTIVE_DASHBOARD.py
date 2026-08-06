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
    page_title="Executive Dashboard",
    layout="wide",
)


apply_styles()


PLOTLY_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False,
    "responsive": True,
}



def style_chart(fig):

    fig.update_layout(
        template="plotly_white",
        hovermode="closest",
        margin=dict(
            l=30,
            r=30,
            t=70,
            b=30
        ),
        title_x=0.03,
        paper_bgcolor="rgba(0,0,0,0)",
    )

    return fig



# =============================
# HEADER
# =============================

st.title(
    "EXECUTIVE DASHBOARD"
)

st.caption(
    "Hospital intelligence dashboard powered by MySQL, Python and Streamlit"
)



# =============================
# LOAD DATABASE
# =============================

try:

    engine = get_engine()

    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        engine
    )


except Exception as error:

    st.error(
        f"MySQL connection failed: {error}"
    )

    st.stop()



if df.empty:

    st.warning(
        "No hospital records found."
    )

    st.stop()



# =============================
# DATA CLEANING
# =============================


df["admission_date"] = pd.to_datetime(
    df["admission_date"],
    errors="coerce"
)


df["discharge_date"] = pd.to_datetime(
    df["discharge_date"],
    errors="coerce"
)



df["length_of_stay"] = (
    df["discharge_date"]
    -
    df["admission_date"]
).dt.days



df["length_of_stay"] = (
    df["length_of_stay"]
    .fillna(
        df["length_of_stay_days"]
    )
)

# =============================
# SIDEBAR FILTERS
# =============================

with st.sidebar:

    st.markdown(
        "## DASHBOARD FILTERS"
    )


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


    readmission_filter = st.multiselect(
        "READMISSION STATUS",
        options=sorted(
            df["readmitted"]
            .dropna()
            .unique()
            .tolist()
        ),
    )


    valid_dates = (
        df["admission_date"]
        .dropna()
    )


    if not valid_dates.empty:

        selected_dates = st.date_input(
            "ADMISSION DATE RANGE",
            value=(
                valid_dates.min().date(),
                valid_dates.max().date()
            ),
            min_value=valid_dates.min().date(),
            max_value=valid_dates.max().date()
        )

    else:

        selected_dates = None



# =============================
# APPLY FILTERS
# =============================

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



if admission_type_filter:

    filtered_df = filtered_df[
        filtered_df["admission_type"]
        .isin(admission_type_filter)
    ]



if readmission_filter:

    filtered_df = filtered_df[
        filtered_df["readmitted"]
        .isin(readmission_filter)
    ]



if (
    selected_dates is not None
    and isinstance(selected_dates, tuple)
    and len(selected_dates) == 2
):

    start_date = pd.Timestamp(
        selected_dates[0]
    )

    end_date = pd.Timestamp(
        selected_dates[1]
    )


    filtered_df = filtered_df[
        filtered_df["admission_date"]
        .between(
            start_date,
            end_date
        )
    ]



if filtered_df.empty:

    st.warning(
        "No records match selected filters."
    )

    st.stop()



# =============================
# KPI CALCULATIONS
# =============================







average_length_of_stay = (
    filtered_df["length_of_stay"]
    .mean()
)




emergency_cases = (
    filtered_df["admission_type"]
    .eq("Emergency")
    .sum()
)


active_doctors = (
    filtered_df["doctor_name"]
    .nunique()
)


total_departments = (
    filtered_df["department"]
    .nunique()
)


total_records = len(filtered_df)



# =============================
# KPI DISPLAY
# =============================


st.markdown(
    "## KEY PERFORMANCE INDICATORS"
)


k1,k2,k3,k4,k5 = st.columns(5)



k1.metric(
    "AVG LENGTH OF STAY",
    f"{average_length_of_stay:.1f} days"
)


k2.metric(
    "ACTIVE DOCTORS",
    f"{active_doctors:,}"
)






k3.metric(
    "DEPARTMENTS",
    total_departments
)


k4.metric(
    "EMERGENCY CASES",
    emergency_cases
)





k5.metric(
    "TOTAL RECORDS",
    total_records
)



# =============================
# CHART DATA
# =============================


filtered_df["admission_month"] = (
    filtered_df["admission_date"]
    .dt.to_period("M")
    .astype(str)
)



monthly_admissions = (
    filtered_df
    .groupby("admission_month")
    .size()
    .reset_index(
        name="patients"
    )
)



department_patients = (
    filtered_df
    .groupby("department")
    .size()
    .reset_index(
        name="patients"
    )
    .sort_values(
        "patients",
        ascending=True
    )
)



doctor_load = (
    filtered_df
    .groupby("doctor_name")
    .size()
    .reset_index(
        name="patients"
    )
    .sort_values(
        "patients",
        ascending=False
    )
    .head(10)
)



readmission_data = (
    filtered_df["readmitted"]
    .value_counts()
    .reset_index()
)



readmission_data.columns = [
    "status",
    "patients"
]



stay_department = (
    filtered_df
    .groupby("department")
    ["length_of_stay"]
    .mean()
    .reset_index()
    .sort_values(
        "length_of_stay",
        ascending=False
    )
)



# =============================
# VISUAL ANALYSIS
# =============================





chart1, chart2 = st.columns(2)



with chart1:

    fig = px.area(
        monthly_admissions,
        x="admission_month",
        y="patients",
        markers=True,
        title="Monthly Patient Admission Trend"
    )

    fig = style_chart(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=PLOTLY_CONFIG
    )



with chart2:

    fig = px.bar(
        department_patients,
        x="patients",
        y="department",
        orientation="h",
        title="Department Patient Load",
        text="patients"
    )


    fig = style_chart(fig)


    st.plotly_chart(
        fig,
        use_container_width=True,
        config=PLOTLY_CONFIG
    )



chart3, chart4 = st.columns(2)



with chart3:

    fig = px.bar(
        doctor_load,
        x="patients",
        y="doctor_name",
        orientation="h",
        title="Top 10 Doctors by Patient Handling",
        text="patients"
    )


    fig = style_chart(fig)


    st.plotly_chart(
        fig,
        use_container_width=True,
        config=PLOTLY_CONFIG
    )



with chart4:

    fig = px.pie(
        readmission_data,
        names="status",
        values="patients",
        hole=0.5,
        title="Readmission Distribution"
    )


    fig = style_chart(fig)


    st.plotly_chart(
        fig,
        use_container_width=True,
        config=PLOTLY_CONFIG
    )




# =========================
# LENGTH OF STAY
# =========================

st.subheader(
    "Average Patient Stay by Department"
)

fig3 = px.line(
    stay_department.sort_values(
        "length_of_stay"
    ),
    x="department",
    y="length_of_stay",
    markers=True,
    title="Average Length of Stay"
)

fig3 = style_chart(fig3)

st.plotly_chart(
    fig3,
    use_container_width=True,
    config=PLOTLY_CONFIG
)