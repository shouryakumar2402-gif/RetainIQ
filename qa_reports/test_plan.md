# RetainIQ QA Test Plan

## Phase 1 — Project understanding and test planning

**Status:** Completed from workspace/file inspection.  
**Execution:** Inventory and schema-header inspection only. No application test
cases were run; there are no PASS/FAIL counts.  
**Deliverables:** `project_structure.md`, `module_inventory.md`,
`requirements_checklist.md`, and this plan.  
**Approval gate:** Stop after Phase 1. Begin Phase 2 only after the user
explicitly approves continuation.

## Phase 2 — Environment and installation testing

**Status:** Completed after user approval.  
**Result:** 21 cases documented; 20 executed (15 passed, 5 failed, 0 blocked),
with 1 timeout-expiration case not executed. Pass percentage among executed
cases is 75%.  
**Reports:** `environment_test_cases.md`, `python_environment_report.md`,
`dependency_validation_report.md`, `database_connectivity_report.md`,
`streamlit_startup_report.md`, `frontend_environment_report.md`, and
`phase_2_test_summary.md`.  
**Approval gate:** Phase 3 is not started; wait for explicit user approval.

## Objectives

1. Verify the app’s actual runtime, data, database, model, UI, and end-to-end
   behavior using observable results.
2. Separate the MySQL-backed Streamlit dashboard from the independent
   sample-data static frontend.
3. Detect data-grain errors, target leakage, missing-value defects, misleading
   metrics, broken UI actions, and unsafe credential handling.
4. Record blocked and unexecuted cases transparently.
5. Preserve source code and datasets. No production fixes are in scope without
   explicit approval.

## Test environments and safety

- Use the currently selected project interpreter only after confirming its
  version and installed packages in Phase 2.
- Do not print or copy `.env` or Streamlit secrets. Do not include passwords,
  customer names, feedback text, or other sensitive values in reports.
- Prefer isolated synthetic fixtures and mocked database/engine dependencies.
- Live database tests require confirmation that the target is a non-production
  or approved read-only environment. Use read-only SQL only; do not alter
  schemas or data.
- Browser tests target the local static demo and must identify its records as
  sample data.
- Do not install tools until Phase 2 confirms they are absent and approval/scope
  supports installation.
- The previous screenshot showed MySQL error 2003 / local connection refused.
  That is prior evidence only; current service availability must be rechecked
  in Phase 2.

## Remaining phases (not yet executed)

| Phase | Main coverage | Suggested evidence and stop condition |
|---|---|---|
| 2. Environment and installation | Python compatibility, dependencies, configuration presence without revealing values, startup, missing/invalid config, positive/negative connection behavior | **Completed.** See the Phase 2 reports listed above. |
| 3. Data ingestion and validation | CSV/live-table columns, counts, nulls, duplicates, types, key uniqueness/orphans, date ranges, consistency | Compare source files and DB metadata without destructive operations; do not classify repeated churn events as duplicates without event identity evidence. |
| 4. Cleaning and transformation | Whitespace/null conversion, numeric/date/boolean conversion, duplicate policy, invalid values, missing tables/columns, empty frames, input immutability | Use isolated DataFrame fixtures and independent expected outputs. |
| 5. Database and SQL | Connection, five table existence/columns, joins, aggregates, NULLs, query failures, disposal/retry, SQL injection resistance | Mock unavailable DB cases; use approved read-only live checks only. |
| 6. Feature engineering | Account grain, subscription/usage/support aggregation, mapping uniqueness, missing values, target definition, event repeats, leakage windows | Use controlled multi-table fixtures; require documented observation and prediction windows before any future-prediction claim. |
| 7. ML model | Train/test separation, target/feature checks, reproducibility, imbalance, metric completeness, leakage, serialization expectations, baseline comparison | Use synthetic fixture data; report confusion matrix, PR-AUC and threshold-independent metrics where applicable. Do not claim production model quality from a demo fixture. |
| 8. Prediction/business logic | Input schema, missing features, invalid types, output labels/probabilities, [0,1] bounds, row/ID mapping, thresholds and risk bands | No thresholds may be asserted until documented in source/product requirements. Model-load scenarios may be BLOCKED because no artifact was observed. |
| 9. Backend/integration | Database-to-loader path, processing-to-dashboard path, ML helper chain, exception handling, cache behavior, failure surfaces | Mock DB dependencies and verify each boundary; distinguish disconnected ML utilities from the current Streamlit runtime path. |
| 10. Frontend/UI | Navigation, search/filter/sort/pagination, date range, theme, notifications/profile, mobile menu, exports, `updateDashboardData`, accessibility and responsive widths | Run browser checks against local static frontend; verify actions and downloaded content, not merely visual presence. External CDN-dependent features may be BLOCKED offline. |
| 11. Dashboard/reporting | KPI arithmetic, cohort filters, event trends, revenue statuses, feature joins, support NULL handling, directory/export outputs, sample/live labeling | Compare each visible metric to independent pandas calculations over fixed fixtures; use approved database snapshot only if available. |
| 12. End-to-end/performance/security/regression | Data-to-dashboard flow, data scale/cache latency, secret handling, query/input safety, customer data exposure, regression | Do not benchmark or probe production without approval. Use local fixtures and report test limits and machine/environment details. |

## Proposed test case template

Every executed case should record:

1. Test Case ID
2. Testing Phase
3. Module Name
4. Test Scenario
5. Preconditions
6. Test Steps
7. Test Input (redacted/synthetic where appropriate)
8. Expected Result
9. Actual Result (only after execution)
10. Status: PASS / FAIL / BLOCKED / NOT EXECUTED
11. Severity: Critical / High / Medium / Low
12. Defect Description

Use BLOCKED when an unmet external prerequisite prevents execution; use NOT
EXECUTED when the case is intentionally deferred or not run. Neither counts as
passed.

## Phase 1 inventory activities and outcomes

| Activity ID | Activity | Actual result |
|---|---|---|
| P1-INV-01 | Enumerate workspace files and application entry points | Completed; see `project_structure.md`. |
| P1-INV-02 | Inspect module imports and main data flow | Completed by source inspection; see `module_inventory.md`. |
| P1-INV-03 | Inspect local dataset headers and row counts without displaying rows | Completed; see `project_structure.md`. |
| P1-INV-04 | Identify known dependencies and phase risks | Completed; see `requirements_checklist.md` and this plan. |

These are inventory activities, not application test cases. They are not
included in any test pass percentage.

## Defect handling

For each failure in a future phase, record a unique bug ID, title, affected
module, reproducible steps, expected and actual behavior, severity, priority,
root cause only when established, suggested correction, and retest status.
Do not modify code or data to address a defect until the user approves the fix.

## Reporting and summary rules

- Keep all QA documents under `qa_reports/`.
- Add phase-specific execution reports only after their phase is approved and
  executed.
- Cite concrete commands, test IDs, outputs, versions, and blockers.
- Calculate pass percentage only as `(passed / executed) * 100`; exclude
  BLOCKED and NOT EXECUTED cases.
- Do not issue an overall production-readiness approval until all relevant
  phases are approved, executed, and reviewed.
