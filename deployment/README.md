# Local deployment

Run the app from the project directory containing `app.py`. Use Python 3.12 and the packages pinned in `requirements.txt`. Follow the [installation commands](../README.md#installation-and-launch) for your operating system and use that virtual environment interpreter in place of `python` in the examples below.

## Start the application

Start the app with the local launcher.

```bash
python -m deployment.run
```

Open `http://127.0.0.1:8501`. Press Ctrl+C in the terminal to stop the server. The launcher binds to `127.0.0.1`, enables headless mode and disables Streamlit usage statistics for the demo.

## Set the port

The optional `CREDSUPERVISE_PORT` environment variable sets the local port. Valid values are 1 to 65535. The default is `8501`. The `--port` command-line option takes precedence.

**macOS and Linux**

```bash
CREDSUPERVISE_PORT=8502 python -m deployment.run
```

**Windows PowerShell**

```powershell
$env:CREDSUPERVISE_PORT = '8502'
python -m deployment.run
```

Open `http://127.0.0.1:8502` for either example. You can also use `python -m deployment.run --port 8502` on either platform.

## Initialise SQLite

The app opens `database/credsupervise.sqlite3` in read-only mode. Use the command below to rebuild the supplied snapshot from `data/`. The command requires Python linked to SQLite 3.37 or newer.

```bash
python -m database.init_db
```

Use `python -m database.init_db --output demo-snapshot.sqlite3` for a separate rebuild. The initializer replaces an existing snapshot only after the new database passes its checks.

## Verify the deployment

1. Open the dashboard and check that **Demo queue** displays the preset cases.
2. Open **Model results** and select a feature set to confirm the SQLite read.
3. Choose **Restructuring example**, click **Apply example changes**, and confirm **Demo simulator** shows 4.65%.
4. Download the text file from **Demo report**.

The service health check is `http://127.0.0.1:8501/_stcore/health` on the default port. A running service returns `ok`. Run `python -m unittest discover -s tests -v` to verify the application and database from the command line.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Streamlit import fails | Install `requirements.txt` with the interpreter used to start the app. |
| Port is already occupied | Launch with `--port 8502` and open the matching browser address. |
| SQLite results are unavailable | Run the database initializer from the project directory, then refresh. |
