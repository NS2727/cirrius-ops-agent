"""Structural tests for skill-owned template files.

Verifies:
1. Each canonical template file exists at its advertised plugin-side path.
2. No stale references to the deprecated 60_Templates vault directory exist in
   plugin source files or key documentation files.
"""
import subprocess
from pathlib import Path

import pytest

# plugin/skills/tests/ → plugin/skills/ → plugin/ → repo root
REPO_ROOT = Path(__file__).parent.parent.parent.parent

# Files that legitimately reference 60_Templates (PARA mapping dicts, test fixtures)
_60_TEMPLATES_GREP_EXCLUDES = [
    "test_template_paths.py",   # this file — contains the string intentionally
    "scan_vault.py",            # PARA path-mapping dict references both naming conventions
    "test_scan_vault.py",       # test fixtures for underscored vault configs
]

EXPECTED_TEMPLATES = [
    "plugin/skills/cop-manager/templates/cop-area.md",
    "plugin/skills/cop-manager/templates/cop-project.md",
    "plugin/skills/daily-note/template.md",
    "plugin/skills/meeting-setup/template.md",
]


@pytest.mark.parametrize("template_path", EXPECTED_TEMPLATES)
def test_skill_template_exists(template_path):
    """Each skill template must exist at its canonical plugin-side path."""
    full_path = REPO_ROOT / template_path
    assert full_path.is_file(), (
        f"Template not found at {full_path}. "
        f"If the template was moved, update the SKILL.md reference and this test."
    )


def test_no_stale_60_templates_references():
    """No skill, command, or convention file should reference the deprecated 60_Templates path.

    Excludes:
    - plugin/vault-template/ subtree (other than CLAUDE.md) — seeded user content
    - plugin/skills/tests/ — this file contains the string intentionally
    """
    targets = [
        "plugin/skills/",
        "plugin/commands/",
        "plugin/bin/",
        "plugin/vault-template/CLAUDE.md",
        "README.md",
        "setup/SETUP.md",
    ]
    excludes = [arg for f in _60_TEMPLATES_GREP_EXCLUDES for arg in ("--exclude", f)]
    result = subprocess.run(
        ["grep", "-r", *excludes, "60_Templates"] + targets,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    # grep exits 1 when no matches found — that is the expected (passing) state
    assert result.returncode == 1, (
        f"Found stale 60_Templates references:\n{result.stdout}"
    )
