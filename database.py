import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


@st.cache_resource
def get_database_engine():
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    database = os.getenv("DB_NAME", "customer_churn_db")
    username = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")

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
    )
