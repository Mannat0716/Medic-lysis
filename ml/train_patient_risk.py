import sys
from pathlib import Path

# ==========================
# PROJECT ROOT
# ==========================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ==========================
# IMPORTS
# ==========================

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

from utils.database import get_engine

# ==========================
# LOAD DATA
# ==========================

print("Loading hospital records...")

df = pd.read_sql(
    "SELECT * FROM hospital_records",
    get_engine()
)

print(f"Total Records: {len(df)}")

# ==========================
# REMOVE NULL VALUES
# ==========================

required_columns = [
    "department",
    "admission_type",
    "previous_admissions",
    "length_of_stay_days",
    "waiting_time_minutes",
    "satisfaction_score"
]

df = df.dropna(subset=required_columns)

print(f"Records after cleaning: {len(df)}")

# ==========================
# CREATE RISK LABEL
# ==========================

risk = []

for _, row in df.iterrows():

    score = 0

    if row["previous_admissions"] >= 2:
        score += 1

    if row["length_of_stay_days"] >= 7:
        score += 1

    if row["waiting_time_minutes"] >= 60:
        score += 1

    if row["satisfaction_score"] <= 2:
        score += 1

    if score >= 2:
        risk.append(1)
    else:
        risk.append(0)

df["patient_risk"] = risk

# ==========================
# FEATURES
# ==========================

features = [

    "department",

    "admission_type",

    "previous_admissions",

    "length_of_stay_days",

    "waiting_time_minutes",

    "satisfaction_score"

]

X = df[features].copy()

y = df["patient_risk"]

# ==========================
# LABEL ENCODING
# ==========================

department_encoder = LabelEncoder()

admission_encoder = LabelEncoder()

X["department"] = department_encoder.fit_transform(
    X["department"].astype(str)
)

X["admission_type"] = admission_encoder.fit_transform(
    X["admission_type"].astype(str)
)

# ==========================
# SAVE ENCODERS
# ==========================

models_dir = PROJECT_ROOT / "models"

models_dir.mkdir(exist_ok=True)

joblib.dump(
    department_encoder,
    models_dir / "department_encoder.pkl"
)

joblib.dump(
    admission_encoder,
    models_dir / "admission_encoder.pkl"
)

# ==========================
# TRAIN TEST SPLIT
# ==========================

X_train, X_test, y_train, y_test = train_test_split(

    X,

    y,

    test_size=0.20,

    random_state=42

)

# ==========================
# RANDOM FOREST MODEL
# ==========================

model = RandomForestClassifier(

    n_estimators=100,

    random_state=42

)

model.fit(

    X_train,

    y_train

)

# ==========================
# EVALUATION
# ==========================

prediction = model.predict(X_test)

accuracy = accuracy_score(

    y_test,

    prediction

)

print()

print("=" * 40)

print(f"Patient Risk Model Accuracy : {accuracy:.4f}")

print("=" * 40)

# ==========================
# SAVE MODEL
# ==========================

joblib.dump(

    model,

    models_dir / "patient_risk_model.pkl"

)

print()

print("Patient Risk Model saved successfully!")

print("Location:")

print(models_dir / "patient_risk_model.pkl")