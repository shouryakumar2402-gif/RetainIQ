# RetainIQ Requirements Checklist

## Status key

- **Observed**: source or files indicate that a capability exists; not runtime
  verified.
- **Partial / needs verification**: some implementation is visible, but
  requirements, data availability, or behavior still need testing.
- **Not evidenced**: no implementation or supporting artifact was observed in
  the Phase 1 workspace inventory.

These are planning statuses, not PASS/FAIL test results.

| Area | Requirement | Phase 1 evidence / status |
|---|---|---|
| Project structure | Identify real source, data, config, docs and entry points | **Observed** — documented in `project_structure.md`. |
| Streamlit startup | Root entry point launches application | **Observed, unverified** — `app.py` calls `apps/app.py`; runtime startup is Phase 2. |
| Database | Use MySQL, SQLAlchemy and PyMySQL | **Observed, unverified** — `database.py` builds `mysql+pymysql` URL; connectivity is Phase 2/5. |
| Database secrets | Keep credentials out of tracked source | **Partial** — code reads env/`.env` and `.gitignore` ignores `.env`; `.env` exists but was not read; commit/tracking state cannot be verified in this workspace. |
| DB schema | Five required `ravenstack_*` tables | **Partial** — loader requires five table names and local CSVs exist; live schema and table relations need Phase 5 verification. |
| Data quality | Normalize blank, date, numeric, boolean and duplicate values | **Observed, unverified** — cleaning functions exist; behavior and edge cases are Phase 4. |
| Grain safety | Avoid one-to-many joins inflating customer-level KPIs | **Partial** — account-grain checks, merge validation, and deduplication are present in selected helpers; independently verify in Phases 4, 6, 9 and 11. |
| Repeated churn | Support multiple events without counting them as distinct customers | **Partial** — account directory uses customer grain and monthly churn groups unique account IDs; verify against test fixtures in Phases 6/11. |
| Feature engineering | Derive account-level features from tables | **Observed, unverified** — helper exists; no orchestration or execution evidence in Phase 1. |
| Predictive validity | Train a future churn model with leakage-safe temporal data | **Not evidenced** — existing feature builder explicitly describes retrospective features and lacks an observation date/future label horizon. Assess in Phases 6–8. |
| Model evaluation | Assess beyond accuracy; include recall/F1/ROC-AUC/PR-AUC/confusion matrix | **Partial** — accuracy, precision, recall, F1, and conditional ROC-AUC are implemented; PR-AUC and confusion matrix were not observed in the helper. No model results were executed. |
| Prediction | Validate model load, input, outputs, probabilities, risk bands | **Partial** — prediction helper returns labels and optional probability; model loading and risk classification were not observed. Test in Phase 8. |
| Dashboard pages | Executive, churn, revenue, feature, support, directory | **Observed, unverified** — page branches exist in `dashboard_ui.py`; execute in Phases 9/11. |
| Global filters | Date, plan, region, segment and churn status | **Observed, unverified** — controls appear in Streamlit UI; filter propagation requires Phase 11 tests. |
| Dashboard calculations | Customer metrics, trends, revenue, feature and support analytics | **Partial** — calculation/rendering code is present; compare independently against fixtures in Phase 11. |
| Revenue integrity | Use observed revenue, avoid treating uncertain statuses as confirmed active | **Partial** — UI labels likely-active revenue provisional; validate exact calculations and status handling in Phase 11. |
| Satisfaction NULLs | Keep missing satisfaction null and exclude from averages | **Observed, unverified** — UI has null-aware scoring path and explanatory text; test in Phases 4/11. |
| Business insights | Filter-aware insights; avoid causal claims | **Partial** — Streamlit copy describes associations and computes several insights; validate cohort filtering and arithmetic in Phase 11. |
| Streamlit directory | Search, sort, pagination, CSV export | **Observed, unverified** — controls are present in the Streamlit directory path. Test in Phases 10/11. |
| Static frontend | Responsive dashboard using vanilla HTML/CSS/JS and charts | **Observed, unverified** — static assets and CDN references exist; browser behavior is Phase 10. |
| Static frontend data | Separate sample data and UI; clear demo labeling | **Observed** — `sample-data.js` is separate and page labels sample/demo; verify runtime visual labels in Phase 10. |
| Static frontend interactions | Navigation, date/search/filters, theme, notifications, mobile menu, CSV, data update API | **Partial** — event handlers and `updateDashboardData` exist; actual action behavior requires Phase 10. |
| Test automation | Pytest/mock/browser/database tests | **Not evidenced** — no `tests/` directory or test files found. Check environment before proposing installs. |
| Performance | Loading, query, large data and cache behavior | **Not evidenced** — no measured results; Phase 12. |
| Security | Secret protection, SQL handling, input exposure/access controls | **Partial** — parameterized connection URL and environment configuration observed; access control and data exposure behavior require Phase 12. |
| Documentation consistency | Run instructions align with the app actually present | **Partial** — current frontend README gives Streamlit commands; root README includes PostgreSQL setup, and `documentation/README.md` says `npm run dev` though no package manifest was found. |
| Phase control | Execute one phase at a time and await approval | **Required** — Phase 1 only is being delivered; do not start Phase 2 until user approval. |

## Out of scope for Phase 1

No dependencies were installed, no application tests were run, no live database
connection was attempted, no browser automation was run, no test reports were
fabricated, and no application code or datasets were modified.
