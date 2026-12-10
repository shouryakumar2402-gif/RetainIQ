from html import escape

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard_data import (
    active_subscription_rows,
    as_numeric,
    build_customer_directory,
    churn_by_group,
    churned_subscription_rows,
    churned_subscription_rows,
    cohort_retention,
    feature_usage_by_customer,
    monthly_churn_events,
    satisfaction_column,
    select_cohort,
)


BG = "#0b1020"
SURFACE = "#121a2b"
SURFACE_ALT = "#182338"
TEXT = "#eef3fc"
MUTED = "#93a0b7"
GRID = "rgba(148, 163, 184, 0.14)"
ACCENT = "#8b9cff"
CYAN = "#5cd6d0"
GREEN = "#49d6a3"
RED = "#ff7585"
AMBER = "#f3bb64"
VIOLET = "#b39aff"

_PLOTLY_CONFIG = {
    "displayModeBar": False,
    "responsive": True,
    "scrollZoom": False,
}


def _inject_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
        :root {
          --ri-bg: #0b1020; --ri-panel: #121a2b; --ri-panel-2: #182338;
          --ri-border: rgba(148,163,184,.14); --ri-text: #eef3fc;
          --ri-muted: #93a0b7; --ri-accent: #8b9cff; --ri-green: #49d6a3;
        }
        html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
        .stApp { color: var(--ri-text); background:
          radial-gradient(ellipse at 74% -10%, rgba(108,124,255,.13), transparent 38%),
          linear-gradient(145deg, #0b1020 0%, #0b1120 52%, #0d1424 100%); }
        [data-testid="stHeader"] { background: rgba(11,16,32,.88); }
        [data-testid="stSidebar"] {
          background: linear-gradient(180deg, #0d1423 0%, #101827 100%);
          border-right: 1px solid var(--ri-border);
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--ri-muted); }
        .block-container { max-width: 1540px; padding-top: 2rem; padding-bottom: 3rem; }
        h1, h2, h3 { font-family: 'Manrope', sans-serif !important; color: var(--ri-text); letter-spacing: -.035em; }
        h1 { font-size: clamp(2rem, 3.5vw, 2.8rem) !important; font-weight: 800 !important; }
        h2 { font-size: 1.38rem !important; font-weight: 700 !important; }
        h3 { font-size: 1.05rem !important; font-weight: 700 !important; }
        [data-testid="stMetric"] {
          min-height: 150px; padding: 1.05rem 1.15rem; border-radius: 17px;
          border: 1px solid var(--ri-border);
          background: linear-gradient(145deg, rgba(24,35,56,.96), rgba(17,26,43,.96));
          box-shadow: 0 15px 40px rgba(0,0,0,.12);
          transition: transform .18s ease, border-color .18s ease;
        }
        [data-testid="stMetric"]:hover { transform: translateY(-2px); border-color: rgba(139,156,255,.4); }
        [data-testid="stMetricLabel"] p { color: var(--ri-muted) !important; font-size: .82rem !important; font-weight: 600; }
        [data-testid="stMetricValue"] { color: var(--ri-text) !important; font-family: 'Manrope', sans-serif; font-size: 1.8rem !important; font-weight: 800; }
        [data-testid="stMetricDelta"] { font-size: .78rem !important; }
        div[data-testid="stPlotlyChart"] {
          border-radius: 17px; border: 1px solid var(--ri-border);
          background: linear-gradient(145deg, rgba(20,29,47,.88), rgba(16,24,40,.88));
          padding: .5rem .55rem;
        }
        div[data-testid="stDataFrame"], [data-testid="stTable"] {
          border: 1px solid var(--ri-border); border-radius: 14px; overflow: hidden;
        }
        .ri-eyebrow { color: var(--ri-accent); font-weight: 700; font-size: .72rem; text-transform: uppercase; letter-spacing: .14em; }
        .ri-subtitle { color: var(--ri-muted); margin-top: -.5rem; margin-bottom: 1.25rem; }
        .ri-card {
          border: 1px solid var(--ri-border); border-radius: 16px; padding: 1.1rem 1.2rem;
          background: linear-gradient(145deg, rgba(24,35,56,.9), rgba(17,26,43,.95));
          height: 100%; margin-bottom: .65rem;
        }
        .ri-card h4 { margin: .45rem 0 .4rem; color: var(--ri-text); font-size: 1rem; }
        .ri-card p { color: var(--ri-muted); margin: 0; font-size: .88rem; line-height: 1.55; }
        .ri-card .impact { color: var(--ri-green); font-size: .8rem; font-weight: 700; margin-top: .75rem; }
        .ri-banner { border: 1px solid rgba(139,156,255,.22); border-radius: 16px; padding: 1.1rem 1.25rem; background: linear-gradient(110deg, rgba(108,124,255,.13), rgba(92,214,208,.055)); color: var(--ri-text); margin: .8rem 0 1.2rem; }
        .ri-brand { font-family:'Manrope',sans-serif; font-weight:800; letter-spacing:-.04em; font-size:1.55rem; color:var(--ri-text); }
        .ri-brand span { color:var(--ri-accent); }
        .ri-small { color:var(--ri-muted); font-size:.8rem; }
        hr { border-color: var(--ri-border) !important; }
        button[kind="primary"] { border-radius: 10px !important; }
        [data-testid="stSelectbox"] label, [data-testid="stMultiSelect"] label,
        [data-testid="stDateInput"] label, [data-testid="stTextInput"] label { color: var(--ri-muted) !important; }
        @media (max-width: 768px) {
          .block-container { padding: 1.2rem .9rem 2rem; }
          [data-testid="stMetric"] { min-height: 122px; padding: .85rem; }
          [data-testid="stMetricValue"] { font-size: 1.45rem !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _format_money(value):
    if value is None or pd.isna(value):
        return "—"
    value = float(value)
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if abs(value) >= 10_000:
        return f"${value / 1_000:.1f}K"
    return f"${value:,.0f}"


def _plot_layout(fig, title=None, height=330, show_legend=True):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT), x=0.025, y=0.97),
        height=height,
        margin=dict(l=12, r=16, t=48 if title else 22, b=14),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color=MUTED, size=11),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color=MUTED, size=10),
        ),
        showlegend=show_legend,
        hoverlabel=dict(
            bgcolor="#182338",
            bordercolor="rgba(139,156,255,.45)",
            font=dict(color=TEXT, family="DM Sans, sans-serif"),
        ),
        transition=dict(duration=350, easing="cubic-in-out"),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=GRID,
        tickfont=dict(color=MUTED),
        title=None,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=GRID,
        zeroline=False,
        linecolor=GRID,
        tickfont=dict(color=MUTED),
        title=None,
    )
    return fig


def _empty_chart(title, detail="No data available for the selected filters."):
    fig = go.Figure()
    fig.add_annotation(
        text=detail,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=MUTED, size=13),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _plot_layout(fig, title, height=300, show_legend=False)


def _render(fig, key):
    st.plotly_chart(
        fig,
        width="stretch",
        config=_PLOTLY_CONFIG,
        key=key,
    )


def _format_rate(value):
    return "—" if pd.isna(value) else f"{value:.1%}"


def _insight_card(icon, title, explanation, impact, action):
    title = escape(str(title))
    explanation = escape(str(explanation))
    impact = escape(str(impact))
    action = escape(str(action))
    st.markdown(
        f"""
        <div class="ri-card">
          <div class="ri-eyebrow">{icon} &nbsp; DATA-LED INSIGHT</div>
          <h4>{title}</h4>
          <p>{explanation}</p>
          <div class="impact">{impact}</div>
          <p style="margin-top:.45rem"><strong>Suggested action:</strong> {action}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _filter_values(series):
    if series is None:
        return []
    return sorted(
        str(value)
        for value in series.dropna().unique()
        if str(value).strip()
    )


def _global_filters(customers):
    st.sidebar.markdown(
        '<div class="ri-brand">Retain<span>IQ</span></div>',
        unsafe_allow_html=True,
    )
    st.sidebar.caption("CUSTOMER INTELLIGENCE")
    st.sidebar.divider()
    page = st.sidebar.radio(
        "Workspace",
        [
            "Executive Overview",
            "Churn Analysis",
            "Revenue & Subscriptions",
            "Feature Usage",
            "Support Analytics",
            "Customer Directory",
        ],
        label_visibility="visible",
    )
    st.sidebar.divider()
    st.sidebar.markdown("#### Global filters")

    date_range = None
    if (
        "signup_Date_clean" in customers.columns
        and customers["signup_Date_clean"].notna().any()
    ):
        minimum = customers["signup_Date_clean"].min().date()
        maximum = customers["signup_Date_clean"].max().date()
        if minimum == maximum:
            date_range = (minimum, maximum)
            st.sidebar.caption(f"Signup dates: {minimum:%b %d, %Y}")
        else:
            date_range = st.sidebar.date_input(
                "Account signup date",
                value=(minimum, maximum),
                min_value=minimum,
                max_value=maximum,
                help="Filters the customer cohort by signup date.",
            )

    plans = _filter_values(customers.get("Plan_Tier"))
    regions = _filter_values(customers.get("Country"))
    segments = _filter_values(customers.get("Industry"))
    statuses = _filter_values(customers.get("Churn_Status"))

    selected_plans = st.sidebar.multiselect(
        "Subscription plan", plans, default=plans, placeholder="All plans"
    )
    selected_regions = st.sidebar.multiselect(
        "Region", regions, default=regions, placeholder="All regions"
    )
    selected_segments = st.sidebar.multiselect(
        "Customer segment", segments, default=segments, placeholder="All segments"
    )
    selected_statuses = st.sidebar.multiselect(
        "Customer status", statuses, default=statuses, placeholder="All statuses"
    )

    st.sidebar.divider()
    st.sidebar.markdown(
        '<div class="ri-small">◉ &nbsp; MySQL · Live schema<br>◷ &nbsp; Data refreshed every 5 min</div>',
        unsafe_allow_html=True,
    )
    return page, {
        "date_range": date_range,
        "plans": selected_plans,
        "regions": selected_regions,
        "segments": selected_segments,
        "statuses": selected_statuses,
    }


def _kpi_row(customers, tables):
    total = customers["Account_Id"].nunique()
    churned = int(customers["Churn_Status"].eq("Churned").sum())
    active = int(customers["Churn_Status"].eq("Not churned").sum())
    known = active + churned
    churn_rate = churned / known if known else np.nan
    retention = active / known if known else np.nan
    active_subscriptions = active_subscription_rows(tables, customers)
    mrr_available = (
        isinstance(active_subscriptions, pd.DataFrame)
        and "Mrr_Amount" in active_subscriptions.columns
        and not active_subscriptions.empty
    )
    mrr = (
        as_numeric(active_subscriptions["Mrr_Amount"]).sum()
        if mrr_available
        else None
    )

    if "Account_Tenure_Days" in customers.columns:
        lifetime = customers["Account_Tenure_Days"].dropna().mean()
    else:
        lifetime = np.nan

    metrics = [
        ("Total customers", f"{total:,}", None),
        ("Active customers", f"{active:,}", "Churn_Status"),
        ("Churned customers", f"{churned:,}", "Churn_Status"),
        ("Customer churn rate", _format_rate(churn_rate), "Churn_Status"),
        ("Retention rate", _format_rate(retention), "Churn_Status"),
    ]
    if mrr_available:
        metrics.append(("MRR · likely active", _format_money(mrr), None))
    if pd.notna(lifetime):
        metrics.append(("Avg. account tenure", f"{lifetime / 30.44:.1f} mo", None))

    for start in range(0, len(metrics), 3):
        row = metrics[start : start + 3]
        columns = st.columns(len(row))
        for column, (label, value, _) in zip(columns, row):
            with column:
                st.metric(
                    label,
                    value,
                    help="Calculated from the currently filtered customer cohort.",
                )


def _distribution_chart(customers):
    values = customers["Churn_Status"].value_counts().reindex(
        ["Not churned", "Churned"], fill_value=0
    )
    if values.sum() == 0:
        return _empty_chart("Customer status mix")
    fig = go.Figure(
        go.Pie(
            labels=["Not churned", "Churned"],
            values=values.values,
            hole=0.74,
            sort=False,
            marker=dict(colors=[GREEN, RED], line=dict(color=SURFACE, width=4)),
            textinfo="none",
            hovertemplate="<b>%{label}</b><br>%{value:,} customers · %{percent}<extra></extra>",
        )
    )
    fig.add_annotation(
        text=f"<b>{values.sum():,}</b><br><span style='font-size:11px'>customers</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(color=TEXT, size=20),
    )
    return _plot_layout(fig, "Customer status mix", height=330, show_legend=True)


def _line_chart(frame, x, y, title, color=ACCENT, y_as_percent=False):
    if frame.empty or x not in frame or y not in frame:
        return _empty_chart(title)
    fig = px.line(
        frame,
        x=x,
        y=y,
        markers=True,
        color_discrete_sequence=[color],
        custom_data=[y],
    )
    fig.update_traces(
        line=dict(width=3, shape="spline", smoothing=0.65),
        marker=dict(size=6, color=color, line=dict(width=2, color=SURFACE)),
        fill="tozeroy",
        fillcolor="rgba(139,156,255,.08)" if color == ACCENT else "rgba(92,214,208,.08)",
        hovertemplate="%{x|%b %Y}<br><b>%{y:,.0%}</b><extra></extra>"
        if y_as_percent
        else "%{x|%b %Y}<br><b>%{y:,.0f}</b><extra></extra>",
    )
    if y_as_percent:
        fig.update_yaxes(tickformat=".0%")
    return _plot_layout(fig, title)


def _bar_chart(frame, x, y, title, color=ACCENT, percent=False):
    if frame.empty or x not in frame or y not in frame:
        return _empty_chart(title)
    rows = frame.sort_values(y, ascending=True)
    fig = px.bar(
        rows,
        x=y,
        y=x,
        orientation="h",
        color_discrete_sequence=[color],
    )
    fig.update_traces(
        marker=dict(
            color=color,
            line=dict(width=0),
            cornerradius=7,
        ),
        hovertemplate=(
            "%{y}<br><b>%{x:.1%}</b><extra></extra>"
            if percent
            else "%{y}<br><b>%{x:,.0f}</b><extra></extra>"
        ),
    )
    if percent:
        fig.update_xaxes(tickformat=".0%")
    return _plot_layout(fig, title, height=max(300, min(520, len(rows) * 42 + 80)), show_legend=False)


def _category_mix(customers, column, title, color=ACCENT):
    if column not in customers.columns or customers.empty:
        return _empty_chart(title)
    frame = (
        customers[column]
        .fillna("Unknown")
        .value_counts()
        .rename_axis(column)
        .reset_index(name="Customers")
        .sort_values("Customers")
    )
    if frame.empty:
        return _empty_chart(title)
    fig = px.bar(
        frame,
        x="Customers",
        y=column,
        orientation="h",
        color_discrete_sequence=[color],
    )
    fig.update_traces(
        marker=dict(color=color, cornerradius=7),
        hovertemplate="%{y}<br><b>%{x:,} customers</b><extra></extra>",
    )
    return _plot_layout(
        fig, title, height=max(300, min(480, len(frame) * 40 + 80)), show_legend=False
    )


def _monthly_cohort_growth(customers):
    if "signup_Date_clean" not in customers.columns:
        return pd.DataFrame(columns=["Month", "Customers"])
    rows = customers.dropna(subset=["signup_Date_clean"]).copy()
    if rows.empty:
        return pd.DataFrame(columns=["Month", "Customers"])
    rows["Month"] = pd.to_datetime(rows["signup_Date_clean"]).dt.to_period(
        "M"
    ).dt.to_timestamp()
    return (
        rows.groupby("Month")["Account_Id"]
        .nunique()
        .rename("Customers")
        .reset_index()
        .sort_values("Month")
    )


def _monthly_revenue(tables, customers):
    rows = active_subscription_rows(tables, customers)
    if "Start_Date_New" not in rows or "Mrr_Amount" not in rows:
        return pd.DataFrame(columns=["Month", "MRR"])
    rows = rows.dropna(subset=["Start_Date_New", "Mrr_Amount"])
    if rows.empty:
        return pd.DataFrame(columns=["Month", "MRR"])
    rows["Month"] = pd.to_datetime(rows["Start_Date_New"]).dt.to_period(
        "M"
    ).dt.to_timestamp()
    revenue = as_numeric(rows["Mrr_Amount"])
    rows = rows.loc[revenue.notna()].copy()
    rows["MRR"] = revenue.loc[revenue.notna()]
    return (
        rows.groupby("Month")["MRR"]
        .sum()
        .reset_index()
        .sort_values("Month")
    )


def _render_insights(customers, tables):
    st.markdown("## Business insights")
    st.caption("Computed from the current filter selection. Associations are descriptive, not causal.")

    highest_plan = churn_by_group(customers, "Plan_Tier")
    highest_industry = churn_by_group(customers, "Industry")
    highest_region = churn_by_group(customers, "Country")
    insights = []

    if (
        not highest_plan.empty
        and highest_plan.iloc[0]["Customers"] >= 5
        and highest_plan.iloc[0]["Churned"] > 0
    ):
        row = highest_plan.iloc[0]
        insights.append(
            (
                "◉",
                f"{row['Plan_Tier']} has the highest observed churn",
                f"{row['Churned']:,} of {row['Customers']:,} customers in this plan are marked churned.",
                f"{_format_rate(row['Churn_Rate'])} account churn rate",
                "Review plan-level renewal, onboarding, and support patterns.",
            )
        )
    if (
        not highest_industry.empty
        and highest_industry.iloc[0]["Customers"] >= 5
        and highest_industry.iloc[0]["Churned"] > 0
    ):
        row = highest_industry.iloc[0]
        insights.append(
            (
                "↗",
                f"{row['Industry']} is the highest-churn segment",
                f"{row['Churned']:,} of {row['Customers']:,} accounts are marked churned.",
                f"{_format_rate(row['Churn_Rate'])} account churn rate",
                "Compare engagement and service experience for this segment.",
            )
        )
    if (
        not highest_region.empty
        and highest_region.iloc[0]["Customers"] >= 5
        and highest_region.iloc[0]["Churned"] > 0
    ):
        row = highest_region.iloc[0]
        insights.append(
            (
                "⌖",
                f"{row['Country']} has the highest observed churn rate",
                f"{row['Churned']:,} of {row['Customers']:,} accounts are marked churned.",
                f"{_format_rate(row['Churn_Rate'])} account churn rate",
                "Check whether support coverage or plan mix differs by region.",
            )
        )

    usage_rows = feature_usage_by_customer(tables, customers)
    if (
        not usage_rows.empty
        and "Usage_Count" in usage_rows
        and "Churn_Status" in usage_rows
    ):
        usage_rows["Usage_Count"] = as_numeric(usage_rows["Usage_Count"])
        usage_compare = usage_rows.groupby("Churn_Status")["Usage_Count"].mean()
        if {"Churned", "Not churned"}.issubset(usage_compare.index):
            churned_usage = usage_compare["Churned"]
            retained_usage = usage_compare["Not churned"]
            insights.append(
                (
                    "✳",
                    "Usage differs across customer outcomes",
                    "Average recorded usage events per customer differ between churned and not-churned groups.",
                    f"{churned_usage:,.1f} vs {retained_usage:,.1f} avg. events",
                    "Investigate the relationship; this comparison does not imply causation.",
                )
            )

    support = tables.get("support_tickets")
    score_column = satisfaction_column(support) if isinstance(support, pd.DataFrame) else None
    if isinstance(support, pd.DataFrame) and score_column:
        score = as_numeric(support[score_column]).dropna()
        if not score.empty:
            mean_score = score.mean()
            insights.append(
                (
                    "♡",
                    "Customer feedback is available",
                    f"{len(score):,} support tickets have a recorded satisfaction score.",
                    f"{mean_score:.2f} / 5 average",
                    "Review low-scoring tickets alongside their resolution context.",
                )
            )
            low_scores = int(score.lt(3.5).sum())
            if low_scores:
                insights.append(
                    (
                        "!",
                        "Low support ratings need review",
                        f"{low_scores:,} tickets have a satisfaction score below 3.5 out of 5.",
                        f"{low_scores:,} low-rated tickets",
                        "Review resolution notes and recurring issue themes.",
                    )
                )

    churned_subscriptions = churned_subscription_rows(tables, customers)
    if (
        not churned_subscriptions.empty
        and "Mrr_Amount" in churned_subscriptions.columns
    ):
        churned_mrr = as_numeric(churned_subscriptions["Mrr_Amount"]).sum()
        if pd.notna(churned_mrr) and churned_mrr > 0:
            insights.append(
                (
                    "$",
                    "Revenue on churned subscriptions",
                    "This is the sum of MRR amounts recorded on subscriptions marked churned; it is not a forecast of future loss.",
                    _format_money(churned_mrr),
                    "Reconcile subscription status and effective end dates before using this as a revenue-at-risk estimate.",
                )
            )

    if not insights:
        _insight_card(
            "◌",
            "Not enough data for a reliable insight",
            "Broaden the filters or load more account, subscription, and support records.",
            "No segment comparisons shown",
            "Adjust filters to explore the available cohort.",
        )
        return

    columns = st.columns(min(3, len(insights)))
    for index, insight in enumerate(insights):
        with columns[index % len(columns)]:
            _insight_card(*insight)


def render_dashboard(tables):
    _inject_styles()
    customers = build_customer_directory(tables)
    page, filters = _global_filters(customers)
    selected_customers, selected_tables = select_cohort(tables, customers, filters)

    st.markdown('<div class="ri-eyebrow">CUSTOMER INTELLIGENCE · LIVE ANALYTICS</div>', unsafe_allow_html=True)
    st.title(page)
    st.markdown(
        '<div class="ri-subtitle">A clear view of retention, recurring revenue, and customer experience.</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        f"Cohort · {len(selected_customers):,} accounts  ·  "
        f"Source · MySQL  ·  Period · "
        f"{selected_customers['signup_Date_clean'].min().strftime('%b %Y') if 'signup_Date_clean' in selected_customers and selected_customers['signup_Date_clean'].notna().any() else 'All available dates'} "
        f"– {selected_customers['signup_Date_clean'].max().strftime('%b %Y') if 'signup_Date_clean' in selected_customers and selected_customers['signup_Date_clean'].notna().any() else ''}"
    )
    if selected_customers.empty:
        st.info("No customers match the selected filters. Expand the filters to see available data.")
        return

    if page == "Executive Overview":
        _kpi_row(selected_customers, selected_tables)
        st.markdown("<br>", unsafe_allow_html=True)

        left, right = st.columns([1.55, 1])
        with left:
            churn_trend = monthly_churn_events(selected_tables)
            _render(
                _line_chart(
                    churn_trend,
                    "Month",
                    "Customers",
                    "Monthly churn events · unique accounts",
                    RED,
                ),
                "overview_churn_trend",
            )
        with right:
            _render(_distribution_chart(selected_customers), "overview_status_mix")

        left, right = st.columns(2)
        with left:
            cohort = cohort_retention(selected_customers)
            _render(
                _line_chart(
                    cohort,
                    "Signup_Month",
                    "Retention_Rate",
                    "Cohort retention · observed status",
                    CYAN,
                    y_as_percent=True,
                ),
                "overview_retention",
            )
        with right:
            revenue = _monthly_revenue(selected_tables, selected_customers)
            if revenue.empty:
                _render(_empty_chart("Subscription MRR by start month", "No status-labeled MRR is available for this cohort."), "overview_mrr_empty")
            else:
                fig = px.area(
                    revenue,
                    x="Month",
                    y="MRR",
                    color_discrete_sequence=[VIOLET],
                )
                fig.update_traces(
                    line=dict(width=2.5),
                    fillcolor="rgba(179,154,255,.15)",
                    hovertemplate="%{x|%b %Y}<br><b>$%{y:,.0f}</b><extra></extra>",
                )
                fig.update_yaxes(tickprefix="$", separatethousands=True)
                _render(_plot_layout(fig, "Current-status subscription MRR by start month"), "overview_mrr")

        left, right = st.columns(2)
        with left:
            _render(_category_mix(selected_customers, "Plan_Tier", "Customers by subscription plan", ACCENT), "overview_plans")
        with right:
            _render(_category_mix(selected_customers, "Country", "Customers by region", CYAN), "overview_regions")
        growth = _monthly_cohort_growth(selected_customers)
        _render(
            _line_chart(
                growth,
                "Month",
                "Customers",
                "New customer accounts by signup month",
                ACCENT,
            ),
            "overview_growth",
        )
        _render_insights(selected_customers, selected_tables)

    elif page == "Churn Analysis":
        _kpi_row(selected_customers, selected_tables)
        left, right = st.columns(2)
        with left:
            trend = monthly_churn_events(selected_tables)
            _render(_line_chart(trend, "Month", "Customers", "Monthly churn events · unique accounts", RED), "churn_monthly")
        with right:
            plan = churn_by_group(selected_customers, "Plan_Tier")
            _render(_bar_chart(plan, "Plan_Tier", "Churn_Rate", "Churn rate by subscription plan", RED, percent=True), "churn_plans")
        left, right = st.columns(2)
        with left:
            segment = churn_by_group(selected_customers, "Industry")
            _render(_bar_chart(segment, "Industry", "Churn_Rate", "Churn rate by industry segment", AMBER, percent=True), "churn_segments")
        with right:
            region = churn_by_group(selected_customers, "Country")
            _render(_bar_chart(region, "Country", "Churn_Rate", "Churn rate by region", VIOLET, percent=True), "churn_regions")

        if "Account_Tenure_Days" in selected_customers.columns:
            tenure = selected_customers.dropna(subset=["Account_Tenure_Days"]).copy()
            if not tenure.empty:
                tenure["Tenure band"] = pd.cut(
                    tenure["Account_Tenure_Days"],
                    bins=[-1, 90, 180, 365, 730, np.inf],
                    labels=["0–3 mo", "3–6 mo", "6–12 mo", "1–2 yr", "2+ yr"],
                )
                tenure_churn = churn_by_group(tenure, "Tenure band")
                _render(_bar_chart(tenure_churn, "Tenure band", "Churn_Rate", "Churn by account tenure", RED, percent=True), "churn_tenure")
        st.markdown("### Highest-churn segments")
        ranked = churn_by_group(selected_customers, "Industry")
        if not ranked.empty:
            ranked["Churn_Rate"] = ranked["Churn_Rate"].map(_format_rate)
            ranked = ranked.rename(columns={"Industry": "Segment", "Customers": "Accounts"})
            st.dataframe(ranked, width="stretch", hide_index=True)
        _render_insights(selected_customers, selected_tables)

    elif page == "Revenue & Subscriptions":
        _kpi_row(selected_customers, selected_tables)
        active_rows = active_subscription_rows(selected_tables, selected_customers)
        churned_rows = churned_subscription_rows(
            selected_tables, selected_customers
        )
        active_mrr = (
            as_numeric(active_rows["Mrr_Amount"]).sum()
            if not active_rows.empty and "Mrr_Amount" in active_rows
            else np.nan
        )
        lost_mrr = (
            as_numeric(churned_rows["Mrr_Amount"]).sum()
            if not churned_rows.empty and "Mrr_Amount" in churned_rows
            else np.nan
        )

        metrics = st.columns(4)
        active_arr = (
            as_numeric(active_rows["Arr_Amount"]).sum()
            if not active_rows.empty and "Arr_Amount" in active_rows
            else np.nan
        )
        metrics[0].metric("MRR · likely active", _format_money(active_mrr))
        metrics[1].metric("ARR · likely active", _format_money(active_arr))
        metrics[2].metric("MRR · churned status", _format_money(lost_mrr))
        metrics[3].metric("Accounts with likely-active subscription", f"{len(active_rows):,}")
        left, right = st.columns(2)
        with left:
            revenue = _monthly_revenue(selected_tables, selected_customers)
            if revenue.empty:
                _render(_empty_chart("Subscription MRR by start month", "No usable start dates and revenue values in the filtered subscriptions."), "revenue_trend_empty")
            else:
                fig = px.area(revenue, x="Month", y="MRR", color_discrete_sequence=[VIOLET])
                fig.update_traces(fillcolor="rgba(179,154,255,.15)", hovertemplate="%{x|%b %Y}<br><b>$%{y:,.0f}</b><extra></extra>")
                fig.update_yaxes(tickprefix="$", separatethousands=True)
                _render(_plot_layout(fig, "Current-status subscription MRR by start month"), "revenue_trend")
        with right:
            plan_revenue = active_rows.copy()
            if not plan_revenue.empty and "Plan_Tier" in plan_revenue:
                plan_revenue["Mrr_Amount"] = as_numeric(plan_revenue["Mrr_Amount"])
                summary = plan_revenue.groupby("Plan_Tier", as_index=False)["Mrr_Amount"].sum()
                _render(_bar_chart(summary, "Plan_Tier", "Mrr_Amount", "MRR by plan · likely active", CYAN), "revenue_plan")
            else:
                _render(_empty_chart("MRR by plan · likely active"), "revenue_plan_empty")
        st.markdown("### Subscription status")
        subs = selected_tables.get("subscriptions")
        if isinstance(subs, pd.DataFrame) and "Subscription_Status_Check" in subs:
            summary = (
                subs.groupby("Subscription_Status_Check")
                .agg(Subscriptions=("Subscription_Id", "nunique"))
                .reset_index()
            )
            fig = px.bar(summary, x="Subscription_Status_Check", y="Subscriptions", color="Subscription_Status_Check", color_discrete_sequence=[GREEN, RED])
            fig.update_traces(hovertemplate="%{x}<br><b>%{y:,} subscriptions</b><extra></extra>")
            _render(_plot_layout(fig, "Database subscription status labels", show_legend=False), "revenue_status")
        else:
            st.info("Subscription status is unavailable in this database.")
        st.info("Renewal trends are omitted: no renewal-date column is present in the inspected schema.")
        st.caption("“Likely Active - Verify” is the database’s status label. Revenue sums use the latest status-labeled subscription per account and are not confirmed active revenue or a forecast.")

    elif page == "Feature Usage":
        usage = feature_usage_by_customer(selected_tables, selected_customers)
        if usage.empty:
            st.info("Feature usage data is unavailable for this filtered cohort.")
            return
        usage_col = "Usage_Count" if "Usage_Count" in usage else None
        if usage_col is None:
            st.warning("The feature usage table has no Usage_Count column.")
            return
        usage[usage_col] = as_numeric(usage[usage_col])
        total_events = usage[usage_col].sum(min_count=1)
        metrics = st.columns(3)
        metrics[0].metric("Usage records", f"{len(usage):,}")
        metrics[1].metric("Recorded usage events", f"{total_events:,.0f}" if pd.notna(total_events) else "—")
        metrics[2].metric("Distinct features", f"{usage['Feature_Name'].nunique():,}" if "Feature_Name" in usage else "—")
        left, right = st.columns(2)
        if "Feature_Name" in usage:
            feature_summary = usage.groupby("Feature_Name", as_index=False)[usage_col].sum().sort_values(usage_col, ascending=False)
            with left:
                _render(_bar_chart(feature_summary.head(12), "Feature_Name", usage_col, "Most frequently used features", ACCENT), "feature_top")
            with right:
                _render(_bar_chart(feature_summary.tail(12), "Feature_Name", usage_col, "Least-used features", AMBER), "feature_bottom")
            comparison = usage.groupby(["Feature_Name", "Churn_Status"], as_index=False)[usage_col].sum()
            fig = px.bar(comparison, x="Feature_Name", y=usage_col, color="Churn_Status", barmode="group", color_discrete_map={"Not churned": GREEN, "Churned": RED})
            fig.update_layout(xaxis_tickangle=-30)
            _render(_plot_layout(fig, "Feature usage by observed churn status", height=390), "feature_status")
            if "Industry" in usage:
                segment_usage = (
                    usage.groupby(["Industry", "Feature_Name"], as_index=False)[usage_col]
                    .sum()
                    .sort_values(usage_col, ascending=False)
                )
                top_industries = (
                    segment_usage.groupby("Industry")[usage_col]
                    .sum()
                    .nlargest(8)
                    .index
                )
                segment_usage = segment_usage.loc[
                    segment_usage["Industry"].isin(top_industries)
                ]
                segment_fig = px.bar(
                    segment_usage,
                    x="Feature_Name",
                    y=usage_col,
                    color="Industry",
                    barmode="group",
                    color_discrete_sequence=[ACCENT, CYAN, VIOLET, AMBER, GREEN, RED],
                )
                segment_fig.update_layout(xaxis_tickangle=-25)
                _render(
                    _plot_layout(
                        segment_fig,
                        "Feature adoption by industry segment · top 8",
                        height=390,
                    ),
                    "feature_segment_adoption",
                )
            st.caption("Differences are descriptive associations only; usage events are summed at the feature level.")

    elif page == "Support Analytics":
        support = selected_tables.get("support_tickets")
        if not isinstance(support, pd.DataFrame) or support.empty:
            st.info("Support ticket data is unavailable for this filtered cohort.")
            return
        score_column = satisfaction_column(support)
        score = as_numeric(support[score_column]).dropna() if score_column else pd.Series(dtype=float)
        metrics = st.columns(4)
        metrics[0].metric("Support tickets", f"{len(support):,}")
        metrics[1].metric("Customers with tickets", f"{support['Account_Id'].nunique():,}" if "Account_Id" in support else "—")
        metrics[2].metric("Avg. satisfaction", f"{score.mean():.2f} / 5" if not score.empty else "—")
        resolution = as_numeric(support["Resolution_Time_Hours"]).dropna() if "Resolution_Time_Hours" in support else pd.Series(dtype=float)
        metrics[3].metric("Avg. resolution", f"{resolution.mean():.1f} hrs" if not resolution.empty else "—")
        left, right = st.columns(2)
        with left:
            date_col = "Submitted_at_New" if "Submitted_at_New" in support else None
            if date_col and support[date_col].notna().any():
                monthly = support.dropna(subset=[date_col]).copy()
                monthly["Month"] = pd.to_datetime(monthly[date_col]).dt.to_period("M").dt.to_timestamp()
                monthly = monthly.groupby("Month")["Ticket_Id"].nunique().rename("Tickets").reset_index()
                _render(_line_chart(monthly, "Month", "Tickets", "Monthly support ticket volume", CYAN), "support_trend")
            else:
                _render(_empty_chart("Monthly support ticket volume"), "support_trend_empty")
        with right:
            if "Priority" in support:
                priority = support["Priority"].value_counts().rename_axis("Priority").reset_index(name="Tickets")
                _render(_bar_chart(priority, "Priority", "Tickets", "Tickets by priority", AMBER), "support_priority")
            else:
                _render(_empty_chart("Tickets by priority"), "support_priority_empty")
        left, right = st.columns(2)
        with left:
            if score_column and "Churn_Status" in customers:
                satisfaction = support[["Account_Id", score_column]].copy()
                satisfaction[score_column] = as_numeric(satisfaction[score_column])
                satisfaction = satisfaction.groupby("Account_Id", as_index=False)[score_column].mean()
                satisfaction = satisfaction.merge(
                    customers[["Account_Id", "Churn_Status"]],
                    on="Account_Id",
                    how="inner",
                    validate="one_to_one",
                ).dropna(subset=[score_column])
                if not satisfaction.empty:
                    fig = px.box(satisfaction, x="Churn_Status", y=score_column, color="Churn_Status", color_discrete_map={"Not churned": GREEN, "Churned": RED}, points="outliers")
                    _render(_plot_layout(fig, "Satisfaction by observed churn status", show_legend=False), "support_satisfaction")
                else:
                    _render(_empty_chart("Satisfaction by churn status"), "support_satisfaction_empty")
            else:
                _render(_empty_chart("Satisfaction by churn status", "No numeric satisfaction field is available."), "support_satisfaction_none")
        with right:
            if "Account_Id" in support and "Resolution_Time_Hours" in support:
                by_customer = support.groupby("Account_Id").agg(
                    Tickets=("Account_Id", "size"),
                    Avg_Resolution=("Resolution_Time_Hours", "mean"),
                ).reset_index()
                by_customer = by_customer.merge(
                    customers[["Account_Id", "Churn_Status"]],
                    on="Account_Id",
                    how="inner",
                    validate="one_to_one",
                )
                fig = px.scatter(by_customer, x="Tickets", y="Avg_Resolution", color="Churn_Status", color_discrete_map={"Not churned": GREEN, "Churned": RED}, hover_data=["Account_Id"], opacity=.75)
                _render(_plot_layout(fig, "Ticket volume and resolution time", show_legend=True), "support_scatter")
            else:
                _render(_empty_chart("Ticket volume and resolution time"), "support_scatter_empty")
        if "Account_Id" in support:
            ticket_counts = (
                support.groupby("Account_Id")
                .size()
                .rename("Ticket_Count")
                .reset_index()
                .merge(
                    customers[["Account_Id", "Churn_Status"]],
                    on="Account_Id",
                    how="inner",
                    validate="one_to_one",
                )
            )
            if not ticket_counts.empty:
                tickets_fig = px.box(
                    ticket_counts,
                    x="Churn_Status",
                    y="Ticket_Count",
                    color="Churn_Status",
                    color_discrete_map={"Not churned": GREEN, "Churned": RED},
                    points="all",
                )
                _render(
                    _plot_layout(
                        tickets_fig,
                        "Ticket volume by observed churn status",
                        show_legend=False,
                    ),
                    "support_ticket_churn",
                )
        st.caption("Missing satisfaction responses remain null and are excluded from the average.")
        st.caption("A ticket-category field is not present in the inspected database schema.")

    elif page == "Customer Directory":
        st.markdown("### Customer records")
        search = st.text_input("Search customers", placeholder="Search ID, name, plan, or region")
        view = selected_customers.copy()
        if search.strip():
            searchable = [
                column
                for column in ("Account_Id", "Account_Name", "Plan_Tier", "Country", "Churn_Status")
                if column in view.columns
            ]
            match = pd.Series(False, index=view.index)
            for column in searchable:
                match |= view[column].astype("string").str.contains(
                    search.strip(), case=False, na=False, regex=False
                )
            view = view.loc[match]
        st.caption(f"{len(view):,} matching accounts")
        display_map = {
            "Account_Id": "Customer ID",
            "Account_Name": "Customer name",
            "Plan_Tier": "Plan",
            "Country": "Region",
            "Churn_Status": "Churn status",
            "Subscription_Status_Check": "Subscription status",
            "signup_Date_clean": "Signup date",
            "Start_Date_New": "Subscription start",
            "End_Date_New": "Subscription end",
            "Latest_Churn_Date": "Latest churn date",
        }
        columns = [column for column in display_map if column in view.columns]
        table = view[columns].rename(columns=display_map)
        sort_column = st.selectbox("Sort by", list(table.columns), index=0)
        ascending = st.toggle("Ascending", value=True)
        table = table.sort_values(sort_column, ascending=ascending, na_position="last")
        page_size = st.selectbox("Rows per page", [10, 25, 50, 100], index=1)
        page_count = max(1, int(np.ceil(len(table) / page_size)))
        page_number = st.number_input("Page", min_value=1, max_value=page_count, value=1, step=1)
        start = (page_number - 1) * page_size
        page_rows = table.iloc[start : start + page_size]
        st.dataframe(
            page_rows,
            width="stretch",
            hide_index=True,
            height=460,
            column_config={
                "Churn status": st.column_config.TextColumn(
                    "Churn status",
                    help="Customer-level churn status from the verified account flag.",
                )
            },
        )
        st.download_button(
            "Download filtered customers as CSV",
            data=table.to_csv(index=False).encode("utf-8"),
            file_name="retainiQ_customers.csv",
            mime="text/csv",
            width="content",
        )
        st.caption("The table is customer-grain; each Account_Id appears once. Rows are sorted before pagination.")
