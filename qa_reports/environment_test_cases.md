# Phase 2 Environment Test Cases

## Execution notes

- Tests were run against the project workspace on Windows.
- No source files or datasets were modified. Database tests used only TCP
  connection attempts, `SELECT` statements, and metadata inspection.
- No password or secret value is included here.
- The Streamlit test processes were stopped after validation.
- `PASS`, `FAIL`, `BLOCKED`, and `NOT EXECUTED` are execution outcomes; a
  passing startup check does not certify every dashboard feature.

## Test cases

### ENV-001 — Python version compatibility

- **Module:** Python environment / Streamlit
- **Scenario:** Confirm the selected and command-line Python versions satisfy the app runtime requirement.
- **Preconditions:** VS Code workspace interpreter available.
- **Steps:** Read the selected Pylance interpreter version and terminal `python --version`; inspect Streamlit `Requires-Python`.
- **Expected:** Active runtimes meet the declared Streamlit minimum and can be identified.
- **Actual:** Pylance-selected Python is 3.14.2; terminal `python` resolves to Python 3.12.10. Installed Streamlit metadata says `Requires-Python >=3.11`.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Pylance selected interpreter `Python314\python.exe`; PowerShell `python --version` returned `Python 3.12.10`; Python 3.14 Streamlit metadata returned `>=3.11`.
- **Defect:** None.

### ENV-002 — Declared dependency availability

- **Module:** `requirements.txt`
- **Scenario:** Verify the declared dependencies are installed in both available runtimes.
- **Preconditions:** Python 3.14.2 and Python 3.12.10 interpreters available.
- **Steps:** Compare the 14 requirement entries with installed package metadata/modules in both environments.
- **Expected:** No declared package is missing.
- **Actual:** All declared packages are present in both environments: pandas, NumPy, Matplotlib, Seaborn, Plotly, scikit-learn, XGBoost, SHAP, SQLAlchemy, psycopg2-binary, PyMySQL, python-dotenv, Jupyter, and Streamlit.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Pylance installed-module/package inventory for Python 3.14; Python 3.12 `importlib.metadata` inventory. Versions are listed in `dependency_validation_report.md`.
- **Defect:** None observed.

### ENV-003 — Dependency consistency

- **Module:** Python package environments
- **Scenario:** Check installed package requirements for conflicts.
- **Preconditions:** Both interpreters have pip.
- **Steps:** Run `python.exe -m pip check` for Python 3.14 and Python 3.12.
- **Expected:** pip reports no broken requirements.
- **Actual:** Both commands returned `No broken requirements found.`
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Python 3.14 and Python 3.12 terminal output.
- **Defect:** None observed. Requirements remain unpinned, so reproducibility across future installs is not established.

### ENV-004 — Project module imports in selected Python

- **Module:** `database.py`, `src/*`
- **Scenario:** Import the important application and ML modules with the selected interpreter.
- **Preconditions:** Project root on `sys.path`; Python 3.14 dependencies installed.
- **Steps:** Import `database`, `src.data_processing`, `src.dashboard_data`, `src.dashboard_ui`, `src.feature_engineering`, `src.model_training`, `src.model_evaluation`, and `src.prediction`.
- **Expected:** Every module imports without an exception.
- **Actual:** All eight imports returned `IMPORT_OK`.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Pylance `pylanceRunCodeSnippet` in the workspace with Python 3.14.2; Pylance import analysis reported no unresolved modules.
- **Defect:** None observed.

### ENV-005 — Project module imports in terminal Python

- **Module:** `database.py`, `src/*`
- **Scenario:** Check imports under the Python executable selected by terminal `python`.
- **Preconditions:** Terminal `python` resolves to Python 3.12.10.
- **Steps:** Import the same eight project modules under Python 3.12.
- **Expected:** Every module imports without an exception.
- **Actual:** All eight imports returned `IMPORT_OK`.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** PowerShell explicit Python 3.12 invocation from the project root.
- **Defect:** None observed.

### ENV-006 — Virtual environment isolation

- **Module:** Project environment configuration
- **Scenario:** Verify whether the project uses an isolated virtual environment as documented.
- **Preconditions:** Project root and both interpreter prefixes available.
- **Steps:** Check for project `.venv`; compare `sys.prefix` and `sys.base_prefix` for Python 3.14 and Python 3.12.
- **Expected:** An isolated project environment is present, or the project clearly documents the selected global environment as intentional.
- **Actual:** No project `.venv` exists. Both interpreters report `sys.prefix == sys.base_prefix`; both are global installations. The root README recommends creating a virtual environment.
- **Status:** FAIL
- **Severity:** Medium
- **Evidence:** `Test-Path d:\Data analysis project\.venv` returned `False`; both Python prefix checks returned `virtual_environment=False`.
- **Defect:** The environment is not isolated as the setup guide recommends; package changes may affect other projects.

### ENV-007 — Required database environment variables

- **Module:** `.env`, `database.py`
- **Scenario:** Verify explicit database configuration exists without exposing credentials.
- **Preconditions:** Project-root `.env` and process environment available.
- **Steps:** Check presence of `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` without printing user/password values.
- **Expected:** Required settings are explicitly configured and valid.
- **Actual:** `.env` exists, but none of the five keys is set in the process environment or file. Runtime resolves to defaults `localhost:3306` and `customer_churn_db`; username/password are handled by defaults described in ENV-008.
- **Status:** FAIL
- **Severity:** Medium
- **Evidence:** Redacted configuration probe printed only presence flags and non-secret defaults; `.streamlit/secrets.toml` is absent.
- **Defect:** Database settings are not explicitly configured; the app currently depends on source-code fallbacks.

### ENV-008 — Default database credential safety

- **Module:** `database.py`
- **Scenario:** Verify the app does not fall back to a privileged account with an empty password.
- **Preconditions:** Database environment variables absent; inspect `database.py` and effective configuration.
- **Steps:** Check the username/password defaults in source and perform the read-only connection test.
- **Expected:** Missing credentials fail closed or require an explicitly configured least-privilege account.
- **Actual:** Source defaults to username `root` and an empty password. With the environment variables absent, the read-only connection succeeded using those defaults.
- **Status:** FAIL
- **Severity:** High
- **Evidence:** `database.py` fallback values; redacted environment probe showed `DB_USER_configured=False` and `DB_PASSWORD_configured=False`; `SELECT 1` succeeded.
- **Defect:** The application accepts an implicit root/empty-password configuration. This is unsafe for any shared or production deployment.

### ENV-009 — Secret disclosure and ignore configuration

- **Module:** `.env`, `.gitignore`, QA output
- **Scenario:** Ensure secret values are not exposed during environment checks or stored in the visible configuration sample.
- **Preconditions:** Inspect only key presence and ignore rules; do not print `.env` values.
- **Steps:** Verify `.env` is ignored, check for a Streamlit secrets file, and review test output for secret values.
- **Expected:** No secret values appear in reports or terminal output; local secret files are ignored.
- **Actual:** `.gitignore` includes `.env` and `.streamlit/secrets.toml`; no secrets file exists; reports contain no password values. This workspace is not a Git repository, so whether any file is tracked could not be verified.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** `.gitignore` inspection, `Test-Path` check, and redacted-only configuration probes.
- **Defect:** No disclosure observed. Git tracking/history remains unverified.

### ENV-010 — MySQL TCP endpoint availability

- **Module:** MySQL service / configured endpoint
- **Scenario:** Recheck the previously reported refused connection at the configured host and port.
- **Preconditions:** Resolve host/port without displaying secrets.
- **Steps:** Open a TCP connection to `localhost:3306` with a 3-second timeout.
- **Expected:** The configured endpoint accepts a connection.
- **Actual:** TCP connection succeeded in approximately 0.070 seconds. `Get-Service *mysql*` returned no named Windows service, but that did not prevent the listener from accepting the connection.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Python `socket.create_connection` output: `target=localhost:3306`, `tcp_connect=PASS`, `elapsed_seconds=0.070`.
- **Defect:** No connectivity failure observed in this run.

### ENV-011 — Read-only MySQL authentication and database selection

- **Module:** `database.py`, SQLAlchemy/PyMySQL
- **Scenario:** Verify credentials are accepted and the configured/default database exists.
- **Preconditions:** TCP endpoint available; use the application engine.
- **Steps:** Connect using `get_database_engine()`, execute `SELECT 1`, then query `SELECT DATABASE()`.
- **Expected:** The connection succeeds, the selected database is `customer_churn_db`, and no records are modified.
- **Actual:** `SELECT 1` returned `1` in approximately 0.443 seconds; selected database was `customer_churn_db`.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Python 3.14 Pylance runtime output. The connection used the unsafe defaults noted in ENV-008.
- **Defect:** None for connectivity; credential configuration remains a separate failure.

### ENV-012 — Required MySQL table presence

- **Module:** MySQL schema / `src.data_processing.load_tables`
- **Scenario:** Verify the five required tables exist in the selected database.
- **Preconditions:** Read-only database connection available.
- **Steps:** Inspect table metadata only; do not read or modify records in this check.
- **Expected:** All five required `ravenstack_*` tables are present.
- **Actual:** All five are present in `customer_churn_db`.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** SQLAlchemy inspector reported `required_tables_present=True`, count `5`, and the required table names.
- **Defect:** None observed.

### ENV-013 — Connection failure handling

- **Module:** `apps/app.py`, Streamlit error UI
- **Scenario:** Confirm a database connection failure is reported visibly without crashing the Streamlit server.
- **Preconditions:** Use a separate test process with `DB_PORT=1`; do not change `.env` or database state.
- **Steps:** Start `streamlit run apps/app.py` on port 8767 with the test-only unreachable port; inspect health endpoint and browser page.
- **Expected:** Streamlit remains reachable and displays a visible database error and setup guidance.
- **Actual:** `/_stcore/health` returned HTTP 200 / `ok`. The page showed PyMySQL OperationalError 2003 / WinError 10061, “actively refused,” and the connection/schema setup guidance. Browser console and page-error lists were empty.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Browser page at `127.0.0.1:8767`; PowerShell health check; failure was generated by a test-only environment override and did not touch the database.
- **Defect:** None observed in failure presentation.

### ENV-014 — Connection timeout expiry

- **Module:** `database.py`, PyMySQL connection options
- **Scenario:** Verify the application returns within its configured connection timeout against a non-responsive endpoint.
- **Preconditions:** An approved local timeout fixture or controlled blackhole endpoint.
- **Steps:** Inspect the client timeout configuration; do not probe unrelated external IPs.
- **Expected:** The application sets and honors an explicit timeout.
- **Actual:** `database.py` does not set `connect_timeout`; PyMySQL `Connection.__init__` reports a 10-second default. The live endpoint connected quickly and the test failure endpoint refused immediately; a true timeout expiration was not exercised.
- **Status:** NOT EXECUTED
- **Severity:** Low
- **Evidence:** Runtime signature inspection reported `connect_timeout` default `10`; app engine connect arguments did not override it.
- **Defect:** No timeout defect is confirmed. Explicit application-level timeout behavior remains unverified.

### ENV-015 — Root Streamlit entry point

- **Module:** `app.py` → `apps/app.py`
- **Scenario:** Start the documented project-root Streamlit entry point and verify initial page rendering.
- **Preconditions:** Python 3.14 dependencies installed; MySQL available.
- **Steps:** Run `Python314\python.exe -m streamlit run app.py --server.headless true --server.port 8765`; query health and inspect the browser page.
- **Expected:** Server health is successful, the RetainIQ overview renders from MySQL, and no startup/database error is shown.
- **Actual:** Server logged its local URL; health endpoint returned HTTP 200. Browser title was `RetainIQ | Customer Intelligence`, the overview and KPI cards rendered, the page showed 500 accounts / MySQL source, and no connection error was present.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** PowerShell HTTP response; browser page snapshot; no browser console/page errors after reload.
- **Defect:** None observed.

### ENV-016 — Direct Streamlit entry point

- **Module:** `apps/app.py`
- **Scenario:** Start the modular app directly, as allowed by project documentation.
- **Preconditions:** Python 3.14 dependencies installed; MySQL available.
- **Steps:** Run `Python314\python.exe -m streamlit run apps/app.py --server.headless true --server.port 8766`; query health and inspect initial page.
- **Expected:** Direct entry point starts and renders the same database-backed dashboard.
- **Actual:** Health endpoint returned HTTP 200 / `ok`; the RetainIQ overview rendered 500 accounts, KPI metrics, and Plotly charts. No database setup error was shown.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** PowerShell health endpoint and browser page at `localhost:8766`.
- **Defect:** None observed.

### ENV-017 — Root app reload stability

- **Module:** Streamlit runtime
- **Scenario:** Verify the root app remains usable after a browser reload.
- **Preconditions:** Root app already running with database available.
- **Steps:** Reload the browser page and wait for Streamlit execution to settle.
- **Expected:** The page returns to the RetainIQ overview without a persistent spinner or error.
- **Actual:** Page settled with RetainIQ title, overview, KPI cards, live database content, no setup error, and no browser console/page errors.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Browser automation result after reload; page snapshot showed the 500-account cohort and dashboard sections.
- **Defect:** None observed.

### ENV-018 — Static frontend assets and sample data

- **Module:** `RetainIQ-Frontend/index.html`, `style.css`, `script.js`, `sample-data.js`, `assets/`
- **Scenario:** Open the separate browser demo and verify frontend resources execute.
- **Preconditions:** Integrated VS Code browser available; no Playwright package installation.
- **Steps:** Open `file:///D:/Data%20analysis%20project/RetainIQ-Frontend/index.html`; inspect DOM, library globals, rendered charts/table, stylesheet, and images.
- **Expected:** HTML and local CSS/JS/sample data/assets load; sample records are rendered and remain identified as demo data.
- **Actual:** Title `RetainIQ — Customer Intelligence`; stylesheet loaded; `updateDashboardData` exists; 18 sample customers, 7 KPI cards, 6 visible rows, 8 Chart.js instances, images loaded, viewport width fits. Chart.js, Lucide, and GSAP globals were available.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Integrated browser Playwright evaluation. No Python Playwright package was installed.
- **Defect:** None observed.

### ENV-019 — Static frontend browser errors

- **Module:** `RetainIQ-Frontend`
- **Scenario:** Detect critical JavaScript/page errors during initial load and reload.
- **Preconditions:** Browser automation available.
- **Steps:** Capture browser `console` errors and `pageerror` events while loading/reloading the frontend.
- **Expected:** No uncaught JavaScript errors or console errors.
- **Actual:** Both collected error lists were empty; the page rendered charts, table rows, and sample-data KPIs.
- **Status:** PASS
- **Severity:** Low
- **Evidence:** Integrated browser Playwright output: `consoleErrors=[]`, `pageErrors=[]`.
- **Defect:** None observed.

### ENV-020 — Database documentation consistency

- **Module:** Root `README.md`, `database.py`, `requirements.txt`
- **Scenario:** Verify documented database technology agrees with runtime configuration.
- **Preconditions:** Inspect documentation and engine URL construction.
- **Steps:** Compare README database setup/stack with the application engine driver.
- **Expected:** Documentation describes the same database used by the app.
- **Actual:** Root README contains PostgreSQL references; runtime uses MySQL/PyMySQL. `psycopg2-binary` is declared but not used in the inspected app path.
- **Status:** FAIL
- **Severity:** Medium
- **Evidence:** Root README PostgreSQL setup/stack; `database.py` creates `mysql+pymysql` URL; requirements include both drivers.
- **Defect:** Setup documentation can lead users to configure the wrong database.

### ENV-021 — Static frontend run instruction

- **Module:** `documentation/README.md`
- **Scenario:** Verify the documented `npm run dev` command maps to a runnable project command.
- **Preconditions:** Workspace file inventory available.
- **Steps:** Check for a package manifest and inspect the run instruction.
- **Expected:** Documented command exists and targets an implemented application.
- **Actual:** Documentation says `npm run dev`; no `package.json` or Node build setup was present. The static frontend is plain HTML/CSS/JavaScript and the Streamlit app is launched with Python.
- **Status:** FAIL
- **Severity:** Low
- **Evidence:** Workspace inventory and `documentation/README.md` contents.
- **Defect:** The run instruction is not supported by the current project structure.

## Counts

- Total cases: 21
- Executed: 20
- Passed: 15
- Failed: 5
- Blocked: 0
- Not executed: 1
- Pass percentage: 75% (15 / 20 executed cases)
