from contextlib import closing
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from database import EVALUATION_PANELS, FEATURE_SETS
from database.init_db import DATA_DIR, build_database
from database import results

APP = Path(__file__).resolve().parents[1] / "app.py"


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name)
        cls.database = build_database(cls.folder / "verified.sqlite3")

    def test_import_passes_integrity_and_foreign_key_checks(self):
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(connection.execute("PRAGMA user_version").fetchone(), (2,))
            self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_results_match_all_four_csv_exports(self):
        metrics = pd.read_csv(DATA_DIR / "freddie_model_metrics.csv")
        all_importance = pd.read_csv(DATA_DIR / "freddie_shap_importance.csv")
        all_summaries = pd.read_csv(DATA_DIR / "freddie_xai_summary.csv")
        all_curves = pd.read_csv(DATA_DIR / "freddie_deletion_curves.csv")
        with patch.object(results, "DATABASE_PATH", self.database):
            for feature_set in FEATURE_SETS:
                with self.subTest(feature_set=feature_set):
                    actual = results.load_results(feature_set)
                    score_rows = metrics[metrics.feature_set == feature_set].drop(columns="feature_set")
                    importance = all_importance[all_importance.feature_set == feature_set]
                    top = importance.sort_values(["importance_pct", "feature"], ascending=[False, True]).head(10)
                    summary = all_summaries[all_summaries.feature_set == feature_set]
                    curves = all_curves[all_curves.feature_set == feature_set]
                    for observed, expected, order in (
                        (actual.models, score_rows, ["model"]),
                        (actual.importance, top.drop(columns="feature_set"), ["feature"]),
                        (actual.summaries.drop(columns="feature_set_id"), summary.drop(columns="feature_set"), ["panel"]),
                        (actual.curves, curves.drop(columns="feature_set"), ["panel", "method", "n_groups"]),
                    ):
                        pd.testing.assert_frame_equal(
                            observed[expected.columns].sort_values(order).reset_index(drop=True),
                            expected.sort_values(order).reset_index(drop=True),
                            check_dtype=False, check_exact=False, rtol=1e-12, atol=1e-12,
                        )

    def test_bad_metric_and_unknown_foreign_key_are_rejected(self):
        with closing(sqlite3.connect(self.database)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("UPDATE model_metrics SET roc_auc = ?", (1.5,))
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    "INSERT INTO model_metrics VALUES (?, ?, ?, ?, ?)",
                    (999, "XGBoost", 0.8, 0.02, 25),
                )

    def test_application_database_connection_is_read_only(self):
        with patch.object(results, "DATABASE_PATH", self.database):
            with closing(results.connect_results()) as connection:
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM model_metrics").fetchone(), (6,))
                with self.assertRaises(sqlite3.OperationalError) as failure:
                    connection.execute("CREATE TABLE write_test (id INTEGER)")
                self.assertEqual(failure.exception.sqlite_errorcode, sqlite3.SQLITE_READONLY)

    def test_failed_import_preserves_existing_database(self):
        data = self.folder / "invalid_data"
        shutil.copytree(DATA_DIR, data)
        source = data / "freddie_model_metrics.csv"
        source.write_text(source.read_text().replace("roc_auc", "unknown_metric", 1))
        before = self.database.read_bytes()
        with self.assertRaisesRegex(ValueError, "unexpected columns"):
            build_database(self.database, data)
        self.assertEqual(self.database.read_bytes(), before)

    def test_app_reads_sqlite_and_exports_a_demo_scenario(self):
        with patch.object(results, "DATABASE_PATH", self.database):
            app = AppTest.from_file(str(APP)).run()
            self.assertFalse(app.exception)
            self.assertFalse(app.error)
            app.selectbox(key="feature_set").select("without_fico").run()
            self.assertFalse(app.exception)
            self.assertAlmostEqual(app.dataframe[1].value.iloc[1].roc_auc, 0.7379893644)
            app.selectbox(key="evaluation_panel").select(list(EVALUATION_PANELS)[1]).run()
            self.assertFalse(app.exception)
            self.assertAlmostEqual(app.dataframe[2].value.iloc[0]["TreeSHAP"], 2.205445051)
            app.button(key="demo_preset").click().run()
            self.assertFalse(app.exception)
            self.assertIn("Simulated PD 4.65%", app.code[0].value)
            self.assertEqual(len(app.get("download_button")), 1)

    def test_app_reports_missing_database(self):
        with patch.object(results, "DATABASE_PATH", self.folder / "missing.sqlite3"):
            app = AppTest.from_file(str(APP)).run()
            self.assertFalse(app.exception)
            self.assertIn("The SQLite results are unavailable", app.error[0].value)
            self.assertFalse(results.DATABASE_PATH.exists())


if __name__ == "__main__":
    unittest.main()
