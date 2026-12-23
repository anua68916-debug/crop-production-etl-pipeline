import sqlite3
import tempfile
import unittest
from pathlib import Path

import api


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = api.DB_PATH
        api.DB_PATH = Path(self.temp_dir.name) / "test_crops.db"

        with sqlite3.connect(api.DB_PATH) as conn:
            conn.execute("""
                CREATE TABLE crop_production (
                    State_Name TEXT,
                    Crop TEXT,
                    Area REAL,
                    Production REAL,
                    production_unit TEXT
                )
            """)
            conn.executemany(
                """
                INSERT INTO crop_production
                    (State_Name, Crop, Area, Production, production_unit)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    ("Karnataka", "Rice", 2, 4, "tonnes"),
                    ("Karnataka", "Rice", 3, 6, "tonnes"),
                    ("Tamil Nadu", "Rice", 2, 20, "tonnes"),
                    ("Karnataka", "Coconut", 1, 200, "nuts"),
                ],
            )

            conn.execute("""
                CREATE TABLE pipeline_runs (
                    run_id INTEGER PRIMARY KEY,
                    completed_at TEXT,
                    status TEXT,
                    records_loaded INTEGER,
                    rows_before INTEGER,
                    duplicate_rows INTEGER,
                    missing_production INTEGER,
                    missing_area INTEGER,
                    non_positive_area INTEGER,
                    negative_production INTEGER,
                    error_message TEXT
                )
            """)
            conn.execute(
                """
                INSERT INTO pipeline_runs (
                    run_id, completed_at, status, records_loaded,
                    rows_before, duplicate_rows, missing_production,
                    missing_area, non_positive_area, negative_production,
                    error_message
                )
                VALUES (1, '2026-12-20 12:00:00', 'success', 2,
                        3, 0, 1, 0, 0, 0, NULL)
                """
            )

        conn.close()

    def tearDown(self):
        api.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_production_filter_ignores_state_capitalization(self):
        rows = api.production(state="karnataka", limit=5)

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["crop"], "Rice")
        self.assertEqual(rows[0]["production_tonnes"], 10.0)
        self.assertEqual(rows[0]["area_hectares"], 5.0)
        self.assertEqual(rows[0]["weighted_yield_tonnes_per_hectare"], 2.0)

    def test_pipeline_runs_returns_quality_counts(self):
        rows = api.pipeline_runs(limit=10)

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "success")
        self.assertEqual(rows[0]["records_loaded"], 2)
        self.assertEqual(rows[0]["missing_production"], 1)


if __name__ == "__main__":
    unittest.main()