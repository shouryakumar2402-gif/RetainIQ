# Phase 2 Database Connectivity Report

## Result

The MySQL endpoint is reachable and the application can authenticate, select
`customer_churn_db`, and see all five required tables. The prior
connection-refused symptom was not present on the normal endpoint during this
run.

## Configuration (redacted)

- Project `.env` file: present.
- Explicit `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`: absent
  from both process environment and `.env`.
- Effective host/port/database: application defaults `localhost:3306` and
  `customer_churn_db`.
- Effective credentials: source fallback `root` with an empty password.
- `.streamlit/secrets.toml`: absent.
- No credential values are reproduced in this report.

`database.py` uses SQLAlchemy with the `mysql+pymysql` driver. The configured
engine has no explicit `connect_timeout`; PyMySQL's connection signature
reports a 10-second default.

## Safe connection checks

| Check | Result |
|---|---|
| TCP to `localhost:3306` with 3-second timeout | PASS; connected in about 0.070 seconds |
| Application SQLAlchemy engine `SELECT 1` | PASS; returned `1` in about 0.443 seconds |
| Selected database via `SELECT DATABASE()` | PASS; `customer_churn_db` |
| Required table metadata | PASS; all 5 required tables present |
| Database mutations | None; only `SELECT` and schema metadata inspection were used |
| Named Windows service lookup (`Get-Service *mysql*`) | No matching service name returned; the listener and SQL connection still worked |

The successful database access used the fallback credentials described above.
Connectivity therefore passes, but the credential configuration is a High
severity security finding and should not be carried into a shared or production
environment.

## Failure-path and timeout checks

A separate Streamlit process was launched with a test-only `DB_PORT=1`
environment override. This did not edit `.env` or alter database records.
Streamlit's health endpoint returned HTTP 200 and the UI explicitly rendered
PyMySQL error 2003 / Windows error 10061 (connection refused), plus
connection/schema setup instructions. The browser reported no console or page
errors.

A true connection-timeout expiration was **not executed**. The production
endpoint connected quickly and the test port refused immediately; no
blackholed external endpoint was probed. The engine relies on PyMySQL's
10-second default rather than configuring an explicit application timeout.

## Defects and recommendations

1. **High — implicit root / empty password:** Configure an explicit,
   least-privilege MySQL account with a non-empty secret from an approved
   secret store or environment. Consider removing insecure defaults so missing
   credentials fail closed. No changes were made.
2. **Medium — missing explicit DB settings:** Add the intended host, port,
   database, user, and password in local environment configuration. Keep
   secrets out of reports and source control.
3. **Low — timeout not explicit:** Consider setting an explicit connection
   timeout after approval; validate the failure budget with a controlled
   timeout fixture.
4. No MySQL service or schema changes were made.
