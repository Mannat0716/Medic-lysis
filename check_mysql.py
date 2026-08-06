from sqlalchemy import text
from utils.database import get_engine

print("Script started")

engine = get_engine()

with engine.connect() as conn:

    print(
        "Database:",
        conn.execute(
            text("SELECT DATABASE()")
        ).scalar()
    )

    count = conn.execute(
        text(
            "SELECT COUNT(*) FROM hospital_records"
        )
    ).scalar()

    print(
        "Hospital records count:",
        count
    )
