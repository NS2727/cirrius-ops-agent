"""Tests for fetch_harvest_budget.py (pre-read skill)."""
import subprocess
from unittest.mock import patch, MagicMock

import pytest


def test_weeks_remaining_future_date():
    """weeks_remaining returns correct positive count for a future end date."""
    from fetch_harvest_budget import weeks_remaining

    result = weeks_remaining("2026-05-31", "2026-04-22")
    # 39 days → 5 full weeks
    assert result == 5


def test_weeks_remaining_past_date_returns_zero():
    """weeks_remaining returns 0 when end_date is in the past."""
    from fetch_harvest_budget import weeks_remaining

    result = weeks_remaining("2026-01-01", "2026-04-22")
    assert result == 0


def test_weeks_remaining_none_end_date():
    """weeks_remaining returns None when end_date_str is None."""
    from fetch_harvest_budget import weeks_remaining

    assert weeks_remaining(None, "2026-04-22") is None


def test_weeks_remaining_invalid_format():
    """weeks_remaining returns None for an unparseable end date string."""
    from fetch_harvest_budget import weeks_remaining

    assert weeks_remaining("not-a-date", "2026-04-22") is None


def test_compute_invoice_data_no_matching_project():
    """compute_invoice_data returns zeros when no invoices reference the project."""
    from fetch_harvest_budget import compute_invoice_data

    invoices = [
        {
            "line_items": [{"project": {"id": 999}, "amount": 1000.0}],
            "state": "open",
            "number": "INV-001",
            "issue_date": "2026-04-01",
        }
    ]
    result = compute_invoice_data(invoices, project_id=123)
    assert result["all_time_invoiced"] == 0.0
    assert result["total_outstanding"] == 0.0
    assert result["outstanding_invoices"] == []


def test_compute_invoice_data_open_invoice():
    """compute_invoice_data counts open invoices as outstanding."""
    from fetch_harvest_budget import compute_invoice_data

    invoices = [
        {
            "line_items": [{"project": {"id": 42}, "amount": 5000.0}],
            "state": "open",
            "number": "INV-100",
            "issue_date": "2026-04-01",
        }
    ]
    result = compute_invoice_data(invoices, project_id=42)
    assert result["all_time_invoiced"] == 5000.0
    assert result["total_outstanding"] == 5000.0
    assert len(result["outstanding_invoices"]) == 1


def test_compute_invoice_data_paid_not_outstanding():
    """compute_invoice_data does not count paid invoices as outstanding."""
    from fetch_harvest_budget import compute_invoice_data

    invoices = [
        {
            "line_items": [{"project": {"id": 42}, "amount": 3000.0}],
            "state": "paid",
            "number": "INV-200",
            "issue_date": "2026-03-01",
        }
    ]
    result = compute_invoice_data(invoices, project_id=42)
    assert result["all_time_invoiced"] == 3000.0
    assert result["total_outstanding"] == 0.0
    assert result["outstanding_invoices"] == []


def test_get_env_uses_1password():
    """get_env returns credentials from 1Password when op CLI is available."""
    from fetch_harvest_budget import get_env

    def mock_op_run(cmd, **kwargs):
        result = MagicMock()
        if "api_token" in cmd[-1]:
            result.stdout = "fake-token\n"
        else:
            result.stdout = "fake-account-id\n"
        return result

    with patch("fetch_harvest_budget.shutil.which", return_value="/usr/local/bin/op"), \
         patch("fetch_harvest_budget.subprocess.run", side_effect=mock_op_run):
        token, account_id = get_env()
    assert token == "fake-token"
    assert account_id == "fake-account-id"


def test_get_env_falls_back_to_env_when_op_fails(monkeypatch):
    """get_env falls back to env vars when op CLI raises CalledProcessError."""
    from fetch_harvest_budget import get_env

    monkeypatch.setenv("HARVEST_API_TOKEN", "env-token")
    monkeypatch.setenv("HARVEST_ACCOUNT_ID", "env-account")
    with patch("fetch_harvest_budget.shutil.which", return_value="/usr/local/bin/op"), \
         patch("fetch_harvest_budget.subprocess.run",
               side_effect=subprocess.CalledProcessError(1, "op")):
        token, account_id = get_env()
    assert token == "env-token"
    assert account_id == "env-account"


def test_get_env_falls_back_to_env_when_op_missing(monkeypatch):
    """get_env falls back to env vars when op CLI is not on PATH."""
    from fetch_harvest_budget import get_env

    monkeypatch.setenv("HARVEST_API_TOKEN", "env-token")
    monkeypatch.setenv("HARVEST_ACCOUNT_ID", "env-account")
    with patch("fetch_harvest_budget.shutil.which", return_value=None):
        token, account_id = get_env()
    assert token == "env-token"
    assert account_id == "env-account"


def test_get_env_exits_when_no_credentials(monkeypatch, capsys):
    """get_env exits with code 1 when op is absent and env vars are unset."""
    from fetch_harvest_budget import get_env

    monkeypatch.delenv("HARVEST_API_TOKEN", raising=False)
    monkeypatch.delenv("HARVEST_ACCOUNT_ID", raising=False)
    with patch("fetch_harvest_budget.shutil.which", return_value=None):
        with pytest.raises(SystemExit) as exc_info:
            get_env()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "Harvest credentials not found" in captured.err
