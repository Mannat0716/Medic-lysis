"""
Trains a bed-capacity risk model.

Given a department, its bed capacity, and the calendar (month / day of
week), predicts whether occupancy is likely to be:
    Normal    (< 70%)
    Moderate  (70% - 85%)
    Critical  (>= 85%)

These are the exact thresholds pages/9_BED_OPTIMIZATION.py already uses,
so predictions stay consistent with the dashboard's own rules.

Deliberately does NOT use occupied_beds / available_beds as input
features - those already determine the answer directly, which would make
the "prediction" circular. Instead it learns the seasonal/department
pattern (which department tends to fill up, and when), so it can be used
to forecast pressure ahead of time, not just report today's number.

Run with: python train_bed.py
"""

import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from utils.database import get_engine

CRITICAL_THRESHOLD = 85
MODERATE_THRESHOLD = 70

MODEL_PATH = os.path.join("models", "bed_model.pkl")
ENCODERS_PATH = os.path.join("models", "bed_encoders.pkl")


def load_data():
    print("Loading bed_management from the database...")
    df = pd.read_sql("SELECT * FROM bed_management", get_engine())
    print(f"Loaded {len(df)} rows")
    return df


def build_features(df):
    df = df.copy()

    required = ["department", "total_beds", "occupied_beds", "admission_date"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"bed_management is missing required columns: {missing}")

    df = df.dropna(subset=required)

    df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce")
    df = df.dropna(subset=["admission_date"])

    df["month"] = df["admission_date"].dt.month
    df["day_of_week"] = df["admission_date"].dt.dayofweek

    # occupancy_rate as a PERCENTAGE (0-100), same as the dashboard computes
    df["occupancy_rate"] = (df["occupied_beds"] / df["total_beds"]) * 100

    def bucket(rate):
        if rate >= CRITICAL_THRESHOLD:
            return "Critical"
        if rate >= MODERATE_THRESHOLD:
            return "Moderate"
        return "Normal"

    df["risk_status"] = df["occupancy_rate"].apply(bucket)

    return df


def main():
    df = load_data()
    df = build_features(df)

    if len(df) == 0:
        raise SystemExit("No usable rows after cleaning. Nothing to train on.")

    feature_cols = ["department", "total_beds", "month", "day_of_week"]
    target_col = "risk_status"

    X = df[feature_cols].copy()
    y = df[target_col]

    encoders = {}
    department_encoder = LabelEncoder()
    X["department"] = department_encoder.fit_transform(X["department"].astype(str))
    encoders["department"] = department_encoder

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    print(f"Accuracy: {accuracy:.3f}")
    print(classification_report(y_test, predictions))

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(encoders, ENCODERS_PATH)

    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved encoders to {ENCODERS_PATH}")


if __name__ == "__main__":
    main()