import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

print("SCRIPT STARTED")

# ==============================
# DATABASE CONFIGURATION
# ==============================

USERNAME = "avnadmin"



HOST = "mysql-63a9db1-mannatkoul24-3b5f.c.aivencloud.com"
PORT = 21312
DATABASE = "defaultdb"

print("USERNAME:", USERNAME)
print("HOST:", HOST)
print("PORT:", PORT)
print("DATABASE:", DATABASE)

from utils.database import get_engine

engine = get_engine()

# ==============================
# TEST CONNECTION
# ==============================

try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print("✅ Connected successfully")
except Exception as e:
    print("❌ Connection failed")
    print(e)
    raise

# ==============================
# DATASET PATH
# ==============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")

FILES = {
    "appointments": os.path.join(DATASET_DIR, "appointments.csv"),
    "bed_management": os.path.join(DATASET_DIR, "bed_management.csv"),
    "hospital_records": os.path.join(DATASET_DIR, "hospital_records.csv"),
    "medicine_inventory": os.path.join(DATASET_DIR, "medicine_inventory.csv"),
    "ml_predictions": os.path.join(DATASET_DIR, "ml_predictions.csv"),
}

print("=" * 60)
print("Checking dataset files...")
print("=" * 60)

for table, file in FILES.items():
    print(f"{table}: {file}")
    print("Exists:", os.path.exists(file))
    print()

# ==============================
# UPLOAD FUNCTION
# ==============================

def upload_table(table_name, file_path):
    try:
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return

        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        # Convert date columns
        date_columns = [
            "appointment_date",
            "admission_date",
            "discharge_date",
            "expiry_date"
        ]

        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        # Convert boolean/integer columns
        int_columns = [
            "attended",
            "no_show",
            "readmitted",
            "stockout_flag",
            "excess_inventory_flag",
            "expiry_risk_flag"
        ]

        for col in int_columns:
            if col in df.columns:
                df[col] = (
                    pd.to_numeric(df[col], errors="coerce")
                    .fillna(0)
                    .astype(int)
                )

        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=1000
        )

        print(f"✅ Uploaded {len(df)} rows to {table_name}")

    except SQLAlchemyError as e:
        print(f"❌ MySQL Error while uploading {table_name}")
        print(e)

    except Exception as e:
        print(f"❌ Error while uploading {table_name}")
        print(e)

# ==============================
# MAIN
# ==============================

print("\nUploading datasets...\n")

for table, file in FILES.items():
    upload_table(table, file)

print("\nDone.")