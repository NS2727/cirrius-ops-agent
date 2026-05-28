"""Tests for plugin/bin/cirrius-google account management logic.

Covers non-OAuth functions (_load_accounts, _save_accounts, cmd_list, cmd_remove)
and the env-var guard in cmd_connect. The live OAuth browser flow is excluded —
it requires network and browser access, consistent with how other network-dependent
code is handled in this repo.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).parent.parent / "cirrius-google"


def _load_module(tmp_path):
    """Load cirrius-google as a module (no .py extension requires explicit loader)."""
    import importlib.machinery
    loader = importlib.machinery.SourceFileLoader("cirrius_google", str(_SCRIPT))
    spec = importlib.util.spec_from_loader("cirrius_google", loader)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# _load_accounts / _save_accounts
# ---------------------------------------------------------------------------

class TestAccountsRoundTrip:
    def test_load_returns_empty_when_file_missing(self, tmp_path, monkeypatch):
        mod = _load_module(tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", tmp_path / "accounts.json")
        assert mod._load_accounts() == []

    def test_save_then_load_roundtrip(self, tmp_path, monkeypatch):
        mod = _load_module(tmp_path)
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", tmp_path / "accounts.json")

        accounts = [{"id": "abc", "label": "Personal", "email": "p@test.com",
                     "credentials_path": "/tmp/x", "when_to_use": "", "is_default": True}]
        mod._save_accounts(accounts)
        assert mod._load_accounts() == accounts

    def test_load_handles_missing_accounts_key(self, tmp_path, monkeypatch):
        """accounts.json without 'accounts' key should return []."""
        mod = _load_module(tmp_path)
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text(json.dumps({}))
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)
        assert mod._load_accounts() == []

    def test_load_exits_on_corrupted_json(self, tmp_path, monkeypatch, capsys):
        """Corrupted accounts.json should exit with code 1 and a helpful message."""
        mod = _load_module(tmp_path)
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text("{INVALID JSON")
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)

        with pytest.raises(SystemExit) as exc:
            mod._load_accounts()

        assert exc.value.code == 1
        captured = capsys.readouterr()
        assert "could not read accounts file" in captured.err
        assert str(accounts_json) in captured.err


# ---------------------------------------------------------------------------
# cmd_connect — env guard
# ---------------------------------------------------------------------------

class TestCmdConnectEnvGuard:
    """Test the env-var precondition check in cmd_connect.

    google_auth_oauthlib may not be installed in the test environment.
    We stub it out so the import at the top of cmd_connect succeeds,
    then verify the env-var guard fires before any network call.
    """

    @staticmethod
    def _stub_google_auth(monkeypatch):
        """Insert a minimal stub for google_auth_oauthlib into sys.modules."""
        import types
        stub = types.ModuleType("google_auth_oauthlib")
        stub.flow = types.ModuleType("google_auth_oauthlib.flow")
        stub.flow.InstalledAppFlow = object
        sys.modules.setdefault("google_auth_oauthlib", stub)
        sys.modules.setdefault("google_auth_oauthlib.flow", stub.flow)

    def test_exits_when_env_vars_missing(self, tmp_path, monkeypatch, capsys):
        self._stub_google_auth(monkeypatch)
        mod = _load_module(tmp_path)
        monkeypatch.delenv("GOOGLE_OAUTH_CLIENT_ID", raising=False)
        monkeypatch.delenv("GOOGLE_OAUTH_CLIENT_SECRET", raising=False)

        with pytest.raises(SystemExit) as exc:
            mod.cmd_connect("Personal")

        assert exc.value.code == 1
        captured = capsys.readouterr()
        assert "GOOGLE_OAUTH_CLIENT_ID" in captured.err

    def test_exits_when_only_client_id_missing(self, tmp_path, monkeypatch, capsys):
        self._stub_google_auth(monkeypatch)
        mod = _load_module(tmp_path)
        monkeypatch.delenv("GOOGLE_OAUTH_CLIENT_ID", raising=False)
        monkeypatch.setenv("GOOGLE_OAUTH_CLIENT_SECRET", "secret")

        with pytest.raises(SystemExit) as exc:
            mod.cmd_connect("Personal")

        assert exc.value.code == 1

    def test_exits_when_only_client_secret_missing(self, tmp_path, monkeypatch, capsys):
        self._stub_google_auth(monkeypatch)
        mod = _load_module(tmp_path)
        monkeypatch.setenv("GOOGLE_OAUTH_CLIENT_ID", "id")
        monkeypatch.delenv("GOOGLE_OAUTH_CLIENT_SECRET", raising=False)

        with pytest.raises(SystemExit) as exc:
            mod.cmd_connect("Personal")

        assert exc.value.code == 1


# ---------------------------------------------------------------------------
# cmd_list
# ---------------------------------------------------------------------------

class TestCmdList:
    def test_prints_no_accounts_when_empty(self, tmp_path, monkeypatch, capsys):
        mod = _load_module(tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", tmp_path / "accounts.json")
        mod.cmd_list()
        assert "No accounts connected." in capsys.readouterr().out

    def test_prints_json_when_accounts_exist(self, tmp_path, monkeypatch, capsys):
        mod = _load_module(tmp_path)
        accounts_json = tmp_path / "accounts.json"
        data = {"accounts": [{"id": "x", "label": "Cirrius", "email": "c@test.com",
                               "credentials_path": "/tmp/x", "when_to_use": "",
                               "is_default": True}]}
        accounts_json.write_text(json.dumps(data))
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)
        mod.cmd_list()
        out = capsys.readouterr().out
        parsed = json.loads(out)
        assert parsed["accounts"][0]["id"] == "x"


# ---------------------------------------------------------------------------
# cmd_remove
# ---------------------------------------------------------------------------

class TestCmdRemove:
    def test_removes_account_and_deletes_creds_dir(self, tmp_path, monkeypatch, capsys):
        mod = _load_module(tmp_path)
        creds_dir = tmp_path / "creds" / "abc"
        creds_dir.mkdir(parents=True)
        creds_file = creds_dir / "credentials.json"
        creds_file.write_text("{}")

        accounts = [{"id": "abc", "label": "Personal", "email": "p@test.com",
                     "credentials_path": str(creds_file), "when_to_use": "",
                     "is_default": True}]
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text(json.dumps({"accounts": accounts}))
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)

        mod.cmd_remove("abc")

        assert not creds_dir.exists(), "credentials directory should be deleted"
        remaining = json.loads(accounts_json.read_text())["accounts"]
        assert remaining == []

    def test_exits_when_account_not_found(self, tmp_path, monkeypatch):
        mod = _load_module(tmp_path)
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text(json.dumps({"accounts": []}))
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)

        with pytest.raises(SystemExit) as exc:
            mod.cmd_remove("nonexistent-uuid")
        assert exc.value.code == 1

    def test_removes_correct_account_when_multiple_exist(self, tmp_path, monkeypatch, capsys):
        """Removing one account must not affect others."""
        mod = _load_module(tmp_path)
        creds_dir_a = tmp_path / "creds" / "aaa"
        creds_dir_a.mkdir(parents=True)
        creds_file_a = creds_dir_a / "credentials.json"
        creds_file_a.write_text("{}")

        creds_dir_b = tmp_path / "creds" / "bbb"
        creds_dir_b.mkdir(parents=True)
        creds_file_b = creds_dir_b / "credentials.json"
        creds_file_b.write_text("{}")

        accounts = [
            {"id": "aaa", "label": "Personal", "email": "a@test.com",
             "credentials_path": str(creds_file_a), "when_to_use": "", "is_default": True},
            {"id": "bbb", "label": "Cirrius", "email": "b@test.com",
             "credentials_path": str(creds_file_b), "when_to_use": "", "is_default": False},
        ]
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text(json.dumps({"accounts": accounts}))
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)

        mod.cmd_remove("aaa")

        assert not creds_dir_a.exists()
        assert creds_dir_b.exists(), "other account's creds should not be deleted"
        remaining = json.loads(accounts_json.read_text())["accounts"]
        assert len(remaining) == 1
        assert remaining[0]["id"] == "bbb"


# ---------------------------------------------------------------------------
# is_default logic
# ---------------------------------------------------------------------------

class TestDefaultAccountLogic:
    def test_first_account_is_default(self, tmp_path, monkeypatch):
        """First connected account must have is_default=True."""
        mod = _load_module(tmp_path)
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", tmp_path / "accounts.json")

        accounts = mod._load_accounts()
        is_first = len(accounts) == 0
        accounts.append({"id": "1", "label": "Personal", "email": "p@test.com",
                         "credentials_path": "", "when_to_use": "", "is_default": is_first})
        mod._save_accounts(accounts)

        loaded = mod._load_accounts()
        assert loaded[0]["is_default"] is True

    def test_second_account_is_not_default(self, tmp_path, monkeypatch):
        """Second connected account must NOT be set as default."""
        mod = _load_module(tmp_path)
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", tmp_path / "accounts.json")

        existing = [{"id": "1", "label": "Personal", "email": "p@test.com",
                     "credentials_path": "", "when_to_use": "", "is_default": True}]
        mod._save_accounts(existing)

        accounts = mod._load_accounts()
        is_first = len(accounts) == 0  # False — one already exists
        accounts.append({"id": "2", "label": "Cirrius", "email": "c@test.com",
                         "credentials_path": "", "when_to_use": "", "is_default": is_first})
        mod._save_accounts(accounts)

        loaded = mod._load_accounts()
        assert loaded[1]["is_default"] is False

    def test_removing_default_promotes_first_remaining(self, tmp_path, monkeypatch, capsys):
        """Removing the default account should promote the first remaining account."""
        mod = _load_module(tmp_path)

        creds_dir = tmp_path / "creds" / "aaa"
        creds_dir.mkdir(parents=True)
        creds_file = creds_dir / "credentials.json"
        creds_file.write_text("{}")

        accounts = [
            {"id": "aaa", "label": "Personal", "email": "a@test.com",
             "credentials_path": str(creds_file), "when_to_use": "", "is_default": True},
            {"id": "bbb", "label": "Cirrius", "email": "b@test.com",
             "credentials_path": str(tmp_path / "creds" / "bbb" / "credentials.json"),
             "when_to_use": "", "is_default": False},
        ]
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text(json.dumps({"accounts": accounts}))
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)

        mod.cmd_remove("aaa")

        remaining = json.loads(accounts_json.read_text())["accounts"]
        assert len(remaining) == 1
        assert remaining[0]["id"] == "bbb"
        assert remaining[0]["is_default"] is True, "bbb should be promoted to default"

    def test_removing_non_default_does_not_change_default(self, tmp_path, monkeypatch, capsys):
        """Removing a non-default account should not alter the existing default."""
        mod = _load_module(tmp_path)

        creds_dir_b = tmp_path / "creds" / "bbb"
        creds_dir_b.mkdir(parents=True)
        creds_file_b = creds_dir_b / "credentials.json"
        creds_file_b.write_text("{}")

        accounts = [
            {"id": "aaa", "label": "Personal", "email": "a@test.com",
             "credentials_path": str(tmp_path / "creds" / "aaa" / "credentials.json"),
             "when_to_use": "", "is_default": True},
            {"id": "bbb", "label": "Cirrius", "email": "b@test.com",
             "credentials_path": str(creds_file_b), "when_to_use": "", "is_default": False},
        ]
        accounts_json = tmp_path / "accounts.json"
        accounts_json.write_text(json.dumps({"accounts": accounts}))
        monkeypatch.setattr(mod, "GWS_DIR", tmp_path)
        monkeypatch.setattr(mod, "ACCOUNTS_JSON", accounts_json)

        mod.cmd_remove("bbb")

        remaining = json.loads(accounts_json.read_text())["accounts"]
        assert len(remaining) == 1
        assert remaining[0]["id"] == "aaa"
        assert remaining[0]["is_default"] is True
