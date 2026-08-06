import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import pandas as pd
import joblib
import streamlit as st

from utils.database import get_engine
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis | Readmission",
    layout="wide"
)


apply_styles()



# ---------------------------------------------------------
# LOAD MODEL
# ---------------------------------------------------------

MODEL_PATH = (
    PROJECT_ROOT
    /
    "models"
    /
    "readmission_model.pkl"
)


ENCODER_PATH = (
    PROJECT_ROOT
    /
    "models"
    /
    "readmission_encoders.pkl"
)


try:

    model = joblib.load(
        MODEL_PATH
    )

    encoders = joblib.load(
        ENCODER_PATH
    )

except Exception as e:

    st.error(
        f"AI model not found. Train model first: {e}"
    )

    st.stop()



# ---------------------------------------------------------
# LOAD PATIENT DATA
# ---------------------------------------------------------

try:

    df = pd.read_sql(
        "SELECT * FROM hospital_records;",
        get_engine()
    )


except Exception as e:

    st.error(
        f"Database error: {e}"
    )

    st.stop()



st.title(
    "READMISSION PREDICTION"
)

st.caption(
    "Machine Learning model predicting probability of patient readmission."
)



# ---------------------------------------------------------
# PATIENT SELECTION
# ---------------------------------------------------------

patient_id = st.selectbox(

    "SELECT PATIENT",

    df["patient_id"].unique()

)



patient = df[
    df["patient_id"] == patient_id
].iloc[0]



st.subheader(
    "Patient Details"
)


c1,c2,c3,c4 = st.columns(4)


c1.metric(
    "Department",
    patient["department"]
)


c2.metric(
    "Admission Type",
    patient["admission_type"]
)


c3.metric(
    "Previous Admissions",
    patient["previous_admissions"]
)


c4.metric(
    "Length of Stay",
    f"{patient['length_of_stay_days']} days"
)



# ---------------------------------------------------------
# PREPARE MODEL INPUT
# ---------------------------------------------------------

input_df = pd.DataFrame({

    "department":[
        patient["department"]
    ],

    "admission_type":[
        patient["admission_type"]
    ],

    "previous_admissions":[
        patient["previous_admissions"]
    ],

    "length_of_stay_days":[
        patient["length_of_stay_days"]
    ]

})



for col, encoder in encoders.items():

    input_df[col] = encoder.transform(
        input_df[col].astype(str)
    )



# ---------------------------------------------------------
# PREDICTION
# ---------------------------------------------------------

probability = model.predict_proba(
    input_df
)[0][1]



risk = probability * 100



st.subheader(
    "Prediction Result"
)



if risk >= 70:

    st.error(
        f"HIGH READMISSION RISK: {risk:.1f}%"
    )


elif risk >= 40:

    st.warning(
        f"MODERATE READMISSION RISK: {risk:.1f}%"
    )


else:

    st.success(
        f"LOW READMISSION RISK: {risk:.1f}%"
    )



# ---------------------------------------------------------
# RISK VISUALIZATION
# ---------------------------------------------------------

risk_df = pd.DataFrame({

    "Category":[
        "Readmission Risk"
    ],

    "Probability":[
        risk
    ]

})


st.progress(
    int(risk)
)


st.dataframe(
    input_df,
    use_container_width=True
)


st.success(
    "Prediction generated from trained Random Forest model."
)