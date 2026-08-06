import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(
    "mysql+pymysql://avnadmin:YOUR_PASSWORD@mysql-63a9db1-mannatkoul24-3b5f.c.aivencloud.com:21312/defaultdb"
)

files = {
    "medicine_inventory": "dataset/medicine_inventory.csv",
    "bed_management": "dataset/bed_management.csv",
    "appointments": "dataset/appointments.csv",
    "ml_predictions": "dataset/ml_predictions.csv"
}

for table, file in files.items():
    print(f"Uploading {table}...")
    df = pd.read_csv(file)
    df.to_sql(
        table,
        engine,
        if_exists="replace",
        index=False,
        chunksize=1000,
        method="multi"
    )
    print(f"{table} uploaded!")

print("Done!")