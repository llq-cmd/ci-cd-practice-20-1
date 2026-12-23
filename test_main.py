import sys
import types
import unittest
from unittest.mock import MagicMock, patch

# Мокаем tkinter, чтобы тесты работали на Linux-сервере без GUI
tk_mock = types.ModuleType("tkinter")
tk_mock.Tk = object
ttk_mock = types.ModuleType("tkinter.ttk")
scrolledtext_mock = types.ModuleType("tkinter.scrolledtext")
tk_mock.ttk = ttk_mock
tk_mock.scrolledtext = scrolledtext_mock
sys.modules["tkinter"] = tk_mock
sys.modules["tkinter.ttk"] = ttk_mock
sys.modules["tkinter.scrolledtext"] = scrolledtext_mock

from main import CurrencyConverterApp


def make_app():
    app = CurrencyConverterApp.__new__(CurrencyConverterApp)
    app.loan_var = MagicMock()
    app.loan_time_var = MagicMock()
    app.annual_interest_var = MagicMock()
    app.base_var = MagicMock()
    app.target_var = MagicMock()
    app.monthly_label = MagicMock()
    app.loan_sum_label = MagicMock()
    app.interest_label = MagicMock()
    app.result_label = MagicMock()
    app.log_text = MagicMock()
    app.loan_sum = 0.0
    app.log = MagicMock()
    return app


class TestMain(unittest.TestCase):
    def test_calculate_loan_success(self):
        app = make_app()
        app.loan_var.get.return_value = "100000"
        app.loan_time_var.get.return_value = "12"
        app.annual_interest_var.get.return_value = "10"
        app.calculate_loan()
        self.assertAlmostEqual(app.loan_sum, 100000.0, places=2)
        app.monthly_label.config.assert_called()

    def test_calculate_loan_invalid_loan_amount(self):
        app = make_app()
        app.loan_var.get.return_value = "-100"
        app.loan_time_var.get.return_value = "12"
        app.annual_interest_var.get.return_value = "10"
        app.calculate_loan()
        self.assertEqual(app.loan_sum, 0.0)

    @patch("main.db.get_saved_rate", return_value=90.0)
    def test_convert_success(self, mock_rate):
        app = make_app()
        app.loan_sum = 90000.0
        app.target_var.get.return_value = "USD"
        app.convert()
        app.result_label.config.assert_called_with(text="Результат: 1000.00 USD")

    @patch("main.db.get_saved_rate", return_value=0.0)
    @patch("main.api.fetch_rates", return_value={})
    def test_convert_none_rate(self, mock_api, mock_rate):
        app = make_app()
        app.loan_sum = 90000.0
        app.target_var.get.return_value = "USD"
        app.convert()
        app.log.assert_called()

    @patch("main.db.get_saved_rate", side_effect=Exception("boom"))
    def test_convert_exception(self, mock_rate):
        app = make_app()
        app.loan_sum = 90000.0
        app.target_var.get.return_value = "USD"
        with self.assertRaises(Exception):
            app.convert()

    @patch("main.api.fetch_rates", return_value={"USD": 90.0, "EUR": 99.0})
    @patch("main.db.save_rate", return_value=True)
    def test_update_db_success(self, mock_save, mock_fetch):
        app = make_app()
        app.update_db()
        self.assertTrue(mock_save.called)

    @patch("main.api.fetch_rates", return_value={})
    def test_update_db_empty_rates(self, mock_fetch):
        app = make_app()
        app.update_db()
        app.log.assert_called()


if __name__ == "__main__":
    unittest.main()
