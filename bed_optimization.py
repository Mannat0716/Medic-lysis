import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

from utils.database import get_engine
from utils.styles import apply_styles


BED_MODEL_PATH = PROJECT_ROOT / "models" / "bed_model.pkl"
BED_ENCODERS_PATH = PROJECT_ROOT / "models" / "bed_encoders.pkl"


@st.cache_resource
def load_bed_model():
    model = joblib.load(BED_MODEL_PATH)
    encoders = joblib.load(BED_ENCODERS_PATH)
    return model, encoders


# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="Medic-Lysis | Bed Intelligence",
    layout="wide"
)


apply_styles()



# ---------------------------------------------------
# HEADER
# ---------------------------------------------------

st.title("BED MANAGEMENT INTELLIGENCE")

st.caption(
    "Dynamic hospital capacity monitoring, occupancy analysis and bed availability prediction"
)



# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------

try:

    engine = get_engine()

    bed_df = pd.read_sql(
        "SELECT * FROM bed_management",
        engine
    )


except Exception as e:

    st.error(
        f"Database connection failed: {e}"
    )

    st.stop()



if bed_df.empty:

    st.warning(
        "No bed management records found."
    )

    st.stop()



# ---------------------------------------------------
# DATA PREPARATION
# ---------------------------------------------------


required_columns = [
    "department",
    "total_beds",
    "occupied_beds"
]


missing = [
    col for col in required_columns
    if col not in bed_df.columns
]


if missing:

    st.error(
        f"Missing columns: {missing}"
    )

    st.stop()



bed_df["available_beds"] = (

    bed_df["total_beds"]
    -
    bed_df["occupied_beds"]

)



bed_df["occupancy_rate"] = (

    bed_df["occupied_beds"]
    /
    bed_df["total_beds"]

) * 100



# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

st.sidebar.header(
    "BED FILTERS"
)



department_filter = st.sidebar.multiselect(

    "Department",

    sorted(
        bed_df["department"]
        .dropna()
        .unique()
    )

)



filtered_df = bed_df.copy()



if department_filter:

    filtered_df = filtered_df[
        filtered_df["department"]
        .isin(department_filter)
    ]



# ---------------------------------------------------
# KPI SECTION
# ---------------------------------------------------

st.markdown(
"## HOSPITAL CAPACITY OVERVIEW"
)



total_beds = filtered_df[
    "total_beds"
].sum()



occupied_beds = filtered_df[
    "occupied_beds"
].sum()



available_beds = filtered_df[
    "available_beds"
].sum()



occupancy = (

    occupied_beds /
    total_beds

) * 100



critical_departments = (

    filtered_df[
        filtered_df["occupancy_rate"] >= 85
    ]

)



k1,k2,k3,k4,k5 = st.columns(5)



k1.metric(
    "TOTAL BEDS",
    f"{int(total_beds):,}"
)



k2.metric(
    "OCCUPIED BEDS",
    f"{int(occupied_beds):,}"
)



k3.metric(
    "AVAILABLE BEDS",
    f"{int(available_beds):,}"
)



k4.metric(
    "OCCUPANCY RATE",
    f"{occupancy:.1f}%"
)



k5.metric(
    "HIGH LOAD DEPARTMENTS",
    len(critical_departments)
)



# ---------------------------------------------------
# ALERT SYSTEM
# ---------------------------------------------------

st.markdown(
"## CAPACITY ALERT SYSTEM"
)



alert1,alert2 = st.columns(2)



with alert1:

    if occupancy >= 85:

        st.error(
            "CRITICAL: Hospital occupancy above 85%"
        )

    elif occupancy >=70:

        st.warning(
            "WARNING: Hospital occupancy increasing"
        )

    else:

        st.success(
            "Capacity level is healthy"
        )



with alert2:


    if len(critical_departments)>0:

        st.warning(
            f"{len(critical_departments)} departments have bed pressure"
        )

    else:

        st.success(
            "No department overload detected"
        )



# ---------------------------------------------------
# VISUAL ANALYSIS
# ---------------------------------------------------

st.markdown(
"## BED OCCUPANCY ANALYTICS"
)



chart1,chart2 = st.columns(2)



with chart1:


    fig = px.bar(

        filtered_df,

        x="department",

        y=[
            "occupied_beds",
            "available_beds"
        ],

        title="Occupied vs Available Beds",

        barmode="stack"

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )



with chart2:


    fig = px.pie(

        values=[
            occupied_beds,
            available_beds
        ],

        names=[
            "Occupied",
            "Available"
        ],

        hole=0.55,

        title="Overall Bed Utilization"

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )



# ---------------------------------------------------
# DEPARTMENT HEATMAP
# ---------------------------------------------------

st.markdown(
"## DEPARTMENT PRESSURE MAP"
)



heatmap = px.density_heatmap(

    filtered_df,

    x="department",

    y="occupancy_rate",

    nbinsy=10,

    title="Occupancy Pressure by Department"

)



st.plotly_chart(
    heatmap,
    use_container_width=True
)



# ---------------------------------------------------
# PREDICTIVE BED ALERT
# ---------------------------------------------------

st.markdown(
"## AI CAPACITY PREDICTION"
)


prediction_df = filtered_df.copy()


prediction_df["status"] = prediction_df[
    "occupancy_rate"
].apply(

    lambda x:

    "Critical"

    if x >=85

    else

    "Moderate"

    if x >=70

    else

    "Normal"

)


# ---------------------------------------------------
# ML-BASED FORECAST (trained via train_bed.py)
# ---------------------------------------------------

st.markdown("### Forecast Bed Risk for a Future Date")

try:
    bed_model, bed_encoders = load_bed_model()
    model_available = True
except Exception:
    bed_model, bed_encoders = None, None
    model_available = False

if not model_available:
    st.info(
        "No trained bed-risk model found yet. Run `python train_bed.py` "
        "to enable forecasting (this is separate from the historical "
        "chart above, which always works)."
    )
else:
    f1, f2, f3 = st.columns(3)

    with f1:
        forecast_department = st.selectbox(
            "Department",
            sorted(bed_df["department"].dropna().unique()),
            key="bed_forecast_department",
        )

    with f2:
        forecast_total_beds = st.number_input(
            "Total Beds",
            min_value=1,
            value=int(
                bed_df.loc[
                    bed_df["department"] == forecast_department, "total_beds"
                ].median()
            ),
        )

    with f3:
        forecast_date = st.date_input("Date to forecast")

    if forecast_department not in bed_encoders["department"].classes_:
        st.warning(
            f"'{forecast_department}' was not seen during training. "
            "Retrain the model after new departments are added."
        )
    else:
        input_df = pd.DataFrame({
            "department": [forecast_department],
            "total_beds": [forecast_total_beds],
            "month": [forecast_date.month],
            "day_of_week": [forecast_date.weekday()],
        })

        input_df["department"] = bed_encoders["department"].transform(
            input_df["department"].astype(str)
        )

        predicted_status = bed_model.predict(input_df)[0]
        probabilities = dict(
            zip(bed_model.classes_, bed_model.predict_proba(input_df)[0])
        )

        if predicted_status == "Critical":
            st.error(f"PREDICTED: {predicted_status} bed pressure")
        elif predicted_status == "Moderate":
            st.warning(f"PREDICTED: {predicted_status} bed pressure")
        else:
            st.success(f"PREDICTED: {predicted_status} bed pressure")

        st.caption(
            "Confidence: "
            + ", ".join(f"{k} {v * 100:.1f}%" for k, v in probabilities.items())
        )



prediction_chart = px.scatter(

    prediction_df,

    x="department",

    y="occupancy_rate",

    size="total_beds",

    color="status",

    title="Department Bed Risk Prediction",

    hover_data=[
        "available_beds",
        "occupied_beds"
    ]

)



st.plotly_chart(

    prediction_chart,

    use_container_width=True

)



# ---------------------------------------------------
# DATA TABLE
# ---------------------------------------------------

st.markdown(
"## BED STATUS TABLE"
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

    "DOWNLOAD BED REPORT",

    csv,

    file_name="bed_management_report.csv",

    mime="text/csv",

    use_container_width=True

)



st.success(
"Bed Management Intelligence Loaded Successfully"
)