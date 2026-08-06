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


# DATABASE CONNECTION

try:
    engine = get_engine()

except Exception as error:
    st.error(
        f"Database connection failed: {error}"
    )
    st.stop()


with engine.connect() as conn:

    database_name = conn.execute(
        text("SELECT DATABASE()")
    ).scalar()


st.info(
    f"Connected Database: {database_name}"
)



# FORM

with st.form(
    "new_patient_form",
    clear_on_submit=True
):

    st.subheader(
        "PATIENT INFORMATION"
    )


    c1, c2, c3, c4 = st.columns(4)


    patient_id = c1.text_input(
        "PATIENT ID",
        placeholder="P10001"
    )


    patient_name = c2.text_input(
        "PATIENT NAME"
    )


    age = c3.number_input(
        "AGE",
        min_value=0,
        max_value=120,
        step=1
    )


    gender = c4.selectbox(
        "GENDER",
        [
            "Male",
            "Female",
            "Other"
        ]
    )


    st.subheader(
        "ADMISSION DETAILS"
    )


    c5, c6, c7 = st.columns(3)


    admission_date = c5.date_input(
        "ADMISSION DATE"
    )


    discharge_date = c6.date_input(
        "DISCHARGE DATE"
    )


    admission_type = c7.selectbox(
        "ADMISSION TYPE",
        [
            "Emergency",
            "Urgent",
            "Routine"
        ]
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
        ]
    )


    doctor_name = c9.text_input(
        "DOCTOR NAME"
    )


    diagnosis = c10.text_input(
        "DIAGNOSIS"
    )



    st.subheader(
        "OPERATIONAL AND FINANCIAL DETAILS"
    )


    c11, c12, c13 = st.columns(3)


    waiting_time = c11.number_input(
        "WAITING TIME",
        min_value=0,
        step=1
    )


    treatment_cost = c12.number_input(
        "TREATMENT COST",
        min_value=0.0,
        step=500.0
    )


    payment_status = c13.selectbox(
        "PAYMENT STATUS",
        [
            "Paid",
            "Pending",
            "Insurance"
        ]
    )


    c14, c15, c16 = st.columns(3)


    bed_number = c14.text_input(
        "BED NUMBER"
    )


    patient_status = c15.selectbox(
        "PATIENT STATUS",
        [
            "Admitted",
            "Discharged",
            "Under Observation"
        ]
    )


    outcome = c16.selectbox(
        "PATIENT OUTCOME",
        [
            "Recovered",
            "Referred",
            "Readmitted",
            "Under Observation"
        ]
    )


    satisfaction_score = st.slider(
        "SATISFACTION SCORE",
        1.0,
        5.0,
        4.0,
        0.1
    )


    confirmation = st.checkbox(
        "I HAVE REVIEWED THE INFORMATION."
    )


    submit = st.form_submit_button(
        "SAVE",
        type="primary",
        use_container_width=True
    )



# INSERT DATA

if submit:


    if not patient_id.strip():

        st.error(
            "Patient ID required"
        )
        st.stop()



    if not patient_name.strip():

        st.error(
            "Patient name is required"
        )
        st.stop()



    if not doctor_name.strip():

        st.error(
            "Doctor name is required"
        )
        st.stop()



    if not diagnosis.strip():

        st.error(
            "Diagnosis is required"
        )
        st.stop()



    if not confirmation:

        st.warning(
            "Please confirm the information."
        )
        st.stop()



    try:


        insert_query = text(
    """
    INSERT INTO hospital_records
    (
        patient_id,
        department,
        doctor_name,
        admission_type,
        admission_date,
        discharge_date,
        previous_admissions,
        readmitted,
        length_of_stay_days
    )

    VALUES
    (
        :patient_id,
        :department,
        :doctor_name,
        :admission_type,
        :admission_date,
        :discharge_date,
        :previous_admissions,
        :readmitted,
        :length_of_stay_days
    )
    """
)



        record = {
    "patient_id": patient_id.strip().upper(),

    "department": department,

    "doctor_name": doctor_name.strip().title(),

    "admission_type": admission_type,

    "admission_date": admission_date,

    "discharge_date": discharge_date,

    "previous_admissions": 0,

    "readmitted": 0,

    "length_of_stay_days":
        (discharge_date - admission_date).days
}


        with engine.begin() as connection:

            st.write("STARTING INSERT")

            result = connection.execute(
                insert_query,
                record )

            st.write(
                "INSERT FINISHED",
                result.rowcount  )



        st.success(
            "INSERT QUERY EXECUTED"
        )


        st.write(
            "Rows affected:",
            result.rowcount
        )



        # CHECK TOTAL COUNT

        with engine.connect() as connection:

            total = connection.execute(
                text(
                    "SELECT COUNT(*) FROM hospital_records"
                )
            ).scalar()



        st.write(
            "TOTAL HOSPITAL RECORDS:",
            total
        )



        # SHOW INSERTED RECORD

        check = pd.read_sql(
            text(
                """
                SELECT *
                FROM hospital_records
                WHERE patient_id = :patient_id
                """
            ),
            engine,
            params={
                "patient_id":
                patient_id.strip().upper()
            }
        )



        st.subheader(
            "INSERTED RECORD"
        )

        st.dataframe(
            check
        )



        # SHOW LATEST DATA

        with engine.connect() as connection:

            latest = connection.execute(
                text(
                    """
                    SELECT *
                    FROM hospital_records
                    ORDER BY patient_id DESC
                    LIMIT 5
                    """
                )
            )

            latest_rows = latest.fetchall()



        st.subheader(
            "LATEST 5 RECORDS"
        )


        st.dataframe(
            pd.DataFrame(
                latest_rows,
                columns=latest.keys()
            )
        )



    except Exception as error:

        st.error(
            f"Record could not be saved: {error}"
        )