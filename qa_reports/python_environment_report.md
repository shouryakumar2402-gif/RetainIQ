# Phase 2 Python Environment Report

## Summary

| Item | Result |
|---|---|
| VS Code/Pylance-selected interpreter | Python 3.14.2 at `C:\Users\ADNIN\AppData\Local\Programs\Python\Python314\python.exe` |
| Terminal `python` | Python 3.12.10 at `C:\Users\ADNIN\AppData\Local\Programs\Python\Python312\python.exe` |
| Streamlit requirement | Installed Streamlit metadata reports `Requires-Python >=3.11` |
| Compatibility | Both observed interpreters meet that requirement; all inspected project modules imported successfully in both |
| Project virtual environment | None found; both interpreter prefixes equal their base prefixes |
| Isolated install | Not present. Packages are installed into global Python installations. |
| Phase result | Python runtimes are usable; project environment isolation is a Medium-severity configuration failure. |

## Commands and observable results

Terminal `python --version`:

```text
Python 3.12.10
```

Pylance-selected interpreter probe:

```text
Python 3.14.2
Streamlit 1.67.0
Python requirement: >=3.11
```

Project module imports were attempted in both interpreters:

```text
database: IMPORT_OK
src.data_processing: IMPORT_OK
src.dashboard_data: IMPORT_OK
src.dashboard_ui: IMPORT_OK
src.feature_engineering: IMPORT_OK
src.model_training: IMPORT_OK
src.model_evaluation: IMPORT_OK
src.prediction: IMPORT_OK
```

Virtual-environment probes:

```text
project_venv_exists=False
Python 3.14 virtual_environment=False
Python 3.12 virtual_environment=False
```

The root README recommends creating and activating a virtual environment, but
the inspected workspace uses global Python installations. No environment was
created or changed during Phase 2.

## Interpretation

- The selected Python 3.14.2 runtime is operational for the project’s imports
  and Streamlit startup observed in Phase 2.
- Terminal `python` resolves to a different supported installation (3.12.10).
  Users must install packages and run the app with the same interpreter to
  avoid “module not found” discrepancies.
- The user’s earlier Python 3.14 issue is not reproduced in the selected
  interpreter: dependencies and imports are available there.
- Runtime compatibility does not certify untested future package versions;
  `requirements.txt` contains no version pins.
- The root README’s Python `3.10+` prerequisite is broader than the currently
  installed Streamlit’s stated `>=3.11` minimum. Both interpreters tested here
  exceed that minimum.

## Recommendation (not applied)

Use an isolated project virtual environment and invoke both pip and Streamlit
through its Python executable. Pin versions only after the project owner
approves a dependency-management change and a validation baseline is agreed.
