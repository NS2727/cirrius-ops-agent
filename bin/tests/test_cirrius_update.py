"""Tests for cirrius-update v2 deprovision logic.

Covers the _resolve_vault_path, _archive_service_logs, and
_deprovision_v2_services bash functions via subprocess execution
against real temp-directory structures.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import textwrap
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).parent.parent / "cirrius-update"

# ── helpers ────────────────────────────────────────────────────────────────


def _source_and_run(
    func_call: str,
    *,
    env: dict[str, str] | None = None,
    install_dir: str = "/tmp/fake-install",
) -> subprocess.CompletedProcess:
    """Source cirrius-update functions then execute *func_call*."""
    # We parse function definitions by name using brace-depth counting
    # to avoid executing the main body which runs git pull / install.sh.
    # Build a bash snippet that:
    #   1. Defines INSTALL_DIR
    #   2. Sources function definitions from the script
    #   3. Calls the specified function
    snippet = textwrap.dedent(f"""\
        set -euo pipefail
        INSTALL_DIR="{install_dir}"
        GREEN='\\033[0;32m'; YELLOW='\\033[1;33m'; RED='\\033[0;31m'; NC='\\033[0m'
        info()  {{ echo -e "${{GREEN}}[+]${{NC}} $1"; }}
        warn()  {{ echo -e "${{YELLOW}}[!]${{NC}} $1"; }}
        error() {{ echo -e "${{RED}}[x]${{NC}} $1"; }}
    """)

    # Read the function definitions from the script
    script_text = _SCRIPT.read_text()
    # Extract functions: _resolve_vault_path, _archive_service_logs, _deprovision_v2_services
    in_func = False
    func_lines: list[str] = []
    brace_depth = 0
    for line in script_text.splitlines():
        if line.strip().startswith(("_resolve_vault_path()", "_archive_service_logs()", "_deprovision_v2_services()")):
            in_func = True
        if in_func:
            func_lines.append(line)
            brace_depth += line.count("{") - line.count("}")
            if brace_depth <= 0 and len(func_lines) > 1:
                in_func = False
                brace_depth = 0
                func_lines.append("")

    snippet += "\n".join(func_lines) + "\n" + func_call + "\n"

    # Filter out env vars the function reads so the host system can't leak
    # values into tests; tests control them explicitly via the `env` parameter.
    run_env = {k: v for k, v in os.environ.items() if k not in ("CIRRIUS_VAULT_PATH", "CIRRIUS_INSTALL_DIR")}
    if env:
        run_env.update(env)

    return subprocess.run(
        ["bash", "-c", snippet],
        capture_output=True,
        text=True,
        env=run_env,
    )


# ── _resolve_vault_path ───────────────────────────────────────────────────


class TestResolveVaultPath:
    def test_env_var_takes_precedence(self, tmp_path):
        vault = tmp_path / "MyVault"
        vault.mkdir()
        result = _source_and_run(
            "_resolve_vault_path",
            env={"CIRRIUS_VAULT_PATH": str(vault)},
        )
        assert result.returncode == 0
        assert result.stdout.strip() == str(vault)

    def test_config_json_fallback(self, tmp_path, monkeypatch):
        vault = tmp_path / "CirriusVault"
        vault.mkdir()
        claude_dir = vault / ".claude"
        claude_dir.mkdir()
        cfg = claude_dir / "cirrius-config.json"
        cfg.write_text(json.dumps({"vault": {"path": str(vault)}}))

        # Override HOME so the script finds our config
        result = _source_and_run(
            "_resolve_vault_path",
            env={"HOME": str(tmp_path)},
        )
        assert result.returncode == 0
        assert result.stdout.strip() == str(vault)

    def test_default_vault_dir_fallback(self, tmp_path):
        vault = tmp_path / "CirriusVault"
        vault.mkdir()
        result = _source_and_run(
            "_resolve_vault_path",
            env={"HOME": str(tmp_path)},
        )
        assert result.returncode == 0
        assert result.stdout.strip() == str(vault)

    def test_returns_failure_when_unresolvable(self, tmp_path):
        # No env var, no config, no default dir
        result = _source_and_run(
            "_resolve_vault_path || echo 'VAULT_NOT_FOUND'",
            env={"HOME": str(tmp_path)},
        )
        assert "VAULT_NOT_FOUND" in result.stdout


# ── _archive_service_logs ─────────────────────────────────────────────────


class TestArchiveServiceLogs:
    def test_moves_logs_to_vault_archive(self, tmp_path):
        vault = tmp_path / "vault"
        vault.mkdir()
        logs_dir = tmp_path / "logs"
        logs_dir.mkdir()
        (logs_dir / "app.log").write_text("log data")

        result = _source_and_run(
            f'_archive_service_logs "scheduler" "{logs_dir}" "{vault}"',
            install_dir=str(tmp_path),
        )
        assert result.returncode == 0

        # Archive directory should exist under 70_Archive/
        archive_dirs = list((vault / "70_Archive").iterdir())
        assert len(archive_dirs) == 1
        assert archive_dirs[0].name.startswith("scheduler-logs-")
        assert (archive_dirs[0] / "app.log").read_text() == "log data"

    def test_skips_when_no_logs_dir(self, tmp_path):
        vault = tmp_path / "vault"
        vault.mkdir()
        nonexistent = tmp_path / "nonexistent"

        result = _source_and_run(
            f'_archive_service_logs "scheduler" "{nonexistent}" "{vault}"',
            install_dir=str(tmp_path),
        )
        assert result.returncode == 0
        assert not (vault / "70_Archive").exists()


# ── _deprovision_v2_services (integration) ────────────────────────────────


class TestDeprovisionV2Services:
    def test_archives_logs_when_vault_available(self, tmp_path):
        """Log dirs exist + vault resolvable → logs archived."""
        install = tmp_path / "install"
        install.mkdir()
        sched_logs = install / "services" / "scheduler" / "logs"
        sched_logs.mkdir(parents=True)
        (sched_logs / "scheduler.log").write_text("sched log")

        tg_logs = install / "services" / "telegram-bridge" / "logs"
        tg_logs.mkdir(parents=True)
        (tg_logs / "telegram.log").write_text("tg log")

        vault = tmp_path / "vault"
        vault.mkdir()

        result = _source_and_run(
            "_deprovision_v2_services",
            install_dir=str(install),
            env={
                "CIRRIUS_VAULT_PATH": str(vault),
                "HOME": str(tmp_path),
            },
        )
        assert result.returncode == 0

        archive = vault / "70_Archive"
        assert archive.exists()
        sched_archive = [d for d in archive.iterdir() if d.name.startswith("scheduler-logs-")]
        tg_archive = [d for d in archive.iterdir() if d.name.startswith("telegram-bridge-logs-")]
        assert len(sched_archive) == 1
        assert len(tg_archive) == 1
        assert (sched_archive[0] / "scheduler.log").read_text() == "sched log"
        assert (tg_archive[0] / "telegram.log").read_text() == "tg log"

    def test_warns_when_vault_unresolvable(self, tmp_path):
        """Log dirs exist but vault can't be resolved → warning, logs untouched."""
        install = tmp_path / "install"
        install.mkdir()
        sched_logs = install / "services" / "scheduler" / "logs"
        sched_logs.mkdir(parents=True)
        (sched_logs / "scheduler.log").write_text("sched log")

        result = _source_and_run(
            "_deprovision_v2_services",
            install_dir=str(install),
            env={"HOME": str(tmp_path)},
        )
        assert result.returncode == 0
        assert "Vault path not resolved" in result.stdout
        # Logs should still be in place
        assert (sched_logs / "scheduler.log").read_text() == "sched log"

    def test_idempotent_no_services(self, tmp_path):
        """Nothing to deprovision → silent skip, no errors."""
        install = tmp_path / "install"
        install.mkdir()

        result = _source_and_run(
            "_deprovision_v2_services",
            install_dir=str(install),
            env={"HOME": str(tmp_path)},
        )
        assert result.returncode == 0
        assert "deprovisioning" not in result.stdout.lower()
        assert result.stderr == ""

    def test_idempotent_second_run(self, tmp_path):
        """Running twice doesn't fail — second run has nothing to do."""
        install = tmp_path / "install"
        install.mkdir()
        sched_logs = install / "services" / "scheduler" / "logs"
        sched_logs.mkdir(parents=True)
        (sched_logs / "scheduler.log").write_text("sched log")

        vault = tmp_path / "vault"
        vault.mkdir()

        env = {"CIRRIUS_VAULT_PATH": str(vault), "HOME": str(tmp_path)}

        # First run
        _source_and_run(
            "_deprovision_v2_services",
            install_dir=str(install),
            env=env,
        )

        # Second run — logs already moved, nothing to archive
        result = _source_and_run(
            "_deprovision_v2_services",
            install_dir=str(install),
            env=env,
        )
        assert result.returncode == 0

    @pytest.mark.skipif(platform.system() != "Darwin", reason="macOS-only")
    def test_macos_plist_removal(self, tmp_path):
        """On macOS, plist files are removed (launchctl bootout may fail but rm succeeds)."""
        install = tmp_path / "install"
        install.mkdir()

        # Create fake plist files where the script expects them
        launch_agents = tmp_path / "Library" / "LaunchAgents"
        launch_agents.mkdir(parents=True)
        sched_plist = launch_agents / "com.cirrius.ops-agent-scheduler.plist"
        tg_plist = launch_agents / "com.cirrius.ops-agent-telegram.plist"
        sched_plist.write_text("<plist>scheduler</plist>")
        tg_plist.write_text("<plist>telegram</plist>")

        result = _source_and_run(
            "_deprovision_v2_services",
            install_dir=str(install),
            env={"HOME": str(tmp_path)},
        )
        assert result.returncode == 0
        assert "Detected v2 services" in result.stdout
        assert not sched_plist.exists()
        assert not tg_plist.exists()


# ── Script structure: deprovisioning before git pull ──────────────────────


class TestScriptOrder:
    def test_deprovision_call_before_git_pull(self):
        """Verify _deprovision_v2_services is called before git pull in the script."""
        lines = _SCRIPT.read_text().splitlines()
        call_line = None
        git_pull_line = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            # Standalone call (not inside a function definition)
            if stripped == "_deprovision_v2_services":
                call_line = i
            if "git pull" in stripped and not stripped.startswith("#"):
                git_pull_line = i
                break
        assert call_line is not None, "_deprovision_v2_services call not found"
        assert git_pull_line is not None, "git pull not found"
        assert call_line < git_pull_line, "Deprovisioning must run before git pull"

    def test_deprovision_call_before_git_pull_ps1(self):
        """Verify Invoke-DeprovisionV2Services is called before git pull in the PS1 script."""
        ps1_script = _SCRIPT.parent / "cirrius-update.ps1"
        if not ps1_script.exists():
            pytest.fail("cirrius-update.ps1 not found — script must ship with the repo")
        lines = ps1_script.read_text().splitlines()
        call_line = None
        git_pull_line = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            # Standalone call (not function definition)
            if stripped == "Invoke-DeprovisionV2Services":
                call_line = i
            if "git pull" in stripped and not stripped.startswith("#"):
                git_pull_line = i
                break
        assert call_line is not None, "Invoke-DeprovisionV2Services call not found"
        assert git_pull_line is not None, "git pull not found"
        assert call_line < git_pull_line, "Deprovisioning must run before git pull"
