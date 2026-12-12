import numpy as np
import pandas as pd


_NUMERIC_COLUMNS = {
    "Account_Event_Count",
    "Arr_Amount",
    "Error_Count",
    "First_Response_Time_Minutes",
    "Mrr_Amount",
    "Refund_Amount_Usd",
    "Resolution_Time_Hours",
    "Satisfaction_Score",
    "Satisfaction_Score_clean",
    "Seats",
    "Usage_Count",
    "Usage_Duration_Secs",
}

_DATE_COLUMNS = {
    "Churn_date_clean",
    "Closed_At_Date_new",
    "Start_Date_New",
    "End_Date_New",
    "Submitted_at_New",
    "signup_Date_clean",
    "usage_date_new",
}

_TRUE_VALUES = {"1", "true", "t", "yes", "y"}
_FALSE_VALUES = {"0", "false", "f", "no", "n"}

TABLE_NAMES = {
    "accounts": "ravenstack_accounts",
    "churn_events": "ravenstack_churn_events",
    "feature_usage": "ravenstack_feature_usage",
    "subscriptions": "ravenstack_subscriptions",
    "support_tickets": "ravenstack_support_tickets",
}

CSV_COLUMN_NAMES = {
    "accounts": {
        "Signup_Date": "signup_Date_clean",
    },
    "churn_events": {
        "Churn_Date": "Churn_date_clean",
    },
    "feature_usage": {
        "Usage_Date": "usage_date_new",
    },
    "subscriptions": {
        "Start_Date": "Start_Date_New",
        "End_Date": "End_Date_New",
    },
    "support_tickets": {
        "Submitted_At": "Submitted_at_New",
        "Closed_At_Date": "Closed_At_Date_new",
    },
}


def _blank_strings_to_missing(series):
    if pd.api.types.is_object_dtype(series.dtype) or pd.api.types.is_string_dtype(
        series.dtype
    ):
        return series.map(
            lambda value: (
                pd.NA
                if isinstance(value, str) and not value.strip()
                else value
            )
        )
    return series


def normalize_boolean_series(series, column_name):
    series = _blank_strings_to_missing(series)
    if pd.api.types.is_bool_dtype(series.dtype):
        return series.astype("boolean")

    def parse_value(value):
        if pd.isna(value):
            return pd.NA
        if isinstance(value, (bool, np.bool_)):
            return bool(value)
        if isinstance(value, (int, float, np.integer, np.floating)) and value in (
            0,
            1,
        ):
            return bool(value)
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in _TRUE_VALUES:
                return True
            if normalized in _FALSE_VALUES:
                return False
        raise ValueError(
            f"Column {column_name!r} contains a non-boolean value: {value!r}"
        )

    return series.map(parse_value).astype("boolean")


def clean_tables(tables):
    if not isinstance(tables, dict):
        raise TypeError("tables must be a dictionary of table names to DataFrames")

    cleaned = {}
    for table_name, table in tables.items():
        if not isinstance(table, pd.DataFrame):
            raise TypeError(
                f"Table {table_name!r} must be a pandas DataFrame"
            )

        frame = table.copy()
        frame.columns = [
            column.strip() if isinstance(column, str) else column
            for column in frame.columns
        ]
        if frame.columns.duplicated().any():
            raise ValueError(
                f"Table {table_name!r} has duplicate columns after trimming whitespace"
            )

        frame = frame.drop_duplicates()
        for column in frame.columns:
            if isinstance(column, str) and (
                pd.api.types.is_object_dtype(frame[column].dtype)
                or pd.api.types.is_string_dtype(frame[column].dtype)
            ):
                frame[column] = _blank_strings_to_missing(frame[column])

        for column in frame.columns:
            if isinstance(column, str) and (
                column.endswith("_Flag") or column.startswith("Is_")
            ):
                frame[column] = normalize_boolean_series(frame[column], column)
            elif column in _DATE_COLUMNS:
                values = _blank_strings_to_missing(frame[column])
                converted = pd.to_datetime(values, errors="coerce")
                invalid = values.notna() & converted.isna()
                if invalid.any():
                    examples = values[invalid].astype(str).unique()[:3].tolist()
                    raise ValueError(
                        f"Table {table_name!r}, column {column!r} contains "
                        f"invalid dates: {examples}"
                    )
                frame[column] = converted
            elif column in _NUMERIC_COLUMNS:
                if (
                    column == "Satisfaction_Score"
                    and "Satisfaction_Score_clean" in frame.columns
                ):
                    continue
                values = _blank_strings_to_missing(frame[column])
                converted = pd.to_numeric(values, errors="coerce")
                invalid = values.notna() & converted.isna()
                if invalid.any():
                    examples = values[invalid].astype(str).unique()[:3].tolist()
                    raise ValueError(
                        f"Table {table_name!r}, column {column!r} contains "
                        f"non-numeric values: {examples}"
                    )
                frame[column] = converted

        cleaned[table_name] = frame

    return cleaned


def load_tables(engine):
    from sqlalchemy import inspect

    inspector = inspect(engine)
    available_tables = set(inspector.get_table_names())
    missing_tables = sorted(set(TABLE_NAMES.values()) - available_tables)
    if missing_tables:
        raise ValueError(
            "Required MySQL tables are missing: " + ", ".join(missing_tables)
        )

    tables = {
        alias: pd.read_sql_table(table_name, engine)
        for alias, table_name in TABLE_NAMES.items()
    }
    return clean_tables(tables)


def load_csv_tables(data_directory):
    from pathlib import Path

    data_directory = Path(data_directory)
    tables = {}

    for alias, table_name in TABLE_NAMES.items():
        csv_path = data_directory / f"{table_name}.csv"
        if not csv_path.is_file():
            raise FileNotFoundError(
                f"Bundled CSV data is missing: {csv_path.name}"
            )

        table = pd.read_csv(csv_path)
        table = table.rename(columns=CSV_COLUMN_NAMES.get(alias, {}))
        tables[alias] = table

    return clean_tables(tables)
