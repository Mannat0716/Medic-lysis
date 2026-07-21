import pandas as pd


REQUIRED_COLUMNS = [
    "patient_id",
    "patient_name",
    "age",
    "gender",
    "admission_date",
    "discharge_date",
    "department",
    "doctor_name",
    "diagnosis",
    "admission_type",
    "waiting_time_minutes",
    "treatment_cost",
    "payment_status",
    "bed_number",
    "patient_status",
    "outcome",
    "satisfaction_score",
]


def clean_hospital_data(raw_df: pd.DataFrame):
    df = raw_df.copy()
    df.columns = [
        str(column).strip().lower()
        for column in df.columns
    ]

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    df = df[REQUIRED_COLUMNS].copy()
    original_rows = len(df)

    df = df.dropna(how="all")

    text_columns = [
        "patient_name",
        "gender",
        "department",
        "doctor_name",
        "diagnosis",
        "admission_type",
        "payment_status",
        "bed_number",
        "patient_status",
        "outcome",
    ]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    numeric_columns = [
        "patient_id",
        "age",
        "waiting_time_minutes",
        "treatment_cost",
        "satisfaction_score",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df["admission_date"] = pd.to_datetime(
        df["admission_date"],
        errors="coerce",
    )

    df["discharge_date"] = pd.to_datetime(
        df["discharge_date"],
        errors="coerce",
    )

    valid_mask = (
        df["patient_id"].notna()
        & df["patient_name"].notna()
        & df["age"].between(0, 120)
        & df["admission_date"].notna()
        & df["discharge_date"].notna()
        & (df["discharge_date"] >= df["admission_date"])
        & df["waiting_time_minutes"].ge(0)
        & df["treatment_cost"].ge(0)
        & df["satisfaction_score"].between(1, 5)
    )

    df = df.loc[valid_mask].copy()
    df = df.drop_duplicates(subset=["patient_id"], keep="first")

    df["patient_id"] = df["patient_id"].astype(int)
    df["age"] = df["age"].astype(int)
    df["waiting_time_minutes"] = (
        df["waiting_time_minutes"].astype(int)
    )

    messages = [
        f"Original rows: {original_rows:,}",
        f"Valid rows after cleaning: {len(df):,}",
        f"Rows removed: {original_rows - len(df):,}",
    ]

    return df, messages
