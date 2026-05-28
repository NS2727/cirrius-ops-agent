"""Tests for harvest_budget.py (weekly-status-report skill)."""
import subprocess
from unittest.mock import patch, MagicMock

import pytest


def test_compute_week_range_monday():
    """compute_week_range returns Mon–Fri for a date that is already Monday."""
    from harvest_budget import compute_week_range

    start, end = compute_week_range("2026-04-20")  # Monday
    assert start == "2026-04-20"
    assert end == "2026-04-24"


def test_compute_week_range_midweek():
    """compute_week_range returns the correct Mon–Fri for a mid-week date."""
    from harvest_budget import compute_week_range

    start, end = compute_week_range("2026-04-22")  # Wednesday
    assert start == "2026-04-20"
    assert end == "2026-04-24"


def test_compute_week_range_friday():
    """compute_week_range returns Mon–Fri for a date that is Friday."""
    from harvest_budget import compute_week_range

    start, end = compute_week_range("2026-04-24")  # Friday
    assert start == "2026-04-20"
    assert end == "2026-04-24"


def test_aggregate_entries_empty():
    """aggregate_entries handles an empty list without error."""
    from harvest_budget import aggregate_entries

    result = aggregate_entries([])
    assert result["total_hours"] == 0.0
    assert result["billable_hours"] == 0.0
    assert result["by_task"] == []
    assert result["by_person"] == []


def test_aggregate_entries_billable_only_in_by_person():
    """aggregate_entries only accumulates billable hours under by_person."""
    from harvest_budget import aggregate_entries

    entries = [
        {"hours": 3.0, "billable": True, "task": {"name": "Development"}, "user": {"name": "Alice"}},
        {"hours": 2.0, "billable": False, "task": {"name": "Admin"}, "user": {"name": "Alice"}},
    ]
    result = aggregate_entries(entries)
    assert result["billable_hours"] == 3.0
    assert result["total_hours"] == 5.0
    # Alice should only show 3h (billable only)
    persons = {p["name"]: p["hours"] for p in result["by_person"]}
    assert persons["Alice"] == 3.0


def test_aggregate_entries_multi_task():
    """aggregate_entries groups hours correctly by task."""
    from harvest_budget import aggregate_entries

    entries = [
        {"hours": 1.5, "billable": True, "task": {"name": "Design"}, "user": {"name": "Bob"}},
        {"hours": 2.5, "billable": True, "task": {"name": "Design"}, "user": {"name": "Bob"}},
        {"hours": 1.0, "billable": True, "task": {"name": "Testing"}, "user": {"name": "Carol"}},
    ]
    result = aggregate_entries(entries)
    tasks = {t["task"]: t["hours"] for t in result["by_task"]}
    assert tasks["Design"] == 4.0
    assert tasks["Testing"] == 1.0


def test_get_env_uses_1password():
    """get_env returns credentials from 1Password when op CLI is available."""
    from harvest_budget import get_env

    def mock_op_run(cmd, **kwargs):
        result = MagicMock()
        if "api_token" in cmd[-1]:
            result.stdout = "fake-token\n"
        else:
            result.stdout = "fake-account-id\n"
        return result

    with patch("harvest_budget.shutil.which", return_value="/usr/local/bin/op"), \
         patch("harvest_budget.subprocess.run", side_effect=mock_op_run):
        token, account_id = get_env()
    assert token == "fake-token"
    assert account_id == "fake-account-id"


def test_get_env_falls_back_to_env_when_op_fails(monkeypatch):
    """get_env falls back to env vars when op CLI raises CalledProcessError."""
    from harvest_budget import get_env

    monkeypatch.setenv("HARVEST_API_TOKEN", "env-token")
    monkeypatch.setenv("HARVEST_ACCOUNT_ID", "env-account")
    with patch("harvest_budget.shutil.which", return_value="/usr/local/bin/op"), \
         patch("harvest_budget.subprocess.run",
               side_effect=subprocess.CalledProcessError(1, "op")):
        token, account_id = get_env()
    assert token == "env-token"
    assert account_id == "env-account"


def test_get_env_falls_back_to_env_when_op_missing(monkeypatch):
    """get_env falls back to env vars when op CLI is not on PATH."""
    from harvest_budget import get_env

    monkeypatch.setenv("HARVEST_API_TOKEN", "env-token")
    monkeypatch.setenv("HARVEST_ACCOUNT_ID", "env-account")
    with patch("harvest_budget.shutil.which", return_value=None):
        token, account_id = get_env()
    assert token == "env-token"
    assert account_id == "env-account"


def test_get_env_exits_when_no_credentials(monkeypatch, capsys):
    """get_env exits with code 1 when op is absent and env vars are unset."""
    from harvest_budget import get_env

    monkeypatch.delenv("HARVEST_API_TOKEN", raising=False)
    monkeypatch.delenv("HARVEST_ACCOUNT_ID", raising=False)
    with patch("harvest_budget.shutil.which", return_value=None):
        with pytest.raises(SystemExit) as exc_info:
            get_env()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "Harvest credentials not found" in captured.err
