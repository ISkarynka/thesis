# Local deployment

Use Python 3.12 with the versions in [requirements.txt](../requirements.txt). The application starts with the populated SQLite file at database/credsupervise.sqlite3.

## Start

Run the following from the repository root in an activated virtual environment.

~~~bash
python -m pip install -r requirements.txt
python -m deployment.run
~~~

The browser address is http://127.0.0.1:8501. The health path at that address is /_stcore/health. Ctrl+C stops the process.

| Setting | Default | Purpose |
| --- | --- | --- |
| CREDSUPERVISE_PORT | 8501 | Optional local TCP port |
| --port | Uses the environment value or 8501 | Sets the port for this launch |

The launcher binds to 127.0.0.1. It disables Streamlit usage statistics for the demo. The configured database path is relative to the application package.

## Initialise the database

~~~bash
python -m database.init_db
~~~

This regenerates the SQLite snapshot from the repository's four aggregate exports. If the browser shows the missing-database message, run the initializer from the repository root, then reload.

## Verify the installation

~~~bash
python -m unittest discover -s tests -v
~~~

If port 8501 is already occupied, use python -m deployment.run --port 8502 and open http://127.0.0.1:8502.
