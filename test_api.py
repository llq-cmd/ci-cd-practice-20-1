import unittest
from unittest.mock import MagicMock, patch
import requests

import api


class TestAPI(unittest.TestCase):
    @patch("api.requests.get")
    def test_fetch_rates_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "Valute": {"USD": {"Value": 90.5}}
        }
        mock_get.return_value = mock_response
        rates = api.fetch_rates()
        self.assertEqual(rates["USD"], 90.5)
        self.assertEqual(rates["RUB"], 1.0)

    @patch("api.requests.get")
    def test_fetch_rates_success_without_success_field(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "Valute": {"EUR": {"Value": 99.0}}
        }
        mock_get.return_value = mock_response
        rates = api.fetch_rates()
        self.assertEqual(rates["EUR"], 99.0)

    @patch("api.requests.get")
    def test_fetch_rates_http_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.HTTPError()
        mock_get.return_value = mock_response
        self.assertEqual(api.fetch_rates(), {})

    @patch("api.requests.get")
    def test_fetch_rates_connection_error(self, mock_get):
        mock_get.side_effect = requests.ConnectionError()
        self.assertEqual(api.fetch_rates(), {})

    @patch("api.requests.get")
    def test_fetch_rates_timeout_error(self, mock_get):
        mock_get.side_effect = requests.Timeout()
        self.assertEqual(api.fetch_rates(), {})

    @patch("api.requests.get")
    def test_fetch_rates_empty_valute(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {"Valute": {}}
        mock_get.return_value = mock_response
        self.assertEqual(api.fetch_rates(), {"RUB": 1.0})

    @patch("api.requests.get")
    def test_fetch_rates_malformed_json(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.side_effect = ValueError("bad json")
        mock_get.return_value = mock_response
        self.assertEqual(api.fetch_rates(), {})

    @patch("api.requests.get")
    def test_fetch_rates_ssl_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.SSLError()
        self.assertEqual(api.fetch_rates(), {})


if __name__ == "__main__":
    unittest.main()
