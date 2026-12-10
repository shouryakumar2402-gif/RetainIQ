# Phase 2 Test Summary — Environment and Installation

## Execution totals

| Measure | Count |
|---|---:|
| Total test cases | 21 |
| Executed | 20 |
| Passed | 15 |
| Failed | 5 |
| Blocked | 0 |
| Not executed | 1 |
| Pass percentage | 75% (15 / 20 executed cases) |

The connection-timeout-expiration case was not executed because available
endpoints either connected or refused immediately; no external blackhole
endpoint was probed. It is not counted as passed or failed.

## Critical findings

- **High:** No `DB_USER` or `DB_PASSWORD` is configured, so `database.py` falls
  back to `root` with an empty password. A read-only query succeeded using
  that fallback. Do not use this configuration for shared or production
  deployments.
- **Medium:** Project has no isolated `.venv`, despite setup documentation
  recommending one. Current Python 3.14 and Python 3.12 installs are global.
- **Medium:** Database settings are absent from environment configuration and
  rely on defaults (`localhost:3306`, `customer_churn_db`, root/empty password).
- No Critical-severity finding was recorded.

## Configuration and documentation mismatches

- Root README describes PostgreSQL; runtime uses MySQL/PyMySQL.
- `psycopg2-binary` is installed/declared but was not observed in the Streamlit
  MySQL path.
- `documentation/README.md` says `npm run dev`, but there is no package
  manifest or Node build setup.
- Python 3.14.2 is the VS Code-selected runtime; terminal `python` is Python
  3.12.10. Both imported project modules successfully, but the distinction can
  cause environment mismatch if pip and Streamlit are run with different
  executables.

## Database connectivity

**PASS — reachable.** The current endpoint `localhost:3306` accepted a TCP
connection. `SELECT 1` returned successfully, the selected database was
`customer_churn_db`, and all five required `ravenstack_*` tables were present.
The prior connection-refused error did not reproduce on the normal endpoint.

A separate test-only `DB_PORT=1` override reproduced the refusal path; the app
stayed healthy and displayed the error and setup instructions. MySQL data was
not modified.

## Application startup

**PASS — both entry points rendered.**

- `streamlit run app.py`: HTTP health 200; browser showed RetainIQ overview,
  MySQL source, 500 accounts, KPIs/charts, and no database setup error.
- `streamlit run apps/app.py`: HTTP health 200; browser showed the same
  database-backed overview.
- Root page reload also settled successfully.
- Error-path test rendered the expected setup alert. Browser console and page
  errors were empty in captured checks.

The standalone browser frontend also loaded its CSS, JavaScript, sample data,
charts, and images with no captured console/page errors. It remains separate
from Streamlit and MySQL.

## Recommended corrections (not applied)

1. Configure a dedicated least-privilege MySQL user and non-empty password in
   local environment/secrets; remove the root/empty-password fallback after
   approval.
2. Create and use a project virtual environment; install and run through the
   same interpreter.
3. Align the root README and dependency list with the actual MySQL runtime, or
   explicitly document a separate PostgreSQL use case.
4. Replace the unsupported `npm run dev` instruction with the intended static
   browser-preview and Streamlit commands.
5. Consider setting an explicit PyMySQL connect timeout after approval.

No fixes, dependency changes, secret changes, or database writes were made.
Phase 3 has not been started; awaiting user approval.
