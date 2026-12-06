# CredSupervise

CredSupervise is a local FinTech Lab II dashboard for reviewing credit-risk models and explanations. Its primary users are credit-risk analysts and model validators. It compares logistic regression and XGBoost on the Freddie Mac 2023 sample. Reviewers can inspect feature importance, compare TreeSHAP with LIME and work through a preset mortgage scenario with a text report.

## Architecture and data

The research notebook trains and evaluates the models offline and exports four aggregate CSV files. The initializer imports the exports into SQLite. The Streamlit dashboard queries the selected feature set through a read-only Python database connection and displays it with Plotly. The illustrative scenario uses its own calculation module.

- [System architecture](docs/architecture.md)
- [Data model and ER diagram](docs/data-layer.md)
- [Wireframes](docs/ui-wireframes.pdf) and [user flow](docs/user-flow.md)
- [In-process interface specification](docs/interfaces.md)

## Local installation and deployment

The demo and automated tests use Python 3.12. To regenerate the schema, use Python linked to SQLite 3.37 or newer for STRICT tables.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m deployment.run
~~~

Open http://127.0.0.1:8501. On Windows, use .venv\Scripts\Activate.ps1 from PowerShell to activate the environment. The launcher binds to the loopback address. See [deployment instructions](deployment/README.md) for the port setting, health check and troubleshooting.

## Database initialisation

The repository includes database/credsupervise.sqlite3. Run the initializer to build a fresh snapshot from the four aggregate CSVs.

~~~bash
python -m database.init_db
~~~

The initializer validates the CSV headers, result coverage, SQLite integrity and foreign keys before replacing the generated snapshot. Use --data-dir and --output to build an independent copy. Regenerating the CSV outputs from thesis2.ipynb requires the separate Freddie Mac sample files and the notebook's ML dependencies.

## Use the demo

1. Open **Model results** and choose a feature set in the sidebar.
2. Open **SHAP vs. LIME** and switch between the two held-out loan panels.
3. In **Demo simulator**, apply the preset changes on the restructuring case.
4. Open **Demo report** to download the illustrative calculation and its inputs.

See the [verified screens](screenshots/README.md). The [first runnable SQLite version](https://github.com/ISkarynka/thesis/tree/2795c0f2f4ffa310d1d776a06a423269a88b6d62) is Version 1. This submission contains Version 2.

## Verify the application

~~~bash
python -m unittest discover -s tests -v
~~~

The tests cover scenario inputs and outputs, SQLite constraints, data parity with the notebook exports, the dashboard workflow and missing-database errors. See the [testing, security and performance report](docs/testing-security-performance.pdf) for results and browser evidence.

## Scope and limitations

SQLite contains one aggregate experiment snapshot. The mortgage examples use preset inputs and an illustrative formula. Live scoring, research run history and an authenticated shared deployment are future work.

See the [final report](final_report.pdf) and the [submission checklist](docs/lab2-checklist.md).
