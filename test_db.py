import os
import sqlite3
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch

import db


class TestDB(unittest.TestCase):
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(
            delete=False, suffix=".db"
        )
        self.temp_file.close()
        self.original_db_name = db.DB_NAME
        db.DB_NAME = self.temp_file.name
        db.init_db()

    def tearDown(self):
        db.DB_NAME = self.original_db_name
        try:
            os.unlink(self.temp_file.name)
        except (PermissionError, FileNotFoundError):
            pass

    def test_init_db_creates_table(self):
        with sqlite3.connect(self.temp_file.name) as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name='rates'"
            )
            self.assertIsNotNone(cur.fetchone())

    def test_save_rate_new_record(self):
        self.assertTrue(db.save_rate(1, "USD", 90.5))
        self.assertAlmostEqual(db.get_saved_rate("USD"), 90.5)

    def test_save_rate_update_existing(self):
        db.save_rate(1, "USD", 90.5)
        db.save_rate(1, "USD", 92.0)
        self.assertAlmostEqual(db.get_saved_rate("USD"), 92.0)

    def test_save_rate_date_format(self):
        db.save_rate(1, "USD", 90.0)
        with sqlite3.connect(self.temp_file.name) as conn:
            row = conn.execute(
                "SELECT fetched_at FROM rates WHERE id=1"
            ).fetchone()
        datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")

    def test_save_rate_multiple_currencies(self):
        db.save_rate(1, "USD", 90.0)
        db.save_rate(2, "EUR", 98.0)
        self.assertAlmostEqual(db.get_saved_rate("USD"), 90.0)
        self.assertAlmostEqual(db.get_saved_rate("EUR"), 98.0)

    def test_save_rate_edge_cases(self):
        self.assertTrue(db.save_rate(1, "ZERO", 0.0))
        self.assertAlmostEqual(db.get_saved_rate("ZERO"), 0.0)

    def test_save_rate_database_connection_error(self):
        with patch("db.sqlite3.connect", side_effect=sqlite3.Error("fail")):
            self.assertFalse(db.save_rate(1, "USD", 90.0))

    def test_save_rate_commit_error(self):
        with patch("db.sqlite3.connect") as mock_conn:
            mock_conn.return_value.__enter__.return_value.commit.side_effect = (
                sqlite3.Error("commit error")
            )
            self.assertFalse(db.save_rate(1, "USD", 90.0))

    def test_save_rate_parameter_types(self):
        self.assertTrue(db.save_rate(1, "USD", 90.0))
        self.assertFalse(db.save_rate(1, "USD", "not-a-number"))

    def test_save_rate_sql_injection_protection(self):
        injected = "USD'; DROP TABLE rates; --"
        db.save_rate(1, injected, 90.0)
        self.assertAlmostEqual(db.get_saved_rate(injected), 90.0)
        with sqlite3.connect(self.temp_file.name) as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        self.assertIn(("rates",), tables)

    def test_get_saved_rate_success(self):
        db.save_rate(1, "USD", 91.2)
        self.assertAlmostEqual(db.get_saved_rate("USD"), 91.2)

    def test_get_saved_rate_default_currency(self):
        db.save_rate(1, "RUB", 1.0)
        self.assertAlmostEqual(db.get_saved_rate("RUB"), 1.0)

    def test_get_saved_rate_nonexistent_currency(self):
        self.assertEqual(db.get_saved_rate("UNKNOWN"), 0.0)

    def test_get_saved_rate_empty_database(self):
        self.assertEqual(db.get_saved_rate("USD"), 0.0)

    def test_get_saved_rate_multiple_currencies(self):
        db.save_rate(1, "USD", 90.0)
        db.save_rate(2, "EUR", 99.0)
        self.assertEqual(db.get_saved_rate("USD"), 90.0)
        self.assertEqual(db.get_saved_rate("EUR"), 99.0)

    def test_get_saved_rate_case_sensitivity(self):
        db.save_rate(1, "USD", 90.0)
        self.assertEqual(db.get_saved_rate("usd"), 0.0)

    def test_get_saved_rate_sql_injection_protection(self):
        injected = "' OR '1'='1"
        self.assertEqual(db.get_saved_rate(injected), 0.0)

    def test_get_saved_rate_database_connection_error(self):
        with patch("db.sqlite3.connect", side_effect=sqlite3.Error("fail")):
            self.assertEqual(db.get_saved_rate("USD"), 0.0)


if __name__ == "__main__":
    unittest.main()
