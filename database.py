import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from streamlit.errors import StreamlitSecretNotFoundError


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


def _get_setting(*names, default):
    for name in names:
        value = os.getenv(name)
        if value:
            return value

    try:
        for name in names:
            value = st.secrets.get(name)
            if value:
                return str(value)
    except StreamlitSecretNotFoundError:
        pass

    return default


@st.cache_resource
def get_database_engine():
    host = _get_setting("DB_HOST", "SQL_HOST", default="127.0.0.1")
    port = _get_setting("DB_PORT", "SQL_PORT", default="3306")
    database = _get_setting(
        "DB_NAME", "SQL_DATABASE", default="customer_churn_db"
    )
    username = _get_setting("DB_USER", "SQL_USER", default="root")
    password = _get_setting("DB_PASSWORD", "SQL_PASSWORD", default="")

    try:
        port_number = int(port)
    except ValueError as error:
        raise ValueError("DB_PORT must be a valid port number") from error

    connection_url = URL.create(
        "mysql+pymysql",
        username=username,
        password=password,
        host=host,
        port=port_number,
        database=database,
    )
    return create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={"connect_timeout": 10},
    )
