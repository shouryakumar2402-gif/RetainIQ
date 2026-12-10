from pathlib import Path
import sys

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database import get_database_engine
from src.data_processing import load_tables
from src.dashboard_ui import render_dashboard


st.set_page_config(
    page_title="RetainIQ | Customer Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=300, show_spinner="Loading and validating customer data…")
def get_dashboard_tables():
    return load_tables(get_database_engine())


try:
    tables = get_dashboard_tables()
    render_dashboard(tables)
except Exception as error:
    st.error(f"RetainIQ couldn't load the dashboard: {error}")
    st.info(
        "Check the MySQL service, database name, DB_USER and DB_PASSWORD in "
        "the project .env file, and confirm the five ravenstack tables exist."
    )
    with st.expander("Connection and schema setup"):
        st.markdown(
            """
            Set these environment variables in the project `.env` file:

            ```text
            DB_HOST=localhost
            DB_PORT=3306
            DB_NAME=customer_churn_db
            DB_USER=your_mysql_user
            DB_PASSWORD=your_mysql_password
            ```

            Required tables: `ravenstack_accounts`, `ravenstack_subscriptions`,
            `ravenstack_churn_events`, `ravenstack_feature_usage`, and
            `ravenstack_support_tickets`.
            """
        )
