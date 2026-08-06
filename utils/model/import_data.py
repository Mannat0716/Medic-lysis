import streamlit as st
from sqlalchemy import create_engine, text

mysql = st.secrets["mysql"]

engine = create_engine(
    f"mysql+pymysql://{mysql['username']}:{mysql['password']}@{mysql['host']}:{mysql['port']}/{mysql['database']}"
)

with engine.connect() as conn:
    result = conn.execute(text("SHOW TABLES"))
    for table in result:
        print(table)