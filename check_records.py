print("Script started")

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from sqlalchemy import text
from utils.database import get_engine


engine = get_engine()


with engine.connect() as conn:

    db = conn.execute(
        text("SELECT DATABASE()")
    ).scalar()




    print("Connected database:", db)


    count = conn.execute(
        text("SELECT COUNT(*) FROM hospital_records")
    ).scalar()

    print("Total hospital_records:", count)


    latest = conn.execute(
        text("""
            SELECT *
            FROM hospital_records
            ORDER BY admission_date DESC
            LIMIT 5
        """)
    )


    print("\nLatest records:")

    for row in latest:
        print(row)