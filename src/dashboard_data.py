import pandas as pd

from src.data_processing import normalize_boolean_series


def build_customer_directory(tables):
    accounts = tables.get("accounts")
    if not isinstance(accounts, pd.DataFrame):
        raise ValueError("The accounts table is required for customer analytics")
    if "Account_Id" not in accounts.columns:
        raise ValueError("The accounts table must contain Account_Id")
    if accounts["Account_Id"].isna().any():
        raise ValueError("The accounts table contains null Account_Id values")
    if accounts["Account_Id"].duplicated().any():
        raise ValueError("The accounts table must have one row per Account_Id")

    customers = accounts.copy()
    if "Churn_Flag" in customers.columns:
        churn_flag = normalize_boolean_series(
            customers["Churn_Flag"], "Churn_Flag"
        )
    else:
        churn_events = tables.get("churn_events")
        if isinstance(churn_events, pd.DataFrame) and "Account_Id" in churn_events:
            churned_ids = churn_events["Account_Id"]
            if "Is_Reactivation" in churn_events:
                reactivation = normalize_boolean_series(
                    churn_events["Is_Reactivation"], "Is_Reactivation"
                ).fillna(False)
                churned_ids = churn_events.loc[~reactivation, "Account_Id"]
            churn_flag = customers["Account_Id"].isin(churned_ids)
        else:
            churn_flag = pd.Series(
                pd.NA, index=customers.index, dtype="boolean"
            )

    customers["Churn_Status"] = "Unknown"
    customers.loc[churn_flag.fillna(False), "Churn_Status"] = "Churned"
    customers.loc[churn_flag.eq(False).fillna(False), "Churn_Status"] = (
        "Not churned"
    )

    subscriptions = tables.get("subscriptions")
    if isinstance(subscriptions, pd.DataFrame) and "Account_Id" in subscriptions:
        subscription_rows = subscriptions.copy()
        if "Start_Date_New" in subscription_rows:
            subscription_rows = subscription_rows.sort_values(
                "Start_Date_New", na_position="first"
            )
        selected_columns = [
            column
            for column in (
                "Account_Id",
                "Subscription_Status_Check",
                "Start_Date_New",
                "End_Date_New",
            )
            if column in subscription_rows.columns
        ]
        latest = subscription_rows[selected_columns].drop_duplicates(
            "Account_Id", keep="last"
        )
        customers = customers.merge(
            latest,
            on="Account_Id",
            how="left",
            validate="one_to_one",
        )

    churn_events = tables.get("churn_events")
    if (
        isinstance(churn_events, pd.DataFrame)
        and "Account_Id" in churn_events.columns
        and "Churn_date_clean" in churn_events.columns
    ):
        events = churn_events
        if "Is_Reactivation" in events.columns:
            reactivation = normalize_boolean_series(
                events["Is_Reactivation"], "Is_Reactivation"
            ).fillna(False)
            events = events.loc[~reactivation]
        latest_churn = (
            events.dropna(subset=["Churn_date_clean"])
            .groupby("Account_Id", as_index=False)["Churn_date_clean"]
            .max()
            .rename(columns={"Churn_date_clean": "Latest_Churn_Date"})
        )
        customers = customers.merge(
            latest_churn,
            on="Account_Id",
            how="left",
            validate="one_to_one",
        )

    date_columns = [
        column
        for column in (
            "signup_Date_clean",
            "Latest_Churn_Date",
            "usage_date_new",
            "Submitted_at_New",
            "Churn_date_clean",
            "Start_Date_New",
            "End_Date_New",
        )
        if column in customers.columns
    ]
    latest_data_date = None
    for table in tables.values():
        if not isinstance(table, pd.DataFrame):
            continue
        for column in (
            "signup_Date_clean",
            "Latest_Churn_Date",
            "usage_date_new",
            "Submitted_at_New",
            "Churn_date_clean",
            "Start_Date_New",
            "End_Date_New",
        ):
            if column in table.columns:
                observed = pd.to_datetime(table[column], errors="coerce").max()
                if pd.notna(observed) and (
                    latest_data_date is None or observed > latest_data_date
                ):
                    latest_data_date = observed

    if "signup_Date_clean" in customers.columns and latest_data_date is not None:
        end_dates = customers["Latest_Churn_Date"].where(
            customers["Churn_Status"].eq("Churned"),
            latest_data_date,
        )
        customers["Account_Tenure_Days"] = (
            end_dates - customers["signup_Date_clean"]
        ).dt.days

    return customers


def select_cohort(tables, customers, filters):
    selected = customers.copy()
    date_range = filters.get("date_range")
    if (
        date_range
        and len(date_range) == 2
        and "signup_Date_clean" in selected.columns
    ):
        start, end = date_range
        signup_dates = pd.to_datetime(
            selected["signup_Date_clean"], errors="coerce"
        ).dt.date
        selected = selected.loc[
            signup_dates.between(start, end, inclusive="both")
        ]

    for field, column in (
        ("plans", "Plan_Tier"),
        ("regions", "Country"),
        ("segments", "Industry"),
        ("statuses", "Churn_Status"),
    ):
        values = filters.get(field)
        if values and column in selected.columns:
            selected = selected.loc[selected[column].isin(values)]

    account_ids = set(selected["Account_Id"])
    result = {}
    for name, table in tables.items():
        if name == "accounts":
            result[name] = table.loc[table["Account_Id"].isin(account_ids)].copy()
        elif name == "feature_usage" and "Account_Id" not in table.columns:
            subscriptions = tables.get("subscriptions")
            if (
                isinstance(subscriptions, pd.DataFrame)
                and "Subscription_Id" in subscriptions.columns
            ):
                ids = subscriptions.loc[
                    subscriptions["Account_Id"].isin(account_ids),
                    "Subscription_Id",
                ]
                result[name] = table.loc[
                    table["Subscription_Id"].isin(ids)
                ].copy()
            else:
                result[name] = table.iloc[0:0].copy()
        elif "Account_Id" in table.columns:
            result[name] = table.loc[table["Account_Id"].isin(account_ids)].copy()
        elif name == "subscriptions":
            result[name] = table.iloc[0:0].copy()
        else:
            result[name] = table.copy()

    return selected.reset_index(drop=True), result


def churn_by_group(customers, column):
    if column not in customers.columns or customers.empty:
        return pd.DataFrame(
            columns=[column, "Customers", "Churned", "Churn_Rate"]
        )
    rows = customers.loc[customers[column].notna()].copy()
    grouped = rows.groupby(column, dropna=True, observed=True).agg(
        Customers=("Account_Id", "nunique"),
        Churned=("Churn_Status", lambda values: values.eq("Churned").sum()),
    )
    grouped["Churn_Rate"] = grouped["Churned"].div(
        grouped["Customers"].replace(0, pd.NA)
    )
    return grouped.reset_index().sort_values(
        ["Churn_Rate", "Customers"], ascending=[False, False]
    )


def monthly_churn_events(tables):
    events = tables.get("churn_events")
    if (
        not isinstance(events, pd.DataFrame)
        or "Churn_date_clean" not in events.columns
        or "Account_Id" not in events.columns
    ):
        return pd.DataFrame(columns=["Month", "Customers"])
    rows = events.dropna(subset=["Churn_date_clean"]).copy()
    if "Is_Reactivation" in rows.columns:
        reactivation = normalize_boolean_series(
            rows["Is_Reactivation"], "Is_Reactivation"
        ).fillna(False)
        rows = rows.loc[~reactivation]
    rows["Month"] = pd.to_datetime(rows["Churn_date_clean"]).dt.to_period(
        "M"
    ).dt.to_timestamp()
    return (
        rows.groupby("Month")["Account_Id"]
        .nunique()
        .rename("Customers")
        .reset_index()
        .sort_values("Month")
    )


def cohort_retention(customers):
    if (
        "signup_Date_clean" not in customers.columns
        or customers["signup_Date_clean"].isna().all()
    ):
        return pd.DataFrame(columns=["Signup_Month", "Retention_Rate"])
    rows = customers.dropna(subset=["signup_Date_clean"]).copy()
    rows["Signup_Month"] = pd.to_datetime(
        rows["signup_Date_clean"]
    ).dt.to_period("M").dt.to_timestamp()
    rows = rows.loc[rows["Churn_Status"].ne("Unknown")]
    summary = rows.groupby("Signup_Month").agg(
        Customers=("Account_Id", "nunique"),
        Retained=("Churn_Status", lambda values: values.eq("Not churned").sum()),
    )
    summary["Retention_Rate"] = summary["Retained"].div(
        summary["Customers"].replace(0, pd.NA)
    )
    return summary.reset_index().sort_values("Signup_Month")


def active_subscription_rows(tables, customers):
    subscriptions = tables.get("subscriptions")
    if (
        not isinstance(subscriptions, pd.DataFrame)
        or "Subscription_Status_Check" not in subscriptions.columns
        or "Mrr_Amount" not in subscriptions.columns
    ):
        return pd.DataFrame()

    rows = subscriptions.drop_duplicates(
        subset=["Subscription_Id"]
        if "Subscription_Id" in subscriptions.columns
        else None
    ).copy()
    status = rows["Subscription_Status_Check"].astype("string").str.strip().str.lower()
    rows = rows.loc[status.eq("likely active - verify")]
    non_churned_ids = set(
        customers.loc[
            customers["Churn_Status"].eq("Not churned"), "Account_Id"
        ]
    )
    rows = rows.loc[rows["Account_Id"].isin(non_churned_ids)].copy()
    if "Start_Date_New" in rows.columns:
        rows = rows.sort_values("Start_Date_New", na_position="first")
    return rows.drop_duplicates("Account_Id", keep="last")


def churned_subscription_rows(tables, customers=None):
    subscriptions = tables.get("subscriptions")
    if (
        not isinstance(subscriptions, pd.DataFrame)
        or "Subscription_Status_Check" not in subscriptions.columns
    ):
        return pd.DataFrame()
    rows = subscriptions.copy()
    status = rows["Subscription_Status_Check"].astype("string").str.strip().str.lower()
    rows = rows.loc[status.eq("churned")]
    if customers is not None and "Churn_Status" in customers.columns:
        churned_accounts = set(
            customers.loc[
                customers["Churn_Status"].eq("Churned"), "Account_Id"
            ]
        )
        rows = rows.loc[rows["Account_Id"].isin(churned_accounts)]
    order_column = next(
        (
            column
            for column in ("Start_Date_New", "End_Date_New")
            if column in rows.columns
        ),
        None,
    )
    if order_column:
        rows = rows.sort_values(order_column, na_position="first")
    return rows.drop_duplicates("Account_Id", keep="last")


def feature_usage_by_customer(tables, customers):
    usage = tables.get("feature_usage")
    subscriptions = tables.get("subscriptions")
    if not isinstance(usage, pd.DataFrame) or not isinstance(
        subscriptions, pd.DataFrame
    ):
        return pd.DataFrame()
    if "Account_Id" not in usage.columns:
        mapping = subscriptions[["Subscription_Id", "Account_Id"]].drop_duplicates()
        usage = usage.merge(
            mapping,
            on="Subscription_Id",
            how="left",
            validate="many_to_one",
        )
    dimensions = customers[
        ["Account_Id", "Churn_Status", "Industry", "Country", "Plan_Tier"]
    ].copy()
    return usage.merge(
        dimensions,
        on="Account_Id",
        how="inner",
        validate="many_to_one",
    )


def satisfaction_column(support):
    if "Satisfaction_Score_clean" in support.columns:
        return "Satisfaction_Score_clean"
    if "Satisfaction_Score" in support.columns:
        return "Satisfaction_Score"
    return None


def as_numeric(series):
    return pd.to_numeric(series, errors="coerce")
