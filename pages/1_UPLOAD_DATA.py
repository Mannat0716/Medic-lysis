import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from utils.database import get_engine
from utils.processing import REQUIRED_COLUMNS, clean_hospital_data
from utils.styles import apply_styles


st.set_page_config(
    page_title="Medic-Lysis | Upload Data",
    layout="wide",
)

apply_styles()

# Extra styling only for this page
st.markdown(
    """
    <style>
    .upload-hero {
        padding: 24px 26px;
        border: 1px solid #cfe2e6;
        border-radius: 18px;
        background:
            radial-gradient(circle at top right, rgba(20,140,145,.18), transparent 35%),
            linear-gradient(135deg, rgba(255,255,255,.95), rgba(231,246,247,.92));
        margin-bottom: 18px;
    }
    .upload-hero h1 {
        margin: 0 0 8px 0;
        font-size: 2.25rem;
    }
    .upload-hero p {
        margin: 0;
        color: #58717b;
        font-size: 1rem;
    }
    .status-card {
        background: rgba(255,255,255,.90);
        border: 1px solid #d6e6e9;
        border-radius: 14px;
        padding: 16px 18px;
        min-height: 112px;
    }
    .status-label {
        color: #607780;
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: .06em;
    }
    .status-value {
        color: #173544;
        font-size: 1.65rem;
        font-weight: 800;
        margin-top: 8px;
    }
    .status-subtitle {
        color: #688089;
        font-size: .82rem;
        margin-top: 4px;
    }
    .step-card {
        border: 1px solid #d6e6e9;
        border-radius: 14px;
        padding: 14px 16px;
        background: rgba(255,255,255,.72);
        height: 100%;
    }
    .step-number {
        display: inline-flex;
        width: 27px;
        height: 27px;
        border-radius: 50%;
        align-items: center;
        justify-content: center;
        background: #148c91;
        color: white;
        font-weight: 800;
        margin-right: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="upload-hero">
        <h1>UPLOAD DATA</h1>
        <p>
            Import hospital records, inspect quality instantly,
            clean invalid values, and append approved records to MySQL.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

step1, step2, step3 = st.columns(3)
with step1:
    st.markdown(
        '<div class="step-card"><span class="step-number">1</span>'
        '<b>Select file</b><br><small>CSV or Excel format</small></div>',
        unsafe_allow_html=True,
    )
with step2:
    st.markdown(
        '<div class="step-card"><span class="step-number">2</span>'
        '<b>Review quality</b><br><small>Preview issues and structure</small></div>',
        unsafe_allow_html=True,
    )
with step3:
    st.markdown(
        '<div class="step-card"><span class="step-number">3</span>'
        '<b>Validate and save</b><br><small>Append clean records to MySQL</small></div>',
        unsafe_allow_html=True,
    )

st.write("")

uploaded_file = st.file_uploader(
    "DRAG AND DROP A HOSPITAL DATA FILE",
    type=["csv", "xlsx"],
    help="Supported formats: CSV and XLSX.",
)

if uploaded_file is None:
    st.info(
        "Choose a CSV or Excel file to activate the live data-quality dashboard."
    )

    with st.expander("VIEW REQUIRED COLUMN NAMES"):
        st.code("\n".join(REQUIRED_COLUMNS), language="text")

    st.stop()

# Reset stale cleaned data when a different file is selected.
file_signature = (
    uploaded_file.name,
    uploaded_file.size,
)

if st.session_state.get("upload_file_signature") != file_signature:
    st.session_state["upload_file_signature"] = file_signature
    st.session_state.pop("cleaned_upload", None)
    st.session_state.pop("cleaning_messages", None)

try:
    if uploaded_file.name.lower().endswith(".csv"):
        raw_df = pd.read_csv(uploaded_file)
    else:
        raw_df = pd.read_excel(uploaded_file)
except Exception as error:
    st.error(f"Could not read the selected file: {error}")
    st.stop()

normalized_columns = [
    str(column).strip().lower()
    for column in raw_df.columns
]

missing_required = [
    column
    for column in REQUIRED_COLUMNS
    if column not in normalized_columns
]

extra_columns = [
    column
    for column in normalized_columns
    if column not in REQUIRED_COLUMNS
]

total_missing = int(raw_df.isna().sum().sum())
duplicate_rows = int(raw_df.duplicated().sum())
completeness = 100.0
if raw_df.size:
    completeness = (
        1 - total_missing / raw_df.size
    ) * 100

st.success(f"{uploaded_file.name} loaded successfully.")

card1, card2, card3, card4 = st.columns(4)

cards = [
    (
        card1,
        "ROWS",
        f"{len(raw_df):,}",
        "Records detected",
    ),
    (
        card2,
        "COLUMNS",
        f"{len(raw_df.columns):,}",
        "Fields detected",
    ),
    (
        card3,
        "COMPLETENESS",
        f"{completeness:.1f}%",
        f"{total_missing:,} missing cells",
    ),
    (
        card4,
        "DUPLICATE ROWS",
        f"{duplicate_rows:,}",
        "Exact duplicate records",
    ),
]

for container, label, value, subtitle in cards:
    with container:
        st.markdown(
            f"""
            <div class="status-card">
                <div class="status-label">{label}</div>
                <div class="status-value">{value}</div>
                <div class="status-subtitle">{subtitle}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.write("")

if missing_required:
    st.error(
        "Missing required columns: "
        + ", ".join(missing_required)
    )
else:
    st.success("All required columns are present.")

if extra_columns:
    st.info(
        "Extra columns detected. They will not be stored: "
        + ", ".join(extra_columns)
    )

preview_tab, quality_tab, structure_tab = st.tabs(
    [
        "LIVE PREVIEW",
        "QUALITY CHECK",
        "COLUMN STRUCTURE",
    ]
)

with preview_tab:
    st.caption(
        f"Showing the first {min(25, len(raw_df)):,} rows "
        f"of {len(raw_df):,} total records."
    )
    st.dataframe(
        raw_df.head(25),
        use_container_width=True,
        hide_index=True,
    )

with quality_tab:
    quality_report = pd.DataFrame(
        {
            "Column": raw_df.columns,
            "Data type": [
                str(raw_df[column].dtype)
                for column in raw_df.columns
            ],
            "Missing": [
                int(raw_df[column].isna().sum())
                for column in raw_df.columns
            ],
            "Missing %": [
                round(
                    raw_df[column].isna().mean() * 100,
                    2,
                )
                for column in raw_df.columns
            ],
            "Unique": [
                int(raw_df[column].nunique(dropna=True))
                for column in raw_df.columns
            ],
        }
    )

    st.dataframe(
        quality_report,
        use_container_width=True,
        hide_index=True,
    )

with structure_tab:
    required_status = pd.DataFrame(
        {
            "Required column": REQUIRED_COLUMNS,
            "Present": [
                column in normalized_columns
                for column in REQUIRED_COLUMNS
            ],
        }
    )

    st.dataframe(
        required_status,
        use_container_width=True,
        hide_index=True,
    )

st.divider()

validate_disabled = bool(missing_required)

if st.button(
    "CLEAN AND VALIDATE DATA",
    type="primary",
    use_container_width=True,
    disabled=validate_disabled,
):
    try:
        with st.spinner("Cleaning and validating hospital records..."):
            cleaned_df, messages = clean_hospital_data(
                raw_df
            )

        st.session_state["cleaned_upload"] = cleaned_df
        st.session_state["cleaning_messages"] = messages
        st.success("Validation completed.")

    except Exception as error:
        st.error(f"Data validation failed: {error}")

if "cleaned_upload" in st.session_state:
    cleaned_df = st.session_state["cleaned_upload"]

    st.subheader("VALIDATED DATA")

    summary_columns = st.columns(3)
    summary_columns[0].metric(
        "VALID ROWS",
        f"{len(cleaned_df):,}",
    )
    summary_columns[1].metric(
        "REMOVED ROWS",
        f"{max(len(raw_df) - len(cleaned_df), 0):,}",
    )
    summary_columns[2].metric(
        "READY TO SAVE",
        "YES" if not cleaned_df.empty else "NO",
    )

    for message in st.session_state.get(
        "cleaning_messages",
        [],
    ):
        st.info(message)

    st.dataframe(
        cleaned_df.head(25),
        use_container_width=True,
        hide_index=True,
    )

    st.warning(
        "Append mode is active. Existing records remain unchanged, "
        "and duplicate patient IDs will be skipped."
    )

    confirmation = st.checkbox(
        "I HAVE REVIEWED THE VALIDATED DATA."
    )

    if st.button(
        "SAVE VALIDATED RECORDS TO MYSQL",
        type="primary",
        use_container_width=True,
        disabled=cleaned_df.empty,
    ):
        if not confirmation:
            st.warning(
                "Please confirm that you reviewed the validated data."
            )
            st.stop()

        try:
            with st.spinner("Checking existing patient IDs..."):
                engine = get_engine()

                existing_ids = pd.read_sql(
                    "SELECT patient_id FROM hospital_records;",
                    engine,
                )

                existing_id_set = set(
                    existing_ids["patient_id"]
                    .dropna()
                    .astype(int)
                    .tolist()
                )

                new_df = cleaned_df[
                    ~cleaned_df["patient_id"].isin(
                        existing_id_set
                    )
                ].copy()

                skipped_records = (
                    len(cleaned_df) - len(new_df)
                )

            if new_df.empty:
                st.warning(
                    "Nothing was saved because every patient ID "
                    "already exists in MySQL."
                )
            else:
                with st.spinner("Saving validated records to MySQL..."):
                    new_df.to_sql(
                        "hospital_records",
                        con=engine,
                        if_exists="append",
                        index=False,
                        chunksize=500,
                        method="multi",
                    )

                st.success(
                    f"{len(new_df):,} new records were saved successfully."
                )

                if skipped_records:
                    st.info(
                        f"{skipped_records:,} duplicate patient IDs "
                        "were skipped."
                    )

        except Exception as error:
            st.error(f"Could not save records: {error}")
