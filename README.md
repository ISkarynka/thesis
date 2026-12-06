# CredSupervise

CredSupervise is a local FinTech Lab II dashboard for reviewing credit-risk models and their explanations. It compares logistic regression and XGBoost on the Freddie Mac 2023 sample. The dashboard displays model performance, TreeSHAP feature importance, and TreeSHAP versus LIME evaluation results. Its built-in mortgage scenarios use an illustrative formula and support a text report download.

## Architecture

The research notebook trains and evaluates the models offline and exports four aggregate CSV files. The database initializer imports those exports into SQLite. Streamlit queries the selected feature set through the Python database module and visualises the results with Plotly.

See the [data model and ER diagram](docs/data-layer.md) and the [submission checklist](docs/lab2-checklist.md).

## Local installation and deployment

The demo was verified with Python 3.12. To build the database from SQL, use Python linked to SQLite 3.37 or newer for STRICT tables.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
~~~

Open http://127.0.0.1:8501. On Windows, activate the environment with .venv\Scripts\Activate.ps1 from PowerShell. All dashboard reads use the bundled local database. Keep the database in its repository location.

## Database initialisation

A populated database is included at database/credsupervise.sqlite3. The initializer regenerates it from the supplied aggregate exports.

~~~bash
python -m database.init_db
~~~

The initializer validates the CSV headers, the result sets, SQLite integrity and foreign keys before replacing the generated snapshot. Use --data-dir and --output to build an independent copy. Regenerating the CSV outputs themselves requires the separate Freddie Mac sample files and the ML dependencies used in thesis2.ipynb.

## Usage

1. Open **Model results** and choose a feature set in the sidebar.
2. Open **SHAP vs. LIME** and switch between the two held-out loan panels.
3. In **Demo simulator**, apply the preset changes on the restructuring case.
4. Open **Demo report** to download the illustrative scenario and its inputs.

## Tests

~~~bash
python -m unittest discover -s tests -v
~~~

The tests compare SQLite queries with the notebook exports, check database constraints and validate the Streamlit workflow and missing-database message. They use temporary databases.

## Limitations

The dashboard uses one exported experiment snapshot. The scenario calculator uses an illustrative formula. Authentication, live model inference, user-managed loan records and a shared deployment are planned for later versions.
