import joblib
import pandas as pd


model = joblib.load(
    "ml/models/readmission_model.pkl"
)


def predict_readmission(data):

    prediction = model.predict(data)

    probability = model.predict_proba(data)

    return prediction, probability