# RetainIQ

RetainIQ includes a standalone browser preview and a MySQL-backed Streamlit dashboard.
The browser preview uses illustrative sample records only. The Streamlit dashboard
loads and analyzes the five `ravenstack_*` tables in `customer_churn_db`.

## Project layout

```text
RetainIQ-Frontend/
├── index.html
├── style.css
├── script.js
├── sample-data.js
├── assets/
│   ├── avatar.svg
│   └── logo.svg
└── README.md

database.py
apps/app.py
src/
├── data_processing.py
├── dashboard_data.py
└── dashboard_ui.py
requirements.txt
```

## Preview the standalone frontend

Open `RetainIQ-Frontend/index.html` in a browser. Chart.js, Lucide, Google Fonts,
and the subtle GSAP entrance effect are loaded from their public CDNs, so those
visual assets require an internet connection. If a CDN is unavailable, the data
table and dashboard shell remain usable.

The demo data is in `sample-data.js`, separate from rendering and interaction
logic in `script.js`. To pass a JSON-compatible object from an integration layer:

```js
updateDashboardData({
  customers: [
    {
      id: "AC-1001",
      name: "Example Customer",
      plan: "Growth",
      region: "Canada",
      status: "Active",
      churn: false,
      signupDate: "2025-03-14",
      mrr: 890,
      industry: "Technology",
      usage: { Analytics: 34, Automation: 20, Collaboration: 18, Integrations: 9 },
      tickets: 2,
      satisfaction: 4.5
    }
  ],
  months: ["Jan", "Feb", "Mar"],
  churnTrend: [8, 6, 5],
  retentionTrend: [86, 88, 90],
  revenueTrend: [12000, 13500, 14800],
  ticketTrend: [20, 17, 15],
  ticketSatisfaction: [4.1, 4.3, 4.5]
});
```

The standalone page is a frontend demonstration. It is not directly embedded
inside Streamlit and its sample customer records are not database findings.

## Configure MySQL

The schema was inspected before the dashboard was implemented. The database has:

- `ravenstack_accounts`: `Account_Id`, `Account_Name`, `Industry`, `Country`,
  `Referral_Source`, `Plan_Tier`, `Seats`, `Is_Trial`, `Churn_Flag`,
  `signup_Date_clean`
- `ravenstack_subscriptions`: `Subscription_Id`, `Account_Id`, `Plan_Tier`,
  `Seats`, `Mrr_Amount`, `Arr_Amount`, `Is_Trial`, `Upgrade_Flag`,
  `Downgrade_Flag`, `Churn_Flag`, `Billing_Frequency`, `Auto_Renew_Flag`,
  `Subscription_Status_Check`, `Start_Date_New`, `End_Date_New`
- `ravenstack_churn_events`: `Account_Id`, `Churn_date_clean`,
  `Is_Reactivation`, `Reason_Code`, `Refund_Amount_Usd`
- `ravenstack_feature_usage`: `Subscription_Id`, `Feature_Name`, `Usage_Count`,
  `Usage_Duration_Secs`, `Error_Count`, `usage_date_new`
- `ravenstack_support_tickets`: `Account_Id`, `Priority`,
  `Resolution_Time_Hours`, `First_Response_Time_Minutes`,
  `Satisfaction_Score_clean`, `Submitted_at_New`

Create or update the project-root `.env` file:

```text
DB_HOST=localhost
DB_PORT=3306
DB_NAME=customer_churn_db
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
```

Never commit `.env` or paste database credentials into source code. The loader
uses SQLAlchemy with the PyMySQL driver. Set `DB_USER` and `DB_PASSWORD` to a
least-privilege account that can read the five required tables. `DB_USER`
defaults to `root` for compatibility with the earlier project setup; prefer
setting a restricted MySQL account explicitly.

For Streamlit deployment, add the same settings to the app's secrets, for
example:

```toml
DB_HOST = "your-mysql-server-hostname"
DB_PORT = "3306"
DB_NAME = "customer_churn_db"
DB_USER = "your_mysql_user"
DB_PASSWORD = "your_mysql_password"
```

Do not use `localhost` for a separately hosted database: it points to the
Streamlit app's own environment. The MySQL server must accept connections from
the deployed app.

## Install and run

From the project root in PowerShell, use the same Python interpreter for package
installation and Streamlit:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

`app.py` is the project-root entry point; it runs the modular dashboard in
`apps/app.py`. You can also run the latter directly.

The application checks the database schema and reports missing required tables
or connection configuration. Streamlit caches the engine and table data; data is
refreshed after five minutes. Stop the server with `Ctrl+C`.

## Metric definitions and limitations

- Customer counts and churn rate use one record per `Account_Id` and the
  account-level `Churn_Flag`. Churn events are used for monthly event trends;
  repeated events are deduplicated to unique accounts per month, and reactivation
  rows are excluded from churn-event counts.
- Account retention is the complement of the account-level churn flag among
  accounts with known status; it is not a time-to-event survival estimate.
- The database labels `Subscription_Status_Check` as `Likely Active - Verify`
  or `Churned`. Revenue summaries use the latest status-labeled subscription
  row per account; MRR/ARR marked likely active is provisional, not verified
  active revenue. A missing end date alone is never treated as proof of activity.
- Revenue values are available in `Mrr_Amount` and `Arr_Amount`. Revenue summaries
  are sums at subscription grain. Monthly MRR visuals group current-status
  subscription MRR by start month; they are not historical month-end MRR snapshots.
- Churn events can repeat for an account; customer-level KPI counts do not count
  repeated events as additional customers.
- Satisfaction uses the database's nullable `Satisfaction_Score_clean` field.
  Null scores are excluded from averages, never converted to zero.
- Feature usage links to accounts through `Subscription_Id` in the subscription
  table. Usage/retention differences are associations, not causal findings.
- Region uses the available `Country` field. Industry is the available customer
  segmentation field. No ticket category or separate account-status column was
  found, so those analyses are not fabricated.
- The data does not provide a prediction observation date and future label
  horizon. Churn summaries are retrospective, not validated forecasts.
