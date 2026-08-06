import pandas as pd
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

from sqlalchemy import create_engine


# -----------------------------------------------------
# DATABASE CONNECTION
# -----------------------------------------------------

USERNAME = "avnadmin"

HOST = "mysql-63a9db1-mannatkoul24-3b5f.c.aivencloud.com"
PORT = "21312"
DATABASE = "defaultdb"

from utils.database import get_engine

engine = get_engine()

# -----------------------------------------------------
# LOAD DATA
# -----------------------------------------------------

bed_df = pd.read_sql(
    "SELECT * FROM bed_management",
    engine
)

print("Rows :", len(bed_df))

print(bed_df.head())

### SECTION 2

# -----------------------------------------------------
# DATA PREPARATION
# -----------------------------------------------------

bed_df["admission_date"] = pd.to_datetime(
    bed_df["admission_date"]
)

bed_df["month"] = bed_df["admission_date"].dt.month

bed_df["day_of_week"] = bed_df["admission_date"].dt.dayofweek


# -----------------------------------------------------
# ENCODE DEPARTMENT
# -----------------------------------------------------

department_encoder = LabelEncoder()

bed_df["department"] = department_encoder.fit_transform(
    bed_df["department"]
)


# -----------------------------------------------------
# FEATURES & TARGET
# -----------------------------------------------------

X = bed_df[
    [
        "department",
        "total_beds",
        "month",
        "day_of_week"
    ]
]

y = bed_df["occupied_beds"]


# -----------------------------------------------------
# TRAIN TEST SPLIT
# -----------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42

)




#### SECTION 3






# -----------------------------------------------------
# TRAIN MODEL
# -----------------------------------------------------

model = RandomForestRegressor(

    n_estimators=200,

    random_state=42

)

model.fit(

    X_train,

    y_train

)


# -----------------------------------------------------
# MODEL EVALUATION
# -----------------------------------------------------

predictions = model.predict(

    X_test

)

mae = mean_absolute_error(

    y_test,

    predictions

)

print("\n===================================")
print("BED FORECAST MODEL TRAINED")
print("===================================")
print(f"Mean Absolute Error : {mae:.2f} Beds")
print("===================================")


# -----------------------------------------------------
# FEATURE IMPORTANCE
# -----------------------------------------------------

importance = pd.DataFrame({

    "Feature": X.columns,

    "Importance": model.feature_importances_

})

importance = importance.sort_values(

    by="Importance",

    ascending=False

)

print("\nFeature Importance\n")

print(importance)



##### SECTION 4


# -----------------------------------------------------
# SAVE MODEL
# -----------------------------------------------------

models_folder = Path("models")

models_folder.mkdir(
    exist_ok=True
)


joblib.dump(

    model,

    models_folder / "bed_model.pkl"

)


# -----------------------------------------------------
# SAVE ENCODER
# -----------------------------------------------------

encoders = {

    "department": department_encoder

}

joblib.dump(

    encoders,

    models_folder / "bed_encoders.pkl"

)


# -----------------------------------------------------
# TRAINING COMPLETE
# -----------------------------------------------------

print("\n===================================")
print("BED FORECAST MODEL SAVED SUCCESSFULLY")
print("===================================")

print("Model Location :")
print(models_folder / "bed_model.pkl")

print()

print("Encoder Location :")
print(models_folder / "bed_encoders.pkl")

print()

print("Training Complete!")
