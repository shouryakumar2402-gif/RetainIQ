# Phase 2 Streamlit Startup Report

## Entry points tested

Both entry points were run with the VS Code-selected Python 3.14.2 interpreter.

### Project-root launcher

Command:

```powershell
& "C:\Users\ADNIN\AppData\Local\Programs\Python\Python314\python.exe" -m streamlit run app.py --server.headless true --server.port 8765
```

Observed:

- Streamlit logged that the server started.
- `http://127.0.0.1:8765/_stcore/health` returned HTTP 200.
- Browser title: `RetainIQ | Customer Intelligence`.
- The overview rendered with MySQL as its source and 500 accounts.
- KPI cards and Plotly charts rendered; no setup/database error was shown.
- A browser reload returned to the overview with no persistent loading state.
- Browser console and page-error collections were empty.

### Direct app module

Command:

```powershell
& "C:\Users\ADNIN\AppData\Local\Programs\Python\Python314\python.exe" -m streamlit run apps/app.py --server.headless true --server.port 8766
```

Observed:

- Streamlit logged that the server started.
- `http://127.0.0.1:8766/_stcore/health` returned HTTP 200 / `ok`.
- The RetainIQ overview rendered with 500 accounts and KPI/chart content.
- No setup/database error was shown.

## Database failure handling

To exercise the existing error UI, a separate `apps/app.py` process was started
on port 8767 with a **process-only** `DB_PORT=1` override. The project `.env`
and database were not changed.

- Streamlit health endpoint: HTTP 200 / `ok`.
- UI: displayed PyMySQL OperationalError 2003 / WinError 10061 (connection
  refused) and the connection/schema setup guide.
- Browser console/page errors: none.

## Outcome and limits

**PASS** for startup, health, initial page rendering, and the visible database
failure path for both entry points. This verifies initialization in the
currently reachable database environment; it does not certify all dashboard
features or business calculations.

All three test servers were stopped after checks. On forced process cleanup,
the async PowerShell sessions returned exit code `-1` and logged a Windows
`ConnectionResetError` while the browser connection was being closed. This
occurred during test teardown after successful rendering, not during startup
or page execution.

The app's effective database username/password were not explicitly configured;
it rendered because the source fallback credentials succeeded. See
`database_connectivity_report.md`.
