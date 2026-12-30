"""
Unit tests for the CurrencyConverter class, verifying both live API and manual fallback logic.
"""

import os
import sys

import pytest
import requests

_test_file_path = os.path.abspath(__file__)
_tests_dir = os.path.dirname(_test_file_path)
_project_root = os.path.dirname(_tests_dir)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
from currency import CurrencyConverter


@pytest.fixture
def mock_successful_api_response(mocker):
    """Mocks a successful response from the currency API."""
    mock_response = mocker.Mock()
    mock_response.json.return_value = {
        "result": "success",
        "rates": {"USD": 1.0, "EUR": 0.92, "JPY": 150.0, "RUB": 90.0},
    }
    mock_response.raise_for_status.return_value = None
    mocker.patch("requests.get", return_value=mock_response)


@pytest.fixture
def mock_failed_api_response(mocker):
    """Mocks a failed response from the currency API."""
    mocker.patch(
        "requests.get", side_effect=requests.exceptions.RequestException("API is down")
    )


def test_live_conversion_successful(mock_successful_api_response):
    """Tests a successful conversion using a mocked live API."""
    converter = CurrencyConverter(use_live_api=True)
    result = converter.convert(100, "EUR", "JPY")
    assert "error" not in result
    assert result["symbol"] == "¥"
    assert abs(result["amount"] - 16304.34) < 0.01


def test_api_failure_fallback_to_manual(mock_failed_api_response):
    """Tests if the converter correctly falls back to manual rates on API failure."""
    converter = CurrencyConverter(use_live_api=True)
    assert not converter.use_live_api
    result = converter.convert(100, "EUR", "USD")
    assert "error" not in result
    assert result["amount"] == 108.0


def test_manual_conversion_works_as_expected():
    """Tests a direct manual conversion without attempting to use the API."""
    converter = CurrencyConverter(use_live_api=False)
    result = converter.convert(100, "EUR", "USD")
    assert "error" not in result
    assert result["amount"] == 108.0
    assert result["symbol"] == "$"
