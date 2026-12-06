"""Build the local SQLite dashboard from the notebook's CSV exports."""

import argparse
from collections import defaultdict
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile

from . import (
    DATABASE_PATH,
    DATASET_NAME,
    DATASET_VERSION,
    EVALUATION_PANELS,
    FEATURE_SET_VERSION,
    FEATURE_SETS,
)

SCHEMA_DIR = Path(__file__).resolve().parent
DATA_DIR = SCHEMA_DIR.parent / "data"
RESULT_TABLES = ("model_metrics", "shap_importance", "xai_summary", "deletion_curves")
MODEL_NAMES = {"Logistic Regression", "XGBoost"}
METHODS = {"TreeSHAP", "LIME", "Random"}


def read_export(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or sorted(reader.fieldnames) != sorted(columns):
            raise ValueError(f"{path.name} has unexpected columns")
        rows = list(reader)
    if not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError(f"{path.name} is empty or contains an incomplete row")
    return rows


def import_exports(connection, data_dir):
    exports = {}
    for table in RESULT_TABLES:
        # Table and column identifiers come from the bundled schema.
        columns = [row[1] for row in connection.execute(f"PRAGMA table_info({table})")]
        export_columns = ["feature_set", *columns[1:]]
        path = data_dir / f"freddie_{table}.csv"
        exports[table] = (columns, read_export(path, export_columns))

    features = defaultdict(list)
    for row in exports["shap_importance"][1]:
        features[row["feature_set"]].append(row["feature"])
    if features.keys() != FEATURE_SETS.keys():
        raise ValueError("The exports must cover the three dashboard feature sets")

    dataset = connection.execute(
        """INSERT INTO dataset_versions
           (name, version, source_reference, target_definition, positive_label,
            snapshot_path, schema_json)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            DATASET_NAME,
            DATASET_VERSION,
            "Freddie Mac 2023 origination and performance sample, thesis2.ipynb",
            "90 or more days past due or a specified default event in the available performance history",
            "1",
            "sample_orig_2023.txt",
            json.dumps({"performance_file": "sample_perf_2023.txt", "target": "Ever_90dpd"}),
        ),
    )
    feature_ids = {}
    for code, label in FEATURE_SETS.items():
        feature = connection.execute(
            """INSERT INTO feature_sets (dataset_id, name, version, description, features_json)
               VALUES (?, ?, ?, ?, ?)""",
            (dataset.lastrowid, code, FEATURE_SET_VERSION, label, json.dumps(sorted(features[code]))),
        )
        feature_ids[code] = feature.lastrowid
    connection.executemany("INSERT INTO evaluation_panels (panel) VALUES (?)",
                           [(panel,) for panel in EVALUATION_PANELS])

    for table, (columns, rows) in exports.items():
        values = []
        for row in rows:
            if row["feature_set"] not in feature_ids:
                raise ValueError(f"Unknown feature set in freddie_{table}.csv")
            values.append((feature_ids[row["feature_set"]], *(row[key] for key in columns[1:])))
        placeholders = ", ".join("?" for _ in columns)
        connection.executemany(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})", values)

    for feature_id in feature_ids.values():
        models = connection.execute(
            "SELECT model FROM model_metrics WHERE feature_set_id = ?", (feature_id,)
        )
        summaries = connection.execute(
            "SELECT panel FROM xai_summary WHERE feature_set_id = ?", (feature_id,)
        )
        curves = connection.execute(
            "SELECT DISTINCT panel, method FROM deletion_curves WHERE feature_set_id = ?", (feature_id,)
        )
        if (
            {model for (model,) in models} != MODEL_NAMES
            or {panel for (panel,) in summaries} != EVALUATION_PANELS.keys()
            or set(curves) != {(panel, method) for panel in EVALUATION_PANELS for method in METHODS}
        ):
            raise ValueError("Each feature set needs both models and complete explanation panels")


def build_database(output=DATABASE_PATH, data_dir=DATA_DIR):
    output = Path(output).resolve()
    data_dir = Path(data_dir).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, suffix=".sqlite3", delete=False) as handle:
        staging = Path(handle.name)
    try:
        with closing(sqlite3.connect(staging)) as connection:
            for name in ("01_schema.sql", "02_evaluation_schema.sql"):
                connection.executescript((SCHEMA_DIR / name).read_text(encoding="utf-8"))
            with connection:
                import_exports(connection, data_dir)
            if connection.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("SQLite integrity check failed")
            if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
                raise ValueError("SQLite foreign key check failed")
        # Replace the previous snapshot only after the new database fully validates.
        staging.replace(output)
    finally:
        staging.unlink(missing_ok=True)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR, help="directory containing the four exports")
    parser.add_argument("--output", type=Path, default=DATABASE_PATH, help="SQLite database to build")
    args = parser.parse_args()
    try:
        output = build_database(args.output, args.data_dir)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"Could not build the results database: {error}\n")
    print(f"Built {output}")


if __name__ == "__main__":
    main()
