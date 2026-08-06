import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import pandas as pd
import plotly.express as px
import streamlit as st

from datetime import datetime, timedelta

from utils.database import get_engine
from utils.styles import apply_styles


# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="Medic-Lysis | Medicine Intelligence",
    layout="wide",
)


apply_styles()


# ---------------------------------------------------
# HEADER
# ---------------------------------------------------

st.title("MEDICINE CENTER")

st.caption(
    "Medicine inventory monitoring, expiry prediction and stock optimization"
)



# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------

try:

    engine = get_engine()

    medicine_df = pd.read_sql(
        "SELECT * FROM medicine_inventory",
        engine
    )


except Exception as e:

    st.error(
        f"Database connection failed: {e}"
    )

    st.stop()



if medicine_df.empty:

    st.warning(
        "No medicine inventory records found."
    )

    st.stop()



# ---------------------------------------------------
# DATA CLEANING
# ---------------------------------------------------

if "expiry_date" in medicine_df.columns:

    medicine_df["expiry_date"] = pd.to_datetime(
        medicine_df["expiry_date"],
        errors="coerce"
    )


# ---------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------

st.sidebar.header(
    "MEDICINE FILTERS"
)



if "medicine_category" in medicine_df.columns:

    category_filter = st.sidebar.multiselect(
        "Medicine Category",
        sorted(
            medicine_df["medicine_category"]
            .dropna()
            .unique()
        )
    )

else:

    category_filter = []



search_medicine = st.sidebar.text_input(
    "Search Medicine"
)



# ---------------------------------------------------
# FILTER DATA
# ---------------------------------------------------

filtered_df = medicine_df.copy()



if category_filter:

    filtered_df = filtered_df[
        filtered_df["medicine_category"]
        .isin(category_filter)
    ]



if search_medicine:

    filtered_df = filtered_df[
        filtered_df.astype(str)
        .apply(
            lambda row:
            row.str.contains(
                search_medicine,
                case=False
            )
            .any(),
            axis=1
        )
    ]



if filtered_df.empty:

    st.warning(
        "No medicines match your filters."
    )

    st.stop()



# ---------------------------------------------------
# STOCK CALCULATIONS
# ---------------------------------------------------

total_medicines = len(filtered_df)



low_stock = filtered_df[
    filtered_df["remaining_stock"]
    <
    filtered_df["minimum_stock"]
]



expiry_window = datetime.now() + timedelta(days=90)



expiring_medicines = filtered_df[
    filtered_df["expiry_date"]
    <= expiry_window
]



expired_medicines = filtered_df[
    filtered_df["expiry_date"]
    < datetime.now()
]



total_stock = filtered_df[
    "remaining_stock"
].sum()



# ---------------------------------------------------
# KPI DASHBOARD
# ---------------------------------------------------

st.markdown(
"## INVENTORY OVERVIEW"
)



k1,k2,k3,k4,k5 = st.columns(5)



k1.metric(
    "TOTAL MEDICINES",
    f"{total_medicines:,}"
)


k2.metric(
    "TOTAL STOCK",
    f"{total_stock:,}"
)


k3.metric(
    "LOW STOCK ALERT",
    f"{len(low_stock):,}"
)


k4.metric(
    "EXPIRING < 90 DAYS",
    f"{len(expiring_medicines):,}"
)


k5.metric(
    "EXPIRED ITEMS",
    f"{len(expired_medicines):,}"
)



# ---------------------------------------------------
# ALERT SECTION
# ---------------------------------------------------

st.markdown(
"## SMART INVENTORY ALERTS"
)



alert1,alert2,alert3 = st.columns(3)



with alert1:

    if len(low_stock)>0:

        st.error(
            f"{len(low_stock)} medicines below minimum stock"
        )

    else:

        st.success(
            "Stock level healthy"
        )



with alert2:

    if len(expiring_medicines)>0:

        st.warning(
            f"{len(expiring_medicines)} medicines expiring soon"
        )

    else:

        st.success(
            "No expiry risk detected"
        )



with alert3:

    if len(expired_medicines)>0:

        st.error(
            f"{len(expired_medicines)} expired medicines"
        )

    else:

        st.success(
            "No expired medicines"
        )



# ---------------------------------------------------
# VISUAL ANALYTICS
# ---------------------------------------------------

st.markdown(
"## INVENTORY ANALYTICS"
)



chart1, chart2 = st.columns(2)



with chart1:


    category_stock = (

        filtered_df
        .groupby(
            "medicine_category",
            as_index=False
        )
        ["remaining_stock"]
        .sum()

    )


    fig = px.bar(

        category_stock,

        x="medicine_category",

        y="remaining_stock",

        title="Stock Distribution by Category",

        text="remaining_stock"

    )


    fig.update_traces(
        textposition="outside"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )



with chart2:


    stock_status = pd.DataFrame({

        "Status":[
            "Healthy",
            "Low Stock",
            "Expired"
        ],

        "Count":[

            len(filtered_df)-len(low_stock),

            len(low_stock),

            len(expired_medicines)

        ]

    })



    fig = px.pie(

        stock_status,

        names="Status",

        values="Count",

        hole=0.55,

        title="Inventory Risk Distribution"

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )



# ---------------------------------------------------
# EXPIRY ANALYSIS
# ---------------------------------------------------

st.markdown(
"## EXPIRY RISK MONITORING"
)



expiry_chart = (

    filtered_df
    .dropna(
        subset=["expiry_date"]
    )
    .sort_values(
        "expiry_date"
    )

)



fig = px.scatter(

    expiry_chart,

    x="expiry_date",

    y="remaining_stock",

    size="remaining_stock",

    color="medicine_category",

    title="Medicine Expiry Timeline",

    hover_data=[
        "medicine_name"
    ]

)



st.plotly_chart(
    fig,
    use_container_width=True
)



# ---------------------------------------------------
# ALERT TABLES
# ---------------------------------------------------

st.markdown(
"## CRITICAL MEDICINE LIST"
)



tab1,tab2 = st.tabs(
[
"LOW STOCK",
"EXPIRING MEDICINES"
]
)



with tab1:

    st.dataframe(

        low_stock,

        use_container_width=True,

        hide_index=True

    )



with tab2:

    st.dataframe(

        expiring_medicines,

        use_container_width=True,

        hide_index=True

    )



# ---------------------------------------------------
# DOWNLOAD REPORT
# ---------------------------------------------------

csv = filtered_df.to_csv(
    index=False
)



st.download_button(

    "DOWNLOAD INVENTORY REPORT",

    csv,

    file_name="medicine_inventory_report.csv",

    mime="text/csv",

    use_container_width=True

)



st.success(
"Medicine Intelligence Dashboard Loaded Successfully"
)