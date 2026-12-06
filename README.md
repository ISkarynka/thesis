# CredSupervise

CredSupervise is a local FinTech Lab II dashboard for reviewing credit-risk models and their explanations. It compares logistic regression and XGBoost on the Freddie Mac 2023 sample. This package contains Version 2 of the application.

## Features

- Compare ROC-AUC, Brier score and TreeSHAP feature importance across three feature sets.
- Compare TreeSHAP and LIME on two held-out loan panels.
- Adjust the debt-to-income ratio, combined loan-to-value ratio and borrower count of a preset mortgage case.
- Review the illustrative result and download its inputs and outcome as a text report.

## Architecture and technologies

`thesis2.ipynb` trains and evaluates the models offline and exports four aggregate CSV files. The initializer loads these files into SQLite. The dashboard reads evaluation results from SQLite, and the scenario module calculates the illustrative mortgage result from the sidebar inputs.

| Component | Technology |
| --- | --- |
| Local interface and charts | Streamlit and Plotly |
| Database access and scenario logic | Python, pandas and `sqlite3` |
| Evaluation snapshot | SQLite and aggregate CSV exports |
| Offline model evaluation | Logistic regression, XGBoost, TreeSHAP and LIME |

See the [system architecture](docs/architecture.md), [data model](docs/data-layer.md), [wireframes](docs/ui-wireframes.pdf) and [interface specification](docs/interfaces.md).

## Installation and launch

Use Python 3.12. Run the commands from the project directory containing `app.py` and `requirements.txt`.

**macOS and Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m deployment.run
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m deployment.run
```

Open `http://127.0.0.1:8501` in your browser. Press Ctrl+C in the terminal to stop the app.

In the examples below, use the same virtual environment interpreter in place of `python`.

## Configuration

| Setting | Default | Effect |
| --- | --- | --- |
| `CREDSUPERVISE_PORT` | `8501` | Optional local TCP port from 1 to 65535. |
| `--port` | Environment value or `8501` | Overrides the port for this launch. |

For example, run `python -m deployment.run --port 8502` using the virtual environment's interpreter and open `http://127.0.0.1:8502`.

## Database setup

The app starts with the populated `database/credsupervise.sqlite3` included in the repository. To regenerate it, use Python linked to SQLite 3.37 or newer and run the following command using the virtual environment's interpreter.

```bash
python -m database.init_db
```

The initializer imports the four CSV exports in `data/` and checks result coverage, integrity and foreign keys before replacing the SQLite file. The `--data-dir` and `--output` options allow you to build a copy separately. The included CSVs support the dashboard. Rerunning the offline experiment requires the original Freddie Mac data and the notebook's ML dependencies.

## Demo workflow

1. Open **Model results** and choose a feature set in the sidebar.
2. Open **SHAP vs. LIME** and select an evaluation panel.
3. Select **Restructuring example**, open **Demo simulator** and click **Apply example changes**. The simulated probability in this example is 4.65%.
4. Open **Demo report** and download `Demo_Report_DEMO-668.txt`.

See the [verified screens](screenshots/README.md). The [first runnable SQLite version](https://github.com/ISkarynka/thesis/tree/2795c0f2f4ffa310d1d776a06a423269a88b6d62) is Version 1.

## Testing

Run the test suite from the project directory.

```bash
python -m unittest discover -s tests -v
```

The tests cover scenario inputs and outputs, SQLite constraints, parity with the four CSV exports, the Streamlit workflow and missing-database errors. See the [testing, security and performance report](docs/testing-security-performance.pdf) for results.

## Deployment

The configuration in `deployment/run.py` starts Streamlit on `127.0.0.1`. It uses the project directory to resolve the application and database files. Follow the [deployment instructions](deployment/README.md) to set the port, check the service and rebuild the database.

## Limitations

The app uses one exported experiment snapshot and is intended for a single local reviewer. The mortgage simulation uses preset examples and an illustrative formula. Live scoring, research run history and an authenticated shared deployment are future work.

See the [final report](final_report.pdf) and the [submission checklist](docs/lab2-checklist.md).
