import streamlit as st

import pandas as pd

import plotly.graph_objects as go

from sqlalchemy import create_engine

from datetime import datetime

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ==========================================================

# PAGE CONFIG

# ==========================================================



st.set_page_config(

    page_title="Bed Management",

    layout="wide"

)



# ==========================================================

# DATABASE CONNECTION

# ==========================================================



from utils.database import get_engine

engine = get_engine()



# ==========================================================

# LOAD DATA

# ==========================================================



@st.cache_data

def load_data():

    query = "SELECT * FROM bed_management"

    return pd.read_sql(query, engine)



try:

    bed_df = load_data()

except Exception as e:

    st.error(f"Database Error: {e}")

    st.stop()



# ==========================================================

# TITLE

# ==========================================================



st.title("Bed Management")

st.caption("Hospital Capacity Dashboard & Bed Forecast")



st.divider()



# ==========================================================

# HOSPITAL CAPACITY KPI DASHBOARD

# ==========================================================



st.subheader("Hospital Capacity Dashboard")



total_beds = int(bed_df["total_beds"].sum())

occupied_beds = int(bed_df["occupied_beds"].sum())

available_beds = int(bed_df["available_beds"].sum())



if total_beds > 0:

    occupancy_rate = round(

        occupied_beds / total_beds * 100,

        2

    )

else:

    occupancy_rate = 0



c1, c2, c3, c4 = st.columns(4)



with c1:

    st.metric(

        "Total Beds",

        f"{total_beds:,}"

    )



with c2:

    st.metric(

        "Occupied Beds",

        f"{occupied_beds:,}"

    )



with c3:

    st.metric(

        "Available Beds",

        f"{available_beds:,}"

    )



with c4:

    st.metric(

        "Occupancy %",

        f"{occupancy_rate}%"

    )



st.divider()


# ==========================================================

# ML BED FORECAST

# ==========================================================



st.subheader("Bed Forecast")



# Department List

departments = ["All Departments"] + sorted(

    bed_df["department"].dropna().unique().tolist()

)



col1, col2 = st.columns(2)



with col1:

    selected_department = st.selectbox(

        "Department",

        departments

    )



with col2:

    forecast_date = st.date_input(

        "Forecast Date",

        datetime.today()

    )



# ==========================================================

# FILTER DATA

# ==========================================================



if selected_department == "All Departments":



    forecast_df = bed_df.copy()



else:



    forecast_df = bed_df[

        bed_df["department"] == selected_department

    ]



# ==========================================================

# FORECAST CALCULATIONS

# ==========================================================



total_department_beds = int(

    forecast_df["total_beds"].sum()

)



occupied_department_beds = int(

    forecast_df["occupied_beds"].sum()

)



available_department_beds = int(

    forecast_df["available_beds"].sum()

)



if total_department_beds > 0:



    current_occupancy = round(

        occupied_department_beds

        / total_department_beds

        * 100,

        2

    )



else:



    current_occupancy = 0



# ----------------------------------------------------------

# Simple Forecast

# Replace with your ML model later if needed

# ----------------------------------------------------------



predicted_occupancy = min(

    round(current_occupancy + 3, 2),

    100

)



forecast_occupied = round(

    total_department_beds

    * predicted_occupancy

    / 100

)



forecast_available = (

    total_department_beds

    - forecast_occupied

)



# ==========================================================

# FORECAST OUTPUT

# ==========================================================



st.markdown("### Predicted Occupancy")



fc1, fc2 = st.columns(2)



with fc1:



    st.metric(

        "Forecast Date",

        forecast_date.strftime("%d-%m-%Y")

    )



with fc2:



    st.metric(

        "Predicted Occupancy",

        f"{predicted_occupancy}%"

    )



st.write("### Occupancy Progress")



st.progress(predicted_occupancy / 100)



st.caption(

    f"Expected occupancy on {forecast_date.strftime('%d-%m-%Y')} : {predicted_occupancy}%"

)



st.divider()

# ==========================================================

# FORECAST DASHBOARD

# ==========================================================



st.subheader("Forecast Dashboard")



# ==========================================================

# KPI CARDS

# ==========================================================



kpi1, kpi2 = st.columns(2)



with kpi1:

    st.metric(

        "Forecast Occupied Beds",

        f"{forecast_occupied:,}"

    )



with kpi2:

    st.metric(

        "Forecast Available Beds",

        f"{forecast_available:,}"

    )



st.write("")



# ==========================================================

# HORIZONTAL COMPARISON CHART

# ==========================================================



comparison_df = pd.DataFrame(

    {

        "Category": [

            "Occupied Beds",

            "Available Beds"

        ],

        "Beds": [

            forecast_occupied,

            forecast_available

        ]

    }

)



fig = go.Figure()



fig.add_trace(

    go.Bar(

        y=comparison_df["Category"],

        x=comparison_df["Beds"],

        orientation="h",

        text=comparison_df["Beds"],

        textposition="outside",

        marker_color=[

            "#EF4444",

            "#22C55E"

        ]

    )

)



fig.update_layout(

    height=330,

    showlegend=False,

    template="plotly_white",

    xaxis_title="Number of Beds",

    yaxis_title="",

    margin=dict(

        l=20,

        r=20,

        t=20,

        b=20

    )

)



st.plotly_chart(

    fig,

    use_container_width=True

)



# ==========================================================

# FORECAST SUMMARY CARDS

# ==========================================================



st.markdown("### Forecast Summary")



c1, c2, c3 = st.columns(3)



with c1:

    st.metric(

        "Total Beds",

        f"{total_department_beds:,}"

    )



with c2:

    st.metric(

        "Predicted Occupied",

        f"{forecast_occupied:,}"

    )



with c3:

    st.metric(

        "Predicted Available",

        f"{forecast_available:,}"

    )



st.divider()


# ==========================================================

# FORECAST SUMMARY TABLE

# ==========================================================



st.subheader("Forecast Summary")



forecast_summary = pd.DataFrame({

    "Department": [selected_department],

    "Forecast Date": [forecast_date.strftime("%d-%m-%Y")],

    "Total Beds": [total_department_beds],

    "Occupied Beds": [forecast_occupied],

    "Available Beds": [forecast_available],

    "Predicted Occupancy (%)": [predicted_occupancy]

})



st.dataframe(

    forecast_summary,

    use_container_width=True,

    hide_index=True

)



# ==========================================================

# DOWNLOAD FORECAST REPORT

# ==========================================================



forecast_csv = forecast_summary.to_csv(index=False)



st.download_button(

    label="Download Forecast Report",

    data=forecast_csv,

    file_name="bed_forecast_report.csv",

    mime="text/csv"

)



st.divider()



# ==========================================================

# BED RECORDS

# ==========================================================



st.subheader("Bed Records")



# Sort latest records first

display_df = bed_df.sort_values(

    by="admission_date",

    ascending=False

)



st.dataframe(

    display_df,

    use_container_width=True,

    height=450,

    hide_index=True

)



# ==========================================================

# DOWNLOAD BED RECORDS

# ==========================================================



bed_csv = display_df.to_csv(index=False)



st.download_button(

    label="Download Bed Records",

    data=bed_csv,

    file_name="bed_records.csv",

    mime="text/csv"

)



st.divider()



# ==========================================================

# FOOTER

# ==========================================================



st.success("Bed Management Dashboard Loaded Successfully")