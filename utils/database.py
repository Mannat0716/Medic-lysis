import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


@st.cache_resource
def get_engine():
    try:
        mysql = st.secrets["mysql"]
    except Exception as error:
        raise RuntimeError(
            "MySQL credentials were not found. Create "
            "'.streamlit/secrets.toml' inside the project folder."
        ) from error

    required_settings = [
        "username",
        "password",
        "host",
        "port",
        "database",
    ]

    missing_settings = [
        setting
        for setting in required_settings
        if setting not in mysql
    ]

    if missing_settings:
        raise RuntimeError(
            "Missing MySQL settings: " + ", ".join(missing_settings)
        )

    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=mysql["username"],
        password=mysql["password"],
        host=mysql["host"],
        port=int(mysql["port"]),
        database=mysql["database"],
    )

    return create_engine(
    connection_url,
    connect_args={
        "ssl": {}
    },
    pool_pre_ping=True,
    pool_recycle=1800,
)