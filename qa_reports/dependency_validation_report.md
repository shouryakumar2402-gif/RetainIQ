# Phase 2 Dependency Validation Report

## Result

All 14 distributions declared in `requirements.txt` are installed in the
Pylance-selected Python 3.14.2 environment and the terminal Python 3.12.10
environment. Both `pip check` commands reported:

```text
No broken requirements found.
```

No dependency installation or upgrade was performed.

## Installed versions

Versions below are distribution metadata, not necessarily every module's
compatibility attribute.

| Requirement | Python 3.14.2 | Python 3.12.10 |
|---|---:|---:|
| pandas | 2.3.3 | 3.0.3 |
| numpy | 2.4.0 | 2.5.0 |
| matplotlib | 3.10.8 | 3.11.0 |
| seaborn | 0.13.2 | 0.13.2 |
| plotly | 7.2.0 | 7.1.0 |
| scikit-learn | 1.9.1 | 1.9.1 |
| xgboost | 3.4.1 | 3.4.1 |
| shap | 0.54.1 | 0.54.1 |
| sqlalchemy | 2.1.9 | 2.0.51 |
| psycopg2-binary | 2.9.13 | 2.9.13 |
| pymysql | 1.2.4 | 1.2.4 |
| python-dotenv | 1.2.4 | 1.2.4 |
| jupyter | 1.1.1 | 1.1.1 |
| streamlit | 1.67.0 | 1.67.0 |

## Import validation

Pylance found no unresolved project imports in the workspace. The following
modules were imported successfully in both Python 3.14.2 and Python 3.12.10:

```text
database
src.data_processing
src.dashboard_data
src.dashboard_ui
src.feature_engineering
src.model_training
src.model_evaluation
src.prediction
```

The ML helper modules are importable but are not part of the observed Streamlit
startup path. Their imports do not demonstrate ML pipeline integration.

## Compatibility and dependency notes

- Streamlit 1.67.0 metadata declares Python `>=3.11`; both tested interpreters
  meet this.
- Package resolver checks are clean in both environments. This does not prove
  all untested code paths or future unpinned installs are compatible.
- The current MySQL runtime uses PyMySQL. `psycopg2-binary` is also declared,
  corresponding to the PostgreSQL references in the root README; it was not
  observed in the Streamlit database path.
- The PyMySQL distribution version is 1.2.4. Its module's `__version__`
  compatibility field reports 2.2.8; the package source identifies 1.2.4 as
  `VERSION_STRING`. The distribution metadata is used in the table above.
- No Playwright Python package is installed. Integrated VS Code browser
  automation was available and used; no package was installed.

## Phase result

**PASS** for package presence, module importability, and resolver consistency
in the two observed interpreters. **No finding** of a missing declared package
or a broken dependency requirement. Reproducible installation remains
unverified because versions are not pinned and the project has no virtual
environment.
