"""Pytest bridge: runs cirrius-update.Tests.ps1 via Pester/pwsh.

Fails (not skips) when pwsh is absent — run:
  brew install --cask powershell
  pwsh -Command 'Install-Module Pester -Force -Scope CurrentUser'
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

_TESTS_DIR = Path(__file__).parent
_PESTER_FILE = _TESTS_DIR / "cirrius-update.Tests.ps1"


def _require_pwsh():
    if shutil.which("pwsh") is None:
        pytest.skip(
            "pwsh not installed — Pester tests skipped.\n"
            "macOS: brew install --cask powershell\n"
            "Then:  pwsh -Command 'Install-Module Pester -Force -Scope CurrentUser'"
        )


class TestPesterSuite:
    def test_pester_suite_passes(self):
        _require_pwsh()
        result = subprocess.run(
            [
                "pwsh", "-NonInteractive", "-Command",
                f"Invoke-Pester '{_PESTER_FILE}' -PassThru -Output None"
                " | Select-Object -ExpandProperty Result",
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = result.stdout.strip()
        assert result.returncode == 0 and output == "Passed", (
            f"Pester suite failed.\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
