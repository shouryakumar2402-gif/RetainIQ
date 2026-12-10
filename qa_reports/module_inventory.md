# RetainIQ Module Inventory

## Phase 1 scope

Inventory is based on source inspection and workspace file discovery only.
Runtime tests were not run and no production code was changed.

| Module/resource | Responsibility and observable interfaces | Dependencies / integration |
|---|---|---|
| `app.py` | Root launcher; runs `apps/app.py` as `__main__`. | Python standard library `pathlib`, `runpy`; Streamlit invocation target. |
| `apps/app.py` | Configures Streamlit; cached `get_dashboard_tables()` loads all tables; renders dashboard; displays a setup panel if initialization raises. | `database.get_database_engine`, `src.data_processing.load_tables`, `src.dashboard_ui.render_dashboard`. |
| `database.py` | `get_database_engine()` builds a SQLAlchemy MySQL URL using `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`; loads root `.env`; caches engine. | Streamlit, python-dotenv, SQLAlchemy, PyMySQL. |
| `src/data_processing.py` | `normalize_boolean_series`, `clean_tables`, `load_tables`; required table aliases map to five `ravenstack_*` tables; selected columns are converted/validated. | pandas, NumPy, SQLAlchemy inspection and pandas SQL read functions. |
| `src/dashboard_data.py` | `build_customer_directory`, `select_cohort`, `churn_by_group`, `monthly_churn_events`, `cohort_retention`, active/churned subscription selection, feature usage join, satisfaction/numeric helpers. | pandas; boolean normalization from `src.data_processing`. |
| `src/dashboard_ui.py` | Streamlit styles, global filters, KPI and Plotly chart helpers, insights, six page render paths, directory search/sort/pagination/CSV download. | Streamlit, pandas, NumPy, Plotly, `src.dashboard_data`. |
| `src/feature_engineering.py` | `build_features(tables)` produces one-row-per-account features and target; aggregates subscription, feature usage, and support data. Its docstring states this is retrospective and not a validated forward-looking forecast. | pandas, NumPy; `normalize_boolean_series`. |
| `src/model_training.py` | `train_model(X_train, y_train)` creates an imputation + balanced RandomForest pipeline. | pandas, scikit-learn. |
| `src/model_evaluation.py` | `evaluate_model(model, X_test, y_test)` returns accuracy, precision, recall, F1, and conditionally ROC-AUC. | pandas, NumPy, scikit-learn metrics. |
| `src/prediction.py` | `predict_churn(model, X)` returns predicted labels and, when supported, positive-class probabilities. | pandas. |
| `RetainIQ-Frontend/index.html` | Standalone static dashboard document with navigation, chart canvases, insight area, customer table, filters and controls. | CSS/JS and external CDN scripts. |
| `RetainIQ-Frontend/style.css` | Dark-theme layout, sidebar, charts/table styling, responsive breakpoints, reduced-motion handling. | Browser CSS. |
| `RetainIQ-Frontend/script.js` | IIFE manages local dashboard state, charts, KPI cards, sample-data insights, table controls, CSV downloads, navigation/theme/mobile interactions; exposes `window.updateDashboardData(data)`. | Browser DOM, Chart.js, Lucide, GSAP where available; `sample-data.js`. |
| `RetainIQ-Frontend/sample-data.js` | Supplies illustrative customers and time series to the static demo. | Browser global `window.RETAINIQ_SAMPLE_DATA`. |
| `data/*.csv` | Five local source datasets, with observed row counts and headers in `project_structure.md`. | CSV inputs; no ingestion execution was performed. |
| `requirements.txt` | Lists pandas, NumPy, Matplotlib, Seaborn, Plotly, scikit-learn, XGBoost, SHAP, SQLAlchemy, psycopg2-binary, PyMySQL, python-dotenv, Jupyter, and Streamlit. | Package installation manifest. Runtime relevance and installed versions are Phase 2 work. |
| `README.md` | Project narrative, proposed methodology and generic setup. It documents PostgreSQL in places, unlike the current MySQL runtime. | Documentation. |
| `RetainIQ-Frontend/README.md` | Browser preview, data integration example, current MySQL table/column description, setup and metric caveats. | Documentation. |
| `documentation/README.md` | Contains a brief `npm run dev` instruction. No package manifest or Node build process was observed in the workspace inventory. | Documentation accuracy to verify/update only with approval. |
| `.gitignore` | Ignores `.env`, `.streamlit/secrets.toml`, Python bytecode/cache. | Git ignore configuration; repository status was not available because this workspace is not a Git repository. |
| `models/.gitkeep` | Placeholder only; no serialized model artifact observed. | Model persistence/loading test will require a fixture or approved artifact. |

## Data and call-flow boundaries

```text
MySQL (.env settings)
  -> database.get_database_engine()
  -> data_processing.load_tables()
  -> dashboard_data helpers
  -> dashboard_ui.render_dashboard()

ML helpers (separate path, no app integration observed)
  tables -> feature_engineering.build_features()
         -> model_training.train_model()
         -> model_evaluation.evaluate_model()
         -> prediction.predict_churn()

Static demo (separate path)
  sample-data.js -> script.js -> index.html / style.css
```

## Phase 1 observations (not test verdicts)

- The dashboard path and ML helper path are separate in the inspected call flow.
- The frontend sample is separate from the live database dashboard.
- MySQL connectivity, actual current database schema, execution behavior,
  metric correctness, UI actions, and model quality remain unverified in this
  phase.
- The previous screenshot indicates a connection-refused failure, but it does
  not establish the current MySQL service state.
