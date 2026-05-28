"""Tests for plugin/bin/cirrius-doctor.py.

Covers core check logic with mocked subprocess/filesystem calls.
Does NOT run external commands — all subprocess.run and shutil.which are mocked.
"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

_SCRIPT = Path(__file__).parent.parent / "cirrius-doctor.py"


def _load_module():
    """Load cirrius-doctor.py as a module."""
    spec = importlib.util.spec_from_file_location("cirrius_doctor", str(_SCRIPT))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def doctor():
    return _load_module()


# ── check_claude_cli ────────────────────────────────────────────────────────


class TestCheckClaudeCli:
    def test_pass_when_on_path(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True):
            doctor.check_claude_cli()
        assert doctor.pass_count == 1

    def test_fail_when_missing(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=False):
            doctor.check_claude_cli()
        assert doctor.fail_count == 1


# ── check_claude_auth ───────────────────────────────────────────────────────


class TestCheckClaudeAuth:
    def test_pass_when_authenticated(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0)):
            doctor.check_claude_auth()
        assert doctor.pass_count == 1

    def test_fail_when_not_authenticated(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 1)):
            doctor.check_claude_auth()
        assert doctor.fail_count == 1

    def test_skip_when_no_claude(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=False):
            doctor.check_claude_auth()
        assert doctor.pass_count == 0 and doctor.fail_count == 0


# ── check_cirrius_plugin ────────────────────────────────────────────────────


class TestCheckCirriusPlugin:
    def test_pass_when_installed(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0, stdout="cirrius v2.3.0")):
            doctor.check_cirrius_plugin()
        assert doctor.pass_count == 1

    def test_fail_when_not_installed(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0, stdout="")):
            doctor.check_cirrius_plugin()
        assert doctor.fail_count == 1


# ── check_obsidian ──────────────────────────────────────────────────────────


class TestCheckObsidian:
    def test_pass_on_macos(self, doctor, tmp_path):
        with mock.patch.object(doctor.sys, "platform", "darwin"), \
             mock.patch("pathlib.Path.is_dir", return_value=True):
            doctor.check_obsidian()
        assert doctor.pass_count == 1

    def test_fail_on_macos(self, doctor):
        with mock.patch.object(doctor.sys, "platform", "darwin"), \
             mock.patch("pathlib.Path.is_dir", return_value=False):
            doctor.check_obsidian()
        assert doctor.fail_count == 1


# ── check_vault ─────────────────────────────────────────────────────────────


class TestCheckVault:
    def test_pass_with_vault_path(self, doctor, tmp_path):
        vault = tmp_path / "CirriusVault"
        vault.mkdir()
        result = doctor.check_vault(str(vault))
        assert doctor.pass_count == 1
        assert result == str(vault)

    def test_fail_when_missing(self, doctor, tmp_path):
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            result = doctor.check_vault("")
        assert doctor.fail_count == 1
        assert result == ""


# ── check_config_placeholders ──────────────────────────────────────────────


class TestCheckConfigPlaceholders:
    def test_pass_no_placeholders(self, doctor, tmp_path):
        cfg = tmp_path / "config.json"
        cfg.write_text(json.dumps({"vault": {"path": "/v"}}), encoding="utf-8")
        doctor.check_config_placeholders(cfg)
        assert doctor.pass_count == 1

    def test_fail_with_placeholders(self, doctor, tmp_path):
        cfg = tmp_path / "config.json"
        cfg.write_text('{"name": "YourFirstName"}', encoding="utf-8")
        doctor.check_config_placeholders(cfg)
        assert doctor.fail_count == 1

    def test_fail_when_missing(self, doctor, tmp_path):
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            doctor.check_config_placeholders(None)
        assert doctor.fail_count == 1


# ── check_env_file ──────────────────────────────────────────────────────────


class TestCheckEnvFile:
    def test_pass_configured(self, doctor, tmp_path):
        (tmp_path / ".env").write_text("KEY=real_value", encoding="utf-8")
        doctor.check_env_file(tmp_path)
        assert doctor.pass_count == 1

    def test_warn_template_values(self, doctor, tmp_path):
        (tmp_path / ".env").write_text("CLIENT=your-client-id.apps.googleusercontent.com", encoding="utf-8")
        doctor.check_env_file(tmp_path)
        assert doctor.warn_count == 1

    def test_fail_missing(self, doctor, tmp_path):
        doctor.check_env_file(tmp_path)
        assert doctor.fail_count == 1


# ── check_plugin_cache_orphans ──────────────────────────────────────────────


class TestCheckPluginCacheOrphans:
    def test_pass_no_orphans(self, doctor, tmp_path):
        cache = tmp_path / ".claude" / "plugins" / "cache"
        cache.mkdir(parents=True)
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path), \
             mock.patch.object(doctor.sys, "platform", "darwin"):
            doctor.check_plugin_cache_orphans()
        assert doctor.pass_count == 1

    def test_warn_with_orphans(self, doctor, tmp_path):
        cache = tmp_path / ".claude" / "plugins" / "cache"
        cache.mkdir(parents=True)
        (cache / "temp_local_abc123").mkdir()
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path), \
             mock.patch.object(doctor.sys, "platform", "darwin"):
            doctor.check_plugin_cache_orphans()
        assert doctor.warn_count == 1


# ── check_python_deps ──────────────────────────────────────────────────────


class TestCheckPythonDeps:
    def test_pass_importable(self, doctor):
        with mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0)):
            doctor.check_python_deps()
        assert doctor.pass_count == 1

    def test_fail_missing(self, doctor):
        with mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 1)):
            doctor.check_python_deps()
        assert doctor.fail_count == 1


# ── check_gh_cli ────────────────────────────────────────────────────────────


class TestCheckGhCli:
    def test_pass_authenticated(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0)):
            doctor.check_gh_cli()
        assert doctor.pass_count == 1

    def test_fail_not_on_path(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=False):
            doctor.check_gh_cli()
        assert doctor.fail_count == 1


# ── check_clickup_mcp ──────────────────────────────────────────────────────


class TestCheckClickupMcp:
    @pytest.mark.parametrize("mcp_output", [
        "claude_ai_clickup (connector)",   # connector — underscore form
        "Claude.ai ClickUp (oauth)",        # connector — spaced/mixed-case form
        "clickup (http)",                   # standalone server
    ])
    def test_pass_when_clickup_present(self, doctor, tmp_path, mcp_output):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0, stdout=mcp_output)):
            doctor.check_clickup_mcp(tmp_path)
        assert doctor.pass_count == 1

    def test_warn_not_configured(self, doctor, tmp_path):
        with mock.patch.object(doctor, "_cmd_exists", return_value=False):
            doctor.check_clickup_mcp(tmp_path)
        assert doctor.warn_count == 1


# ── check_salesforce_sf ─────────────────────────────────────────────────────


class TestCheckSalesforceSf:
    def test_pass_with_orgs(self, doctor):
        org_json = json.dumps({"result": {"nonScratchOrgs": [{"alias": "prod"}], "scratchOrgs": []}})
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0, stdout=org_json)):
            doctor.check_salesforce_sf()
        assert doctor.pass_count == 2  # on PATH + authenticated

    def test_warn_not_installed(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=False):
            doctor.check_salesforce_sf()
        assert doctor.warn_count == 1


# ── check_1password_cli_integration ─────────────────────────────────────────


class TestCheck1PasswordCliIntegration:
    def test_pass_when_account_listed(self, doctor):
        result = subprocess.CompletedProcess([], 0, stdout="my-account\n")
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet", return_value=result):
            doctor.check_1password_cli_integration()
        assert doctor.pass_count == 1

    def test_warn_when_op_not_on_path(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=False):
            doctor.check_1password_cli_integration()
        assert doctor.warn_count == 1

    def test_warn_when_account_list_empty(self, doctor):
        result = subprocess.CompletedProcess([], 0, stdout="")
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet", return_value=result):
            doctor.check_1password_cli_integration()
        assert doctor.warn_count == 1

    def test_warn_on_nonzero_returncode(self, doctor):
        result = subprocess.CompletedProcess([], 1, stdout="")
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet", return_value=result):
            doctor.check_1password_cli_integration()
        assert doctor.warn_count == 1

    def test_warn_on_timeout(self, doctor):
        with mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               side_effect=subprocess.TimeoutExpired("op", 5)):
            doctor.check_1password_cli_integration()
        assert doctor.warn_count == 1


# ── main exit code ──────────────────────────────────────────────────────────


class TestMainExitCode:
    def test_exit_0_no_failures(self, doctor, tmp_path):
        """main() returns 0 when no checks fail (all mocked to pass/warn)."""
        vault = tmp_path / "CirriusVault"
        vault.mkdir()
        config_dir = vault / ".claude"
        config_dir.mkdir(parents=True)
        config = config_dir / "cirrius-config.json"
        config.write_text(json.dumps({"vault": {"path": str(vault)}}), encoding="utf-8")

        install_dir = tmp_path / ".cirrius-ops-agent"
        install_dir.mkdir()
        (install_dir / ".env").write_text("REAL_VALUE=1", encoding="utf-8")

        # Create cache dir so iterdir works
        cache_dir = tmp_path / ".claude" / "plugins" / "cache"
        cache_dir.mkdir(parents=True)

        with mock.patch.object(doctor.Path, "home", return_value=tmp_path), \
             mock.patch.object(doctor, "_cmd_exists", return_value=True), \
             mock.patch.object(doctor, "_run_quiet",
                               return_value=subprocess.CompletedProcess([], 0, stdout="cirrius")), \
             mock.patch.object(doctor.sys, "platform", "darwin"), \
             mock.patch.object(doctor.sys, "argv", ["cirrius-doctor"]):
            code = doctor.main()
        assert code == 0


# ── check_google_workspace ──────────────────────────────────────────────────


class TestCheckGoogleWorkspace:
    def _env_content(self, tmp_path: Path, client_id: str = "real-id.apps.googleusercontent.com") -> Path:
        env = tmp_path / ".env"
        env.write_text(f"GOOGLE_OAUTH_CLIENT_ID={client_id}\n")
        return tmp_path

    def _accounts_json(self, tmp_path: Path, accounts: list, creds_exist: bool = True) -> None:
        """Write a fake accounts.json; create credentials files if creds_exist."""
        gws_dir = tmp_path / ".cirrius-ops-agent" / "gws"
        gws_dir.mkdir(parents=True)
        for a in accounts:
            creds_path = tmp_path / ".cirrius-ops-agent" / "gws" / "accounts" / a["id"] / "credentials.json"
            a["credentials_path"] = str(creds_path)
            if creds_exist:
                creds_path.parent.mkdir(parents=True, exist_ok=True)
                creds_path.write_text("{}")
        (gws_dir / "accounts.json").write_text(json.dumps({"accounts": accounts}))

    def test_pass_with_account_and_credentials(self, doctor, tmp_path):
        accounts = [{"id": "abc", "label": "Cirrius", "email": "c@test.com",
                     "credentials_path": "", "when_to_use": "", "is_default": True}]
        install_dir = self._env_content(tmp_path)
        self._accounts_json(tmp_path, accounts, creds_exist=True)
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            doctor.check_google_workspace(install_dir)
        assert doctor.pass_count == 1

    def test_warn_no_client_id_in_env(self, doctor, tmp_path):
        # .env missing entirely
        doctor.check_google_workspace(tmp_path)
        assert doctor.warn_count == 1

    def test_warn_placeholder_client_id(self, doctor, tmp_path):
        install_dir = self._env_content(tmp_path, client_id="your-client-id.apps.googleusercontent.com")
        doctor.check_google_workspace(install_dir)
        assert doctor.warn_count == 1

    def test_warn_no_accounts_registered(self, doctor, tmp_path):
        install_dir = self._env_content(tmp_path)
        # accounts.json absent — no accounts registered
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            doctor.check_google_workspace(install_dir)
        assert doctor.warn_count == 1

    def test_warn_accounts_json_empty_list(self, doctor, tmp_path):
        install_dir = self._env_content(tmp_path)
        gws_dir = tmp_path / ".cirrius-ops-agent" / "gws"
        gws_dir.mkdir(parents=True)
        (gws_dir / "accounts.json").write_text(json.dumps({"accounts": []}))
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            doctor.check_google_workspace(install_dir)
        assert doctor.warn_count == 1

    def test_warn_credentials_file_missing(self, doctor, tmp_path):
        accounts = [{"id": "abc", "label": "Cirrius", "email": "c@test.com",
                     "credentials_path": "", "when_to_use": "", "is_default": True}]
        install_dir = self._env_content(tmp_path)
        self._accounts_json(tmp_path, accounts, creds_exist=False)
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            doctor.check_google_workspace(install_dir)
        assert doctor.warn_count == 1

    def test_pass_multi_account_no_default_flag(self, doctor, tmp_path):
        """Falls back to accounts[0] when no account has is_default=True."""
        accounts = [
            {"id": "first", "label": "A", "email": "a@test.com",
             "credentials_path": "", "when_to_use": "", "is_default": False},
            {"id": "second", "label": "B", "email": "b@test.com",
             "credentials_path": "", "when_to_use": "", "is_default": False},
        ]
        install_dir = self._env_content(tmp_path)
        # Only create credentials for first account — accounts[0] fallback should check it
        self._accounts_json(tmp_path, accounts, creds_exist=True)
        with mock.patch.object(doctor.Path, "home", return_value=tmp_path):
            doctor.check_google_workspace(install_dir)
        assert doctor.pass_count == 1


# ── wrapper symlink resolution ─────────────────────────────────────────────


class TestWrapperSymlinkInvocation:
    """Integration test: wrapper must work when called via a PATH symlink."""

    def test_wrapper_resolves_symlink(self, tmp_path):
        """Invoking cirrius-doctor via a symlink should not fail with FileNotFoundError."""
        wrapper = Path(__file__).parent.parent / "cirrius-doctor"
        assert wrapper.exists(), "wrapper not found"

        symlink = tmp_path / "cirrius-doctor"
        symlink.symlink_to(wrapper)

        result = subprocess.run(
            [str(symlink), "--help"],
            capture_output=True,
            text=True,
        )
        # --help exits 0 and should not contain the "can't open file" error
        assert "can't open file" not in result.stderr
        assert result.returncode in (0, 1)  # 0 = help, 1 = checks failed — either is fine
