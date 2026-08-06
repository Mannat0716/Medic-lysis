import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

from utils.database import get_engine


print("Loading data...")


df = pd.read_sql(
    "SELECT * FROM hospital_records",
    get_engine()
)


print(df.head())


features = [
    "department",
    "admission_type",
    "previous_admissions",
    "length_of_stay_days",
    "waiting_time_minutes",
    "satisfaction_score"
]


target = "readmitted"


# Keep only required columns

df = df[
    features + [target]
]


# Remove missing rows

df = df.dropna()


print("Training rows:", len(df))


if len(df) == 0:
    raise Exception(
        "No training data available. Fill missing values first."
    )


X = df[features]
y = df[target]


encoder_department = LabelEncoder()
encoder_admission = LabelEncoder()


X["department"] = encoder_department.fit_transform(
    X["department"].astype(str)
)


X["admission_type"] = encoder_admission.fit_transform(
    X["admission_type"].astype(str)
)



X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)



model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)


model.fit(
    X_train,
    y_train
)



prediction = model.predict(
    X_test
)


accuracy = accuracy_score(
    y_test,
    prediction
)


print(
    "Accuracy:",
    accuracy
)



os.makedirs(
    "ml/models",
    exist_ok=True
)


joblib.dump(
    model,
    "ml/models/readmission_model.pkl"
)


print(
    "Model saved successfully"
)