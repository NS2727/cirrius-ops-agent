"""Tests for scan_vault.py (vault-hygiene skill)."""
import json


_PARA_PATHS = {
    "underscores": {
        "inbox": "00_INBOX",
        "command_center": "10_Command Center",
        "projects": "20_Projects",
        "areas": "30_Areas",
        "resources": "40_Resources",
        "log": "50_Log",
        "templates": "60_Templates",
        "archive": "70_Archive",
    },
    "spaces": {
        "inbox": "00 INBOX",
        "command_center": "10 Command Center",
        "projects": "20 Projects",
        "areas": "30 Areas",
        "resources": "40 Resources",
        "log": "50 Log",
        "templates": "60 Templates",
        "archive": "70 Archive",
    },
}


def _make_vault(tmp_path, naming="underscores"):
    """Create a minimal valid vault structure with the given PARA naming convention."""
    paths = _PARA_PATHS[naming]
    (tmp_path / paths["inbox"]).mkdir()
    (tmp_path / paths["inbox"] / "Inbox Tasks.md").write_text("# Inbox\n")
    (tmp_path / paths["command_center"]).mkdir()
    (tmp_path / paths["command_center"] / "Vault Index.md").write_text("# Index\n")
    (tmp_path / paths["log"] / "Session Scratch").mkdir(parents=True)
    (tmp_path / paths["log"] / "Session Scratch" / "session-scratch.md").write_text("# Scratch\n")
    (tmp_path / ".claude").mkdir()
    config = {
        "vault": {"path": str(tmp_path), "para_naming": naming},
        "paths": paths,
    }
    (tmp_path / ".claude" / "cirrius-config.json").write_text(json.dumps(config) + "\n")


def _make_spaces_vault(tmp_path):
    """Create a minimal valid vault with space-separated PARA folders."""
    _make_vault(tmp_path, naming="spaces")


def test_missing_required_file(tmp_path):
    """Vault missing Vault Index.md produces a critical finding."""
    from scan_vault import scan_vault

    (tmp_path / "00_INBOX").mkdir()
    (tmp_path / "00_INBOX" / "Inbox Tasks.md").write_text("# Inbox\n")
    # Deliberately omit 10_Command Center/Vault Index.md
    (tmp_path / "50_Log" / "Session Scratch").mkdir(parents=True)
    (tmp_path / "50_Log" / "Session Scratch" / "session-scratch.md").write_text("# Scratch\n")
    (tmp_path / ".claude").mkdir()
    config = {
        "vault": {"para_naming": "underscores"},
        "paths": {
            "inbox": "00_INBOX",
            "command_center": "10_Command Center",
            "projects": "20_Projects",
            "areas": "30_Areas",
            "log": "50_Log",
            "archive": "70_Archive",
        },
    }
    (tmp_path / ".claude" / "cirrius-config.json").write_text(json.dumps(config) + "\n")

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "missing_required_file" and "Vault Index" in f["file"]
        for f in findings["critical"]
    )


def test_unfilled_placeholder_token(tmp_path):
    """File containing [AGENT_NAME] produces a critical finding."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "notes.md").write_text("Hello [AGENT_NAME], welcome.\n")

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "unfilled_placeholder_token" and "[AGENT_NAME]" in f["detail"]
        for f in findings["critical"]
    )


def test_unfilled_vault_template_token(tmp_path):
    """File containing ${USER_NAME} produces a critical finding."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "config-note.md").write_text("Owner: ${USER_NAME}\n")

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "unfilled_placeholder_token" and "${USER_NAME}" in f["detail"]
        for f in findings["critical"]
    )


def test_broken_wikilink(tmp_path):
    """File with [[NonExistentNote]] produces a critical finding."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "daily.md").write_text("See [[NonExistentNote]] for details.\n")

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "broken_wikilink" and "NonExistentNote" in f["detail"]
        for f in findings["critical"]
    )


def test_stale_cop(tmp_path):
    """COP with old last_updated date produces a warning."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    cop_dir = tmp_path / "20_Projects" / "Project Alpha"
    cop_dir.mkdir(parents=True)
    (cop_dir / "COP - Alpha.md").write_text(
        "---\nlast_updated: 2020-01-01\nreview_cycle: 7\n---\n# COP\n"
    )

    findings = scan_vault(tmp_path)
    assert any(f["check"] == "stale_cop" for f in findings["warnings"])


def test_clean_vault_no_findings(tmp_path):
    """Minimal clean vault produces no critical or warning findings."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)

    findings = scan_vault(tmp_path)
    assert findings["critical"] == []
    assert findings["warnings"] == []


def test_session_scratch_size_large(tmp_path):
    """Session scratch with 600 lines produces an info finding."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    scratch = tmp_path / "50_Log" / "Session Scratch" / "session-scratch.md"
    scratch.write_text("\n".join(f"Line {i}" for i in range(600)) + "\n")

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "session_scratch_size" and "600" in f["detail"]
        for f in findings["info"]
    )


def test_missing_cop_for_area(tmp_path):
    """Area directory without a COP file produces an info finding."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "30_Areas" / "Area - Foo").mkdir(parents=True)

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "missing_cop_for_area" and "Foo" in f["file"]
        for f in findings["info"]
    )


def test_orphaned_inbox_file_detected(tmp_path):
    """Inbox file not referenced in any Tasks index produces a warning."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "00_INBOX" / "2024-01-15 Meeting Notes.md").write_text("# Notes\n")

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "orphaned_inbox_file" and "Meeting Notes" in f["file"]
        for f in findings["warnings"]
    )


def test_referenced_inbox_file_not_flagged(tmp_path):
    """Inbox file referenced by wikilink in Tasks index is not flagged as orphaned."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    note_name = "2024-01-15 Meeting Notes"
    (tmp_path / "00_INBOX" / f"{note_name}.md").write_text("# Notes\n")
    tasks = tmp_path / "00_INBOX" / "Inbox Tasks.md"
    tasks.write_text(f"# Inbox\n- [[{note_name}]]\n")

    findings = scan_vault(tmp_path)
    assert not any(
        f["check"] == "orphaned_inbox_file" and "Meeting Notes" in f["file"]
        for f in findings["warnings"]
    )


def test_exclude_output_file_not_flagged(tmp_path):
    """The output report file is excluded from token scanning even if it contains token strings."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    report = tmp_path / "00_INBOX" / "report.md"
    report.write_text("Example token: [AGENT_NAME] appears in reports.\n")

    findings = scan_vault(tmp_path, exclude_output=report)
    assert not any(
        f["check"] == "unfilled_placeholder_token" and "report.md" in f["file"]
        for f in findings["critical"]
    )


def test_clean_vault_info_empty(tmp_path):
    """Minimal clean vault produces no info findings."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)

    findings = scan_vault(tmp_path)
    assert findings["info"] == []


def test_stale_cop_in_areas(tmp_path):
    """COP under 30_Areas with old last_updated date produces a warning."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    cop_dir = tmp_path / "30_Areas" / "Area - Operations"
    cop_dir.mkdir(parents=True)
    (cop_dir / "COP - Operations.md").write_text(
        "---\nlast_updated: 2020-01-01\nreview_cycle: 7\n---\n# COP\n"
    )

    findings = scan_vault(tmp_path)
    assert any(f["check"] == "stale_cop" for f in findings["warnings"])


def test_malformed_cop_date_surfaced(tmp_path):
    """COP with non-ISO last_updated produces a warning finding instead of silently skipping."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    cop_dir = tmp_path / "20_Projects" / "Project Beta"
    cop_dir.mkdir(parents=True)
    (cop_dir / "COP - Beta.md").write_text(
        "---\nlast_updated: Jan 1, 2025\nreview_cycle: 7\n---\n# COP\n"
    )

    findings = scan_vault(tmp_path)
    assert any(
        f["check"] == "malformed_cop_date" and "Beta" in f["file"]
        for f in findings["warnings"]
    )


def test_task_outputs_dir_not_flagged_for_tokens(tmp_path):
    """Files in Task Outputs directories are excluded from all scanning checks."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    outputs_dir = tmp_path / "00_INBOX" / "Atlas Task Outputs"
    outputs_dir.mkdir(parents=True)
    (outputs_dir / "vault-hygiene-2024-01-15.md").write_text(
        "# Report\n[AGENT_NAME] ran a scan.\n"
    )

    findings = scan_vault(tmp_path)
    assert not any(
        f["check"] == "unfilled_placeholder_token" and "Task Outputs" in f["file"]
        for f in findings["critical"]
    )


def test_wikilink_alias_not_flagged(tmp_path):
    """Wikilink with alias [[Target|Display]] resolves against target, not display text."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "Target Note.md").write_text("# Target\n")
    (tmp_path / "daily.md").write_text("See [[Target Note|Display Text]] for details.\n")

    findings = scan_vault(tmp_path)
    assert not any(
        f["check"] == "broken_wikilink" and "Target Note" in f["detail"]
        for f in findings["critical"]
    )


def test_spaces_vault_no_false_positives(tmp_path):
    """Space-separated vault with config produces no false missing-required-file findings."""
    from scan_vault import scan_vault

    _make_spaces_vault(tmp_path)
    findings = scan_vault(tmp_path)
    assert findings["critical"] == []
    assert findings["warnings"] == []


def test_path_qualified_wikilink_not_flagged(tmp_path):
    """Path-qualified wikilink [[folder/Note]] resolves by basename — not a false positive."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / "Real Note.md").write_text("# Real\n")
    (tmp_path / "daily.md").write_text("See [[some/path/Real Note]] for details.\n")

    findings = scan_vault(tmp_path)
    assert not any(
        f["check"] == "broken_wikilink" and "Real Note" in f["detail"]
        for f in findings["critical"]
    )


def test_claude_dir_wikilinks_not_scanned(tmp_path):
    """Example wikilinks inside .claude/ are not flagged as broken."""
    from scan_vault import scan_vault

    _make_vault(tmp_path)
    (tmp_path / ".claude" / "CLAUDE.md").write_text(
        "Use [[wiki-link]] format. See also [[Note Name]] for conventions.\n"
    )

    findings = scan_vault(tmp_path)
    assert not any(
        f["check"] == "broken_wikilink"
        for f in findings["critical"]
    )


def test_para_naming_underscores_no_paths_key(tmp_path):
    """Vaults with para_naming=underscores but no explicit paths key use _UNDERSCORES_PATHS."""
    from scan_vault import scan_vault

    # Create underscored vault structure
    (tmp_path / "00_INBOX").mkdir()
    (tmp_path / "00_INBOX" / "Inbox Tasks.md").write_text("# Inbox\n")
    (tmp_path / "10_Command Center").mkdir()
    (tmp_path / "10_Command Center" / "Vault Index.md").write_text("# Index\n")
    (tmp_path / "50_Log" / "Session Scratch").mkdir(parents=True)
    (tmp_path / "50_Log" / "Session Scratch" / "session-scratch.md").write_text("# Scratch\n")
    (tmp_path / ".claude").mkdir()
    # Pre-PR shape: only para_naming key, no paths key
    config = {"vault": {"para_naming": "underscores"}}
    (tmp_path / ".claude" / "cirrius-config.json").write_text(json.dumps(config) + "\n")

    findings = scan_vault(tmp_path)
    assert findings["critical"] == []
    assert findings["warnings"] == []


def test_no_config_file_falls_back_to_spaces(tmp_path):
    """Vault with no cirrius-config.json falls back to space-separated PARA paths."""
    from scan_vault import scan_vault

    # Create space-separated vault structure — no config file at all
    (tmp_path / "00 INBOX").mkdir()
    (tmp_path / "00 INBOX" / "Inbox Tasks.md").write_text("# Inbox\n")
    (tmp_path / "10 Command Center").mkdir()
    (tmp_path / "10 Command Center" / "Vault Index.md").write_text("# Index\n")
    (tmp_path / "50 Log" / "Session Scratch").mkdir(parents=True)
    (tmp_path / "50 Log" / "Session Scratch" / "session-scratch.md").write_text("# Scratch\n")
    # Deliberately omit .claude/cirrius-config.json

    findings = scan_vault(tmp_path)
    # Should find .claude/cirrius-config.json missing but no false folder-name criticals
    critical_checks = [f["check"] for f in findings["critical"]]
    assert "missing_required_file" in critical_checks
    assert critical_checks == ["missing_required_file"]


def test_corrupt_config_surfaces_scan_error(tmp_path):
    """Corrupt cirrius-config.json produces a scan_error finding instead of silent false criticals."""
    from scan_vault import scan_vault

    # Create space-separated vault (spaces is the fallback when config is unreadable)
    (tmp_path / "00 INBOX").mkdir()
    (tmp_path / "00 INBOX" / "Inbox Tasks.md").write_text("# Inbox\n")
    (tmp_path / "10 Command Center").mkdir()
    (tmp_path / "10 Command Center" / "Vault Index.md").write_text("# Index\n")
    (tmp_path / "50 Log" / "Session Scratch").mkdir(parents=True)
    (tmp_path / "50 Log" / "Session Scratch" / "session-scratch.md").write_text("# Scratch\n")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "cirrius-config.json").write_text("{ not valid json !!!\n")

    findings = scan_vault(tmp_path)
    # Should surface a scan_error, not flood with false missing-required-file criticals
    assert any(f["check"] == "scan_error" for f in findings["critical"])
    assert not any(f["check"] == "missing_required_file" for f in findings["critical"])


def test_partial_paths_config_merges_over_defaults(tmp_path):
    """A hand-edited config with partial paths key merges over base defaults — no KeyError."""
    from scan_vault import scan_vault

    # Create underscored vault with only inbox customized in config
    (tmp_path / "00_INBOX").mkdir()
    (tmp_path / "00_INBOX" / "Inbox Tasks.md").write_text("# Inbox\n")
    (tmp_path / "10_Command Center").mkdir()
    (tmp_path / "10_Command Center" / "Vault Index.md").write_text("# Index\n")
    (tmp_path / "50_Log" / "Session Scratch").mkdir(parents=True)
    (tmp_path / "50_Log" / "Session Scratch" / "session-scratch.md").write_text("# Scratch\n")
    (tmp_path / ".claude").mkdir()
    # Partial paths — only inbox customized; other keys missing
    config = {
        "vault": {"para_naming": "underscores"},
        "paths": {"inbox": "00_INBOX"},
    }
    (tmp_path / ".claude" / "cirrius-config.json").write_text(json.dumps(config) + "\n")

    findings = scan_vault(tmp_path)
    assert findings["critical"] == []
    assert findings["warnings"] == []


def test_spaces_vault_stale_cop(tmp_path):
    """Stale COP detection works on space-separated vault."""
    from scan_vault import scan_vault

    _make_spaces_vault(tmp_path)
    cop_dir = tmp_path / "20 Projects" / "Project Alpha"
    cop_dir.mkdir(parents=True)
    (cop_dir / "COP - Alpha.md").write_text(
        "---\nlast_updated: 2020-01-01\nreview_cycle: 7\n---\n# COP\n"
    )

    findings = scan_vault(tmp_path)
    assert any(f["check"] == "stale_cop" for f in findings["warnings"])
