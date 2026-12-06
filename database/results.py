"""Read the selected feature set from the bundled SQLite database."""

from contextlib import closing
from dataclasses import dataclass
import sqlite3

import pandas as pd

from . import DATABASE_PATH, DATASET_NAME, DATASET_VERSION, EVALUATION_PANELS, FEATURE_SET_VERSION


@dataclass(frozen=True)
class EvaluationResults:
    models: pd.DataFrame
    importance: pd.DataFrame
    summaries: pd.DataFrame
    curves: pd.DataFrame


def connect_results():
    # URI mode=ro protects the distributed result snapshot.
    uri = f"{DATABASE_PATH.resolve().as_uri()}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def load_results(feature_set):
    with closing(connect_results()) as connection:
        feature = connection.execute(
            """SELECT f.feature_set_id
               FROM feature_sets AS f
               JOIN dataset_versions AS d USING (dataset_id)
               WHERE d.name = ? AND d.version = ? AND f.name = ? AND f.version = ?""",
            (DATASET_NAME, DATASET_VERSION, feature_set, FEATURE_SET_VERSION),
        ).fetchone()
        if feature is None:
            raise ValueError("The requested feature set is unavailable")
        models = pd.read_sql_query(
            """SELECT model, roc_auc, brier, n_test
               FROM model_metrics WHERE feature_set_id = ? ORDER BY model""",
            connection, params=feature,
        )
        importance = pd.read_sql_query(
            """SELECT feature, importance_pct FROM shap_importance
               WHERE feature_set_id = ?
               ORDER BY importance_pct DESC, feature LIMIT 10""",
            connection, params=feature,
        )
        summaries = pd.read_sql_query(
            "SELECT * FROM xai_summary WHERE feature_set_id = ?",
            connection, params=feature,
        )
        curves = pd.read_sql_query(
            """SELECT panel, method, n_groups, mean_shift_pp FROM deletion_curves
               WHERE feature_set_id = ? ORDER BY panel, method, n_groups""",
            connection, params=feature,
        )
    if (
        len(models) != 2 or importance.empty
        or set(summaries["panel"]) != EVALUATION_PANELS.keys()
        or set(curves["panel"]) != EVALUATION_PANELS.keys()
    ):
        raise ValueError("The selected feature set has incomplete results")
    return EvaluationResults(models, importance, summaries, curves)
