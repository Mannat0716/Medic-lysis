import pandas as pd
import streamlit as st
import plotly.express as px

from datetime import datetime, timedelta

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()


# =========================
# HELPER FUNCTIONS
# =========================

def format_indian_currency(value):

    if pd.isna(value):
        return "₹0"

    value = float(value)

    if value >= 10000000:
        return f"₹{value/10000000:.2f} Cr"

    elif value >= 100000:
        return f"₹{value/100000:.2f} Lakh"

    elif value >= 1000:
        return f"₹{value/1000:.1f}K"

    return f"₹{value:,.0f}"



# =========================
# HEADER
# =========================


st.markdown(
"""
<div class="home-hero">

<h1>MEDIC-LYSIS</h1>

<p>
AI Powered Hospital Analytics Platform using Python,
Streamlit, MySQL and Machine Learning.
</p>

</div>
""",
unsafe_allow_html=True
)



# =========================
# LOAD DATABASE
# =========================


try:

    engine = get_engine()

    hospital_df = pd.read_sql(
        "SELECT * FROM hospital_records",
        engine
    )

    appointment_df = pd.read_sql(
        "SELECT * FROM appointments",
        engine
    )

    bed_df = pd.read_sql(
        "SELECT * FROM bed_management",
        engine
    )

    medicine_df = pd.read_sql(
        "SELECT * FROM medicine_inventory",
        engine
    )

    ml_df = pd.read_sql(
        "SELECT * FROM ml_predictions",
        engine
    )


except Exception as e:

    st.error(
        f"Database connection failed: {e}"
    )

    st.stop()



if hospital_df.empty:

    st.warning(
        "No hospital records available"
    )

    st.stop()



# =========================
# DATE CLEANING
# =========================


for col in [
    "admission_date",
    "discharge_date"
]:

    if col in hospital_df.columns:

        hospital_df[col] = pd.to_datetime(
            hospital_df[col],
            errors="coerce"
        )



hospital_df["length_of_stay"] = (

    hospital_df["discharge_date"]
    -
    hospital_df["admission_date"]

).dt.days



# =========================
# FILTERS
# =========================


st.sidebar.header(
    "FILTERS"
)


department = st.sidebar.multiselect(

    "Department",

    hospital_df["department"]
    .dropna()
    .unique()

)


admission = st.sidebar.multiselect(

    "Admission Type",

    hospital_df["admission_type"]
    .dropna()
    .unique()

)



filtered_df = hospital_df.copy()



if department:

    filtered_df = filtered_df[
        filtered_df.department.isin(department)
    ]



if admission:

    filtered_df = filtered_df[
        filtered_df.admission_type.isin(admission)
    ]



if filtered_df.empty:

    st.warning(
        "No matching records"
    )

    st.stop()



# =========================
# KPI SECTION
# =========================


# =========================
# KPI SECTION
# =========================

st.header(
    "KPIs"
)


total_patients = (
    filtered_df["patient_id"]
    .nunique()
)


readmitted_patients = (
    filtered_df["readmitted"]
    .sum()
)


average_stay = (
    filtered_df["length_of_stay_days"]
    .mean()
)


previous_admissions = (
    filtered_df["previous_admissions"]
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


departments = (
    filtered_df["department"]
    .nunique()
)


k1,k2,k3,k4 = st.columns(4)


k1.metric(
    "TOTAL PATIENTS",
    f"{total_patients:,}"
)


k2.metric(
    "READMITTED PATIENTS",
    f"{readmitted_patients:,}"
)


k3.metric(
    "AVERAGE STAY",
    f"{average_stay:.1f} days"
)


k4.metric(
    "ACTIVE DOCTORS",
    f"{active_doctors:,}"
)



k5,k6,k7,k8 = st.columns(4)


k5.metric(
    "DEPARTMENTS",
    departments
)


k6.metric(
    "EMERGENCY CASES",
    emergency_cases
)


k7.metric(
    "AVG PREVIOUS ADMISSIONS",
    f"{previous_admissions:.1f}"
)


k8.metric(
    "TOTAL RECORDS",
    len(filtered_df)
)



# =========================
# OPERATIONAL INTELLIGENCE
# =========================

st.header(
    "Operational Intelligence"
)


# Readmission analysis
readmission_rate = (
    filtered_df["readmitted"]
    .mean()
    * 100
)


avg_stay = (
    filtered_df["length_of_stay_days"]
    .mean()
)


high_readmission = (
    filtered_df["readmitted"]
    .sum()
)


o1, o2, o3, o4 = st.columns(4)


o1.metric(
    "Readmission Rate",
    f"{readmission_rate:.1f}%"
)


o2.metric(
    "High Risk Follow-ups",
    f"{high_readmission:,}"
)


o3.metric(
    "Average Hospital Stay",
    f"{avg_stay:.1f} days"
)


o4.metric(
    "Emergency Admissions",
    f"{emergency_cases:,}"
)


# Department admission trend

department_load = (
    filtered_df
    .groupby("department")
    .size()
    .reset_index(
        name="patients"
    )
)


fig = px.bar(
    department_load,
    x="department",
    y="patients",
    title="Department Patient Load",
    color="patients",
    color_continuous_scale="Teal"
)


st.plotly_chart(
    fig,
    use_container_width=True
)




# =========================
# APPOINTMENT ANALYSIS
# =========================


st.header(
"Appointment Analytics"
)


attendance = (

appointment_df.attended.mean()*100

)


noshow = (

appointment_df.no_show.mean()*100

)



x1,x2 = st.columns(2)



x1.metric(
"Attendance",
f"{attendance:.1f}%"
)


x2.metric(
"No Show",
f"{noshow:.1f}%"
)



fig = px.histogram(

appointment_df,

x="appointment_date",

title="Appointment Trend"

)


st.plotly_chart(
fig,
use_container_width=True
)




