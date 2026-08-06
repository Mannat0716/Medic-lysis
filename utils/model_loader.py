from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

readmission_model = joblib.load(
    MODEL_DIR / "readmission_model.pkl"
)

patient_risk_model = joblib.load(
    MODEL_DIR / "patient_risk_model.pkl"
)

department_encoder = joblib.load(
    MODEL_DIR / "department_encoder.pkl"
)

admission_encoder = joblib.load(
    MODEL_DIR / "admission_encoder.pkl"
)