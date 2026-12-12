from pathlib import Path
import sys

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database import get_database_engine
from src.data_processing import load_csv_tables, load_tables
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
    try:
        tables = get_dashboard_tables()
    except Exception:
        tables = load_csv_tables(PROJECT_ROOT / "data")
        st.caption(
            "Showing bundled demo data. MySQL is not configured for this deployment."
        )
    render_dashboard(tables)
except Exception:
    st.error("RetainIQ couldn't load the dashboard.")
    st.info(
        "For deployment, set DB_HOST, DB_PORT, DB_NAME, DB_USER and "
        "DB_PASSWORD in Streamlit app secrets. DB_HOST must be the hostname "
        "of a MySQL server reachable from Streamlit—not localhost. Confirm "
        "the five ravenstack tables exist."
    )
    with st.expander("Connection and schema setup"):
        st.markdown(
            """
            Configure these values in Streamlit app secrets when deployed,
            or in the project `.env` file for local development:

            ```text
            DB_HOST = "your-mysql-server-hostname"
            DB_PORT = "3306"
            DB_NAME = "customer_churn_db"
            DB_USER = "your_mysql_user"
            DB_PASSWORD = "your_mysql_password"
            ```

            `localhost` only works when MySQL runs in the same environment as
            this app. The database must allow connections from the deployed app.

            Required tables: `ravenstack_accounts`, `ravenstack_subscriptions`,
            `ravenstack_churn_events`, `ravenstack_feature_usage`, and
            `ravenstack_support_tickets`.
            """
        )
