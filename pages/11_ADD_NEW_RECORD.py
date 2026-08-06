import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st
from sqlalchemy import text

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis | Add New Record",
    layout="wide",
)

apply_styles()

st.title("ADD NEW PATIENT RECORD")
st.caption(
    "Enter one patient record and save it directly to MySQL."
)

try:
    engine = get_engine()
except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()

with st.form(
    "new_patient_form",
    clear_on_submit=True,
):
    st.subheader("PATIENT INFORMATION")

    c1, c2, c3, c4 = st.columns(4)

    patient_id = c1.text_input(
    "PATIENT ID",
    placeholder="P-10001"
)
    patient_name = c2.text_input("PATIENT NAME")

    age = c3.number_input(
        "AGE",
        min_value=0,
        max_value=120,
        step=1,
    )

    gender = c4.selectbox(
        "GENDER",
        ["Male", "Female", "Other"],
    )

    st.subheader("ADMISSION DETAILS")

    c5, c6, c7 = st.columns(3)

    admission_date = c5.date_input("ADMISSION DATE")
    discharge_date = c6.date_input("DISCHARGE DATE")

    admission_type = c7.selectbox(
        "ADMISSION TYPE",
        ["Emergency", "Urgent", "Routine"],
    )

    c8, c9, c10 = st.columns(3)

    department = c8.selectbox(
        "DEPARTMENT",
        [
            "Cardiology",
            "Emergency",
            "Orthopaedics",
            "Neurology",
            "General Medicine",
            "Pediatrics",
            "Oncology",
        ],
    )

    doctor_name = c9.text_input("DOCTOR NAME")
    diagnosis = c10.text_input("DIAGNOSIS")

    st.subheader("OPERATIONAL AND FINANCIAL DETAILS")

    c11, c12, c13 = st.columns(3)

    waiting_time = c11.number_input(
        "WAITING TIME IN MINUTES",
        min_value=0,
        step=1,
    )

    treatment_cost = c12.number_input(
        "TREATMENT COST IN ₹",
        min_value=0.0,
        step=500.0,
    )

    payment_status = c13.selectbox(
        "PAYMENT STATUS",
        ["Paid", "Pending", "Insurance"],
    )

    c14, c15, c16 = st.columns(3)

    bed_number = c14.text_input("BED NUMBER")

    patient_status = c15.selectbox(
        "PATIENT STATUS",
        [
            "Admitted",
            "Discharged",
            "Under Observation",
        ],
    )

    outcome = c16.selectbox(
        "PATIENT OUTCOME",
        [
            "Recovered",
            "Referred",
            "Readmitted",
            "Under Observation",
        ],
    )

    satisfaction_score = st.slider(
        "SATISFACTION SCORE",
        min_value=1.0,
        max_value=5.0,
        value=4.0,
        step=0.1,
    )

    confirmation = st.checkbox(
        "I HAVE REVIEWED THE INFORMATION."
    )

    submit = st.form_submit_button(
        "SAVE",
        type="primary",
        use_container_width=True,
    )

if submit:
    if not patient_name.strip():
        st.error("Patient name is required.")
        st.stop()

    if not doctor_name.strip():
        st.error("Doctor name is required.")
        st.stop()

    if not diagnosis.strip():
        st.error("Diagnosis is required.")
        st.stop()

    if discharge_date < admission_date:
        st.error(
            "Discharge date cannot be before admission date."
        )
        st.stop()

    if not confirmation:
        st.warning(
            "Please confirm that you reviewed the information."
        )
        st.stop()

    try:
        duplicate_query = text(
            """
            SELECT COUNT(*)
            FROM hospital_records
            WHERE patient_id = :patient_id
            """
        )

        with engine.begin() as connection:
            duplicate_count = connection.execute(
                duplicate_query,
                {"patient_id": patient_id.strip().upper()},
            ).scalar_one()

        if duplicate_count > 0:
            st.error(
                "This patient ID already exists in MySQL. "
                "Use a different patient ID."
            )
            st.stop()

        insert_query = text(
            """
            INSERT INTO hospital_records (
                patient_id,
                patient_name,
                age,
                gender,
                admission_date,
                discharge_date,
                department,
                doctor_name,
                diagnosis,
                admission_type,
                waiting_time_minutes,
                treatment_cost,
                payment_status,
                bed_number,
                patient_status,
                outcome,
                satisfaction_score
            )
            VALUES (
                :patient_id,
                :patient_name,
                :age,
                :gender,
                :admission_date,
                :discharge_date,
                :department,
                :doctor_name,
                :diagnosis,
                :admission_type,
                :waiting_time_minutes,
                :treatment_cost,
                :payment_status,
                :bed_number,
                :patient_status,
                :outcome,
                :satisfaction_score
            )
            """
        )

        record = {
            "patient_id": patient_id.strip().upper(),
            "patient_name": patient_name.strip().title(),
            "age": int(age),
            "gender": gender,
            "admission_date": admission_date,
            "discharge_date": discharge_date,
            "department": department,
            "doctor_name": doctor_name.strip().title(),
            "diagnosis": diagnosis.strip().title(),
            "admission_type": admission_type,
            "waiting_time_minutes": int(waiting_time),
            "treatment_cost": float(treatment_cost),
            "payment_status": payment_status,
            "bed_number": bed_number.strip(),
            "patient_status": patient_status,
            "outcome": outcome,
            "satisfaction_score": float(
                satisfaction_score
            ),
        }

        with engine.begin() as connection:
            result = connection.execute(
                insert_query,
                record
            )

        st.write("Rows inserted:", result.rowcount)

        check = pd.read_sql(
            text("""
                SELECT *
                FROM hospital_records
                WHERE patient_id = :patient_id
            """),
            engine,
            params={"patient_id": patient_id.strip().upper()}
        )

        st.write("Inserted Record")
        st.dataframe(check)

        st.success(
            f"Patient {patient_name.strip().title()} "
            f"was saved successfully with ID {int(patient_id)}."
        )

        st.cache_data.clear()
        st.rerun()

    except Exception as error:
        st.error(
            f"The record could not be saved: {error}"
        )