import numpy as np
import pandas as pd

from src.data_processing import normalize_boolean_series


def _require_table(tables, name, key_column):
    table = tables.get(name)
    if table is None:
        return None
    if not isinstance(table, pd.DataFrame):
        raise TypeError(f"Table {name!r} must be a pandas DataFrame")
    if key_column not in table.columns:
        raise ValueError(
            f"Table {name!r} must contain the {key_column!r} column"
        )
    return table


def _numeric_values(series, column_name):
    if pd.api.types.is_bool_dtype(series.dtype):
        return series.astype("Float64")
    converted = pd.to_numeric(series, errors="coerce")
    invalid = series.notna() & converted.isna()
    if invalid.any():
        examples = series[invalid].astype(str).unique()[:3].tolist()
        raise ValueError(
            f"Column {column_name!r} contains non-numeric values: {examples}"
        )
    return converted


def _aggregate_numeric(frame, key, prefix, columns, sum_columns=()):
    if frame is None:
        return None
    if frame.empty:
        return pd.DataFrame(index=pd.Index([], name=key), columns=[f"{prefix}_Count"])

    grouped = frame.groupby(key, dropna=True)
    result = grouped.size().rename(f"{prefix}_Count").to_frame()
    for column in columns:
        if column not in frame.columns:
            continue
        values = frame[column]
        if column.endswith("_Flag") or column.startswith("Is_"):
            values = normalize_boolean_series(values, column).astype("Float64")
        else:
            values = _numeric_values(values, column)
        result[f"{prefix}_{column}_Mean"] = values.groupby(
            frame[key], dropna=True
        ).mean()
        if column in sum_columns:
            result[f"{prefix}_{column}_Sum"] = values.groupby(
                frame[key], dropna=True
            ).sum(min_count=1)
    return result


def build_features(tables):
    """Build retrospective account-level churn features from the loaded tables.

    The source tables do not include an observation date and future label horizon,
    so these features are not a validated forward-looking churn forecast.
    """
    if not isinstance(tables, dict):
        raise TypeError("tables must be a dictionary of table names to DataFrames")

    accounts = _require_table(tables, "accounts", "Account_Id")
    if accounts is None:
        raise ValueError("The accounts table is required to build customer features")
    if accounts["Account_Id"].isna().any():
        raise ValueError("The accounts table contains null Account_Id values")
    if accounts["Account_Id"].duplicated().any():
        raise ValueError("The accounts table must contain one row per Account_Id")

    features = accounts[["Account_Id"]].copy()

    for column in ("Seats", "Is_Trial"):
        if column not in accounts.columns:
            continue
        values = accounts[column]
        if column.startswith("Is_"):
            values = normalize_boolean_series(values, column).astype("Float64")
        else:
            values = _numeric_values(values, column)
        features[f"Account_{column}"] = values.to_numpy()

    categorical_columns = [
        column
        for column in ("Industry", "Country", "Referral_Source", "Plan_Tier")
        if column in accounts.columns
    ]
    if categorical_columns:
        encoded = pd.get_dummies(
            accounts[categorical_columns].fillna("Unknown"),
            prefix=categorical_columns,
            dtype=int,
        )
        features = pd.concat(
            [features.reset_index(drop=True), encoded.reset_index(drop=True)],
            axis=1,
        )

    churn_events = _require_table(tables, "churn_events", "Account_Id")
    if "Churn_Flag" in accounts.columns:
        churned = normalize_boolean_series(
            accounts["Churn_Flag"], "Churn_Flag"
        ).fillna(False)
    elif churn_events is not None:
        churned_ids = churn_events["Account_Id"]
        if "Is_Reactivation" in churn_events.columns:
            reactivated = normalize_boolean_series(
                churn_events["Is_Reactivation"], "Is_Reactivation"
            ).fillna(False)
            churned_ids = churn_events.loc[~reactivated, "Account_Id"]
        churned = accounts["Account_Id"].isin(churned_ids)
    else:
        raise ValueError(
            "The accounts table needs Churn_Flag or a churn_events table "
            "to create the Churned target"
        )
    features["Churned"] = churned.astype(int).to_numpy()

    subscriptions = _require_table(tables, "subscriptions", "Account_Id")
    if subscriptions is not None:
        if subscriptions["Account_Id"].isna().any():
            raise ValueError("The subscriptions table contains null Account_Id values")
        subscription_features = _aggregate_numeric(
            subscriptions,
            "Account_Id",
            "Subscription",
            (
                "Seats",
                "Mrr_Amount",
                "Arr_Amount",
                "Is_Trial",
                "Upgrade_Flag",
                "Downgrade_Flag",
                "Auto_Renew_Flag",
            ),
            sum_columns=("Mrr_Amount", "Arr_Amount"),
        )
        features = features.merge(
            subscription_features,
            how="left",
            left_on="Account_Id",
            right_index=True,
            validate="one_to_one",
        )

    usage = tables.get("feature_usage")
    if usage is not None:
        if not isinstance(usage, pd.DataFrame):
            raise TypeError("Table 'feature_usage' must be a pandas DataFrame")
        if "Account_Id" not in usage.columns:
            if (
                "Subscription_Id" not in usage.columns
                or subscriptions is None
                or "Subscription_Id" not in subscriptions.columns
            ):
                raise ValueError(
                    "The feature_usage table needs Account_Id, or "
                    "Subscription_Id with a subscriptions table"
                )
            mapping = subscriptions[["Subscription_Id", "Account_Id"]].dropna()
            if mapping["Subscription_Id"].duplicated().any():
                raise ValueError(
                    "Subscription_Id must map to only one Account_Id"
                )
            usage = usage.merge(
                mapping,
                on="Subscription_Id",
                how="left",
                validate="many_to_one",
            )
            if usage["Account_Id"].isna().any():
                raise ValueError(
                    "Some feature_usage rows could not be matched to an account"
                )

        usage_features = _aggregate_numeric(
            usage,
            "Account_Id",
            "Usage",
            ("Usage_Count", "Usage_Duration_Secs", "Error_Count"),
            sum_columns=("Usage_Count", "Usage_Duration_Secs", "Error_Count"),
        )
        if "Feature_Name" in usage.columns:
            feature_counts = usage.groupby("Account_Id")[
                "Feature_Name"
            ].nunique().rename("Usage_Unique_Features")
            usage_features = usage_features.join(feature_counts)
        features = features.merge(
            usage_features,
            how="left",
            left_on="Account_Id",
            right_index=True,
            validate="one_to_one",
        )

    support = _require_table(tables, "support_tickets", "Account_Id")
    if support is not None:
        support_features = _aggregate_numeric(
            support,
            "Account_Id",
            "Support",
            (
                "Resolution_Time_Hours",
                "First_Response_Time_Minutes",
                "Satisfaction_Score",
                "Escalation_Flag",
            ),
        )
        features = features.merge(
            support_features,
            how="left",
            left_on="Account_Id",
            right_index=True,
            validate="one_to_one",
        )

    for column in features.columns:
        if column != "Account_Id" and pd.api.types.is_numeric_dtype(
            features[column].dtype
        ):
            features[column] = (
                pd.to_numeric(features[column], errors="coerce")
                .replace([np.inf, -np.inf], np.nan)
                .fillna(0)
            )

    return features
