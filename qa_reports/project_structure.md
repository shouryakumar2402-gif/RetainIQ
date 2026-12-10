# RetainIQ Project Structure

## Phase 1 scope

This inventory was prepared from the project files currently present in the
workspace. No application tests were executed in Phase 1. The project-root
`.env` file was detected but not opened; credentials are intentionally excluded
from this report.

## Repository inventory

```text
d:\Data analysis project\
├── app.py                          # Project-root Streamlit launcher
├── database.py                     # SQLAlchemy/PyMySQL engine configuration
├── requirements.txt
├── .gitignore
├── .env                            # Present; contents not inspected
├── README.md                       # General project overview/methodology
├── documentation\
│   └── README.md                   # Short run instruction
├── apps\
│   └── app.py                      # Streamlit data loading and UI entry point
├── src\
│   ├── data_processing.py          # MySQL table load and cleaning
│   ├── dashboard_data.py           # Customer-grain dashboard calculations
│   ├── dashboard_ui.py             # Streamlit pages, charts, filters, exports
│   ├── feature_engineering.py      # Account-level retrospective features
│   ├── model_training.py           # Random forest training helper
│   ├── model_evaluation.py         # Classification metrics helper
│   └── prediction.py               # Prediction/probability helper
├── data\
│   ├── ravenstack_accounts.csv
│   ├── ravenstack_churn_events.csv
│   ├── ravenstack_feature_usage.csv
│   ├── ravenstack_subscriptions.csv
│   └── ravenstack_support_tickets.csv
├── models\
│   └── .gitkeep                    # No serialized model artifact observed
└── RetainIQ-Frontend\
    ├── index.html                  # Standalone dashboard shell
    ├── style.css                   # Responsive dashboard styling
    ├── script.js                   # Sample-data rendering and interactions
    ├── sample-data.js              # Illustrative browser-demo data
    ├── README.md                   # Frontend and MySQL run/setup notes
    └── assets\
        ├── avatar.svg
        └── logo.svg
```

No `tests/`, SQL scripts, package manifest, notebook directory, separate
Streamlit `pages/` directory, or generated QA reports were present at inventory
time. Python bytecode cache files were present and excluded from the logical
source inventory.

## Data files

The five local CSV files were inspected for headers and row counts only; no
customer row values were printed.

| File | Rows | Columns | Header summary |
|---|---:|---:|---|
| `ravenstack_accounts.csv` | 500 | 10 | Account ID/name, industry, country, signup date, referral source, plan, seats, trial flag, churn flag |
| `ravenstack_subscriptions.csv` | 5,000 | 15 | Subscription/account IDs, dates, plan, seats, MRR/ARR, trial/upgrade/downgrade/churn/renewal flags, billing frequency, status check |
| `ravenstack_churn_events.csv` | 600 | 11 | Event/account IDs, churn date/reason, refund, preceding subscription flags, reactivation flag, feedback, event count, review field |
| `ravenstack_feature_usage.csv` | 24,979 | 8 | Usage/subscription IDs, date, feature, usage count/duration, error count, beta flag |
| `ravenstack_support_tickets.csv` | 1,893 | 11 | Ticket/account IDs, submission/closure fields, resolution/response time, priority, satisfaction, escalation, satisfaction status |

These are local CSV source files; their presence does not establish that the
MySQL tables are populated with the same records.

## Application architecture

1. `app.py` calls `apps/app.py` via `runpy`.
2. `apps/app.py` adds the project root to `sys.path`, configures Streamlit,
   obtains the cached database engine, calls `load_tables`, and delegates
   rendering to `render_dashboard`.
3. `database.py` reads environment variables (and loads the project-root
   `.env`) and creates a cached SQLAlchemy MySQL/PyMySQL engine.
4. `src/data_processing.py` checks for the five required MySQL tables, reads
   them into pandas, and normalizes selected boolean, date, numeric, blank, and
   duplicate values.
5. `src/dashboard_data.py` derives account-grain customer status, cohort
   filters, churn trends, subscription summaries, feature usage joins, and
   satisfaction helpers.
6. `src/dashboard_ui.py` renders the Streamlit pages: Executive Overview,
   Churn Analysis, Revenue & Subscriptions, Feature Usage, Support Analytics,
   and Customer Directory.
7. ML helper modules in `src/` are not called from the Streamlit entry point in
   the inspected import/call flow. No model artifact or training orchestration
   file was observed.
8. `RetainIQ-Frontend/` is a separate static HTML/CSS/JavaScript demo. Its data
   comes from `sample-data.js`; it is not connected to the Streamlit app or
   MySQL. Chart.js, Lucide, Google Fonts, and GSAP are referenced from CDNs.

## Initial constraints and risks to verify later

- The previous user-provided screenshot showed MySQL connection error 2003 with
  a local connection refusal. Current connectivity was not rechecked in Phase 1.
- The root README describes PostgreSQL in its documented stack and setup
  examples, while the runtime code configures MySQL/PyMySQL.
- The static frontend is explicitly marked as sample/demo data; it must not be
  treated as a live dashboard.
- The model helpers build retrospective account-level labels/features; the
  feature module itself documents that no observation date/future label horizon
  is available. Predictive validity requires separate temporal/leakage review.
- The project has no existing automated test suite in the inventoried source
  tree. Phase 2 onward should prefer isolated fixtures and mocked database
  access; do not install test dependencies without first checking availability.
