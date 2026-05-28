"""Tests for audit.py — mis-home detection, decay rules, theme clustering."""
from __future__ import annotations
from datetime import date
from pathlib import Path
import pytest


# --- parse_memory_bank ---

def test_parse_memory_bank_returns_empty_for_empty_file(tmp_path):
    """Empty MB file returns empty dict."""
    from audit import parse_memory_bank
    mb = tmp_path / "mb.md"
    mb.write_text("")
    assert parse_memory_bank(mb) == {}


def test_parse_memory_bank_sections_extracted(tmp_path):
    """MB with two sections returns dict with correct keys and entries."""
    from audit import parse_memory_bank
    mb = tmp_path / "mb.md"
    mb.write_text(
        "---\ntype: memory_bank\n---\n"
        "# Memory Bank\n\n"
        "## Contextual Memory\n\n"
        "### User Preferences\n"
        "Prefers dark mode\n"
        "Likes short responses\n\n"
        "### Technical Decisions\n"
        "Use pathlib over os.path\n"
    )
    result = parse_memory_bank(mb)
    assert "User Preferences" in result
    assert result["User Preferences"] == ["Prefers dark mode", "Likes short responses"]
    assert "Technical Decisions" in result
    assert result["Technical Decisions"] == ["Use pathlib over os.path"]


def test_parse_memory_bank_skips_frontmatter(tmp_path):
    """Frontmatter block is not included in any section."""
    from audit import parse_memory_bank
    mb = tmp_path / "mb.md"
    mb.write_text(
        "---\ntype: memory_bank\nlast_compacted: 2026-01-01\n---\n"
        "### User Preferences\n"
        "Entry one\n"
    )
    result = parse_memory_bank(mb)
    assert "User Preferences" in result
    assert result["User Preferences"] == ["Entry one"]
    # Frontmatter keys should not appear as entries
    for entries in result.values():
        for e in entries:
            assert "last_compacted" not in e


# --- detect_mishomed ---

def test_detect_mishomed_person_known():
    """Entry mentioning a name in people_index is flagged person-specific."""
    from audit import detect_mishomed
    sections = {"Technical Decisions": ["John Smith prefers weekly syncs"]}
    result = detect_mishomed(sections, people_index=["John Smith"], project_slugs=[])
    assert len(result) == 1
    assert result[0].reason == "person-specific"
    assert "John Smith" in result[0].suggested_dest


def test_detect_mishomed_person_unknown():
    """Entry with name-like pattern but empty people_index is flagged ambiguous."""
    from audit import detect_mishomed
    sections = {"User Preferences": ["Jane Doe requested weekly reports"]}
    result = detect_mishomed(sections, people_index=[], project_slugs=[])
    assert len(result) == 1
    assert result[0].reason == "ambiguous"
    assert result[0].suggested_dest == "needs user review"


def test_detect_mishomed_project_slug():
    """Entry mentioning a project slug is flagged project-specific."""
    from audit import detect_mishomed
    sections = {"Technical Decisions": ["Acme Corp migration uses Postgres"]}
    result = detect_mishomed(sections, people_index=[], project_slugs=["Acme Corp"])
    assert len(result) == 1
    assert result[0].reason == "project-specific"


def test_detect_mishomed_clean_entry():
    """Entry with no flags returns empty list."""
    from audit import detect_mishomed
    sections = {"User Preferences": ["Prefers dark mode"]}
    result = detect_mishomed(sections, people_index=["Alice Brown"], project_slugs=["Omega"])
    assert result == []


# --- apply_decay_rules ---

def test_decay_pending_recommendation_stale():
    """Pending entry 4 months old with 3-month threshold is flagged."""
    from audit import apply_decay_rules
    sections = {"Pending Recommendations": ["[2025-12-01] Upgrade to Python 3.12"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "pending-stale"
    assert result[0].entry_date == date(2025, 12, 1)


def test_decay_pending_recommendation_fresh():
    """Pending entry 1 month old is not flagged."""
    from audit import apply_decay_rules
    sections = {"Pending Recommendations": ["[2026-03-20] Add dark theme"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert result == []


def test_decay_implemented_improvement_aged():
    """Implemented entry 7 months old with 6-month threshold is flagged."""
    from audit import apply_decay_rules
    sections = {"Implemented Improvements": ["[2025-09-01] Added auto-save"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "implemented-aged"


def test_decay_friction_resolved_by_improvement():
    """Friction text matching improvement text is flagged resolved."""
    from audit import apply_decay_rules
    sections = {
        "Friction Points Observed": ["[2026-01-10] Calendar lookup requires manual steps"],
        "Implemented Improvements": ["[2026-02-15] Calendar lookup automated via MCP"],
    }
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    reasons = {c.reason for c in result}
    assert "resolved-by-improvement" in reasons


def test_decay_today_injectable():
    """Passing explicit today produces deterministic results."""
    from audit import apply_decay_rules
    sections = {"Pending Recommendations": ["[2025-06-01] Old recommendation"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 1, 1),
    )
    assert len(result) == 1
    assert result[0].entry_date == date(2025, 6, 1)


def test_decay_entry_no_date_skipped():
    """Entry with no parseable date cannot trigger date-based rules."""
    from audit import apply_decay_rules
    sections = {"Pending Recommendations": ["Upgrade to Python 3.12 (no date)"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert result == []


def test_decay_feature_gap_resolved_at_marker():
    """Feature Gap entry with resolved_at: marker is flagged for archival."""
    from audit import apply_decay_rules
    sections = {"Feature Gap Ideas": ["[2025-11-01] Slack search resolved_at: 2026-01-15"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "resolved-at-marker"


def test_decay_feature_gap_no_marker_skipped():
    """Feature Gap entry without resolved_at: marker is not flagged."""
    from audit import apply_decay_rules
    sections = {"Feature Gap Ideas": ["[2025-11-01] Add Slack search integration"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert result == []


def test_decay_user_preferences_superseded():
    """User Preferences entry with supersedes keyword is flagged."""
    from audit import apply_decay_rules
    sections = {"User Preferences": ["Dark mode supersedes light mode preference"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "superseded"
    assert result[0].section == "User Preferences"


def test_decay_workflow_patterns_replaces():
    """Workflow Patterns entry with replaces keyword is flagged."""
    from audit import apply_decay_rules
    sections = {"Workflow Patterns": ["New PR flow replaces old Jenkins pipeline"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "superseded"
    assert result[0].section == "Workflow Patterns"


def test_decay_user_preferences_no_supersede_keyword_skipped():
    """User Preferences entry without supersede keywords is not flagged."""
    from audit import apply_decay_rules
    sections = {"User Preferences": ["Prefers morning standups"]}
    result = apply_decay_rules(
        sections,
        thresholds={"pending_months": 3, "implemented_months": 6},
        today=date(2026, 4, 15),
    )
    assert result == []


# --- apply_decay_rules default thresholds ---

def test_decay_pending_uses_new_default_threshold():
    """Empty thresholds dict uses 2-month pending default (not old 3-month)."""
    from audit import apply_decay_rules
    # Entry 65 days old — stale under 2-month default (~60d) but fresh under old 3-month (~90d)
    sections = {"Pending Recommendations": ["[2026-02-01] Upgrade logging library"]}
    result = apply_decay_rules(
        sections,
        thresholds={},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "pending-stale"


def test_decay_implemented_uses_new_default_threshold():
    """Empty thresholds dict uses 4-month implemented default (not old 6-month)."""
    from audit import apply_decay_rules
    # Entry 5 months old — stale under 4-month default (~120d) but fresh under old 6-month (~180d)
    sections = {"Implemented Improvements": ["[2025-11-01] Added dark mode"]}
    result = apply_decay_rules(
        sections,
        thresholds={},
        today=date(2026, 4, 15),
    )
    assert len(result) == 1
    assert result[0].reason == "implemented-aged"


# --- detect_theme_clusters ---

def test_cluster_below_min_size():
    """4 entries on same theme returns no cluster (below min_cluster_size=5)."""
    from audit import detect_theme_clusters
    sections = {
        "User Preferences": [
            "scheduler config timezone setup required",
            "scheduler config cron job setup",
            "scheduler config deployment setup",
            "scheduler config testing setup",
        ]
    }
    result = detect_theme_clusters(sections, min_cluster_size=5)
    assert result == []


def test_cluster_at_min_size():
    """5 entries with high keyword overlap returns one cluster."""
    from audit import detect_theme_clusters
    sections = {
        "Friction Points Observed": [
            "scheduler cron config timezone required manual",
            "scheduler cron config deployment required manual",
            "scheduler cron config testing required manual",
            "scheduler cron config migration required manual",
            "scheduler cron config monitoring required manual",
        ]
    }
    result = detect_theme_clusters(sections, min_cluster_size=5, similarity_threshold=0.25)
    assert len(result) == 1
    assert len(result[0].entries) == 5


def test_cluster_dissimilar_entries():
    """10 entries with no keyword overlap returns no clusters."""
    from audit import detect_theme_clusters
    sections = {
        "User Preferences": [
            "alpha bravo charlie",
            "delta echo foxtrot",
            "golf hotel india",
            "juliet kilo lima",
            "mike november oscar",
            "papa quebec romeo",
            "sierra tango uniform",
            "victor whiskey xray",
            "yankee zulu alpha2",
            "bravo2 charlie2 delta2",
        ]
    }
    result = detect_theme_clusters(sections, min_cluster_size=5)
    assert result == []


def test_cluster_keywords_in_result():
    """Cluster result contains correct shared keywords."""
    from audit import detect_theme_clusters
    sections = {
        "Feature Gap Ideas": [
            "database migration automation needed urgently",
            "database migration rollback automation needed",
            "database migration testing automation needed",
            "database migration staging automation needed",
            "database migration monitoring automation needed",
        ]
    }
    result = detect_theme_clusters(sections, min_cluster_size=5, similarity_threshold=0.25)
    assert len(result) == 1
    # The top keywords should include 'database' and 'automation' (highest frequency)
    kws = set(result[0].theme_keywords)
    assert "database" in kws
    assert "automation" in kws


# --- format_archive_block ---

def test_format_archive_block():
    """Archive block has correct heading and entry format."""
    from audit import format_archive_block
    entries = [
        ("User Preferences", "Prefers dark mode", "superseded"),
        ("Friction Points Observed", "Calendar lookup slow", "resolved"),
    ]
    block = format_archive_block(entries, date(2026, 4, 1), "monthly-curate")
    assert "## Archived 2026-04-01 — monthly-curate" in block
    assert "- **[User Preferences]** Prefers dark mode" in block
    assert "- **[Friction Points Observed]** Calendar lookup slow" in block
