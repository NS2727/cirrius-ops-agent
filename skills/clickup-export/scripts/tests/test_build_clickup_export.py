"""Tests for build_clickup_export.py."""
import json
import os
import pytest


def test_build_creates_xlsx(tmp_path):
    """build() creates a valid .xlsx file at the specified output path."""
    from build_clickup_export import build

    content = {
        "engagement": "Test Corp",
        "export_date": "2026-04-22",
        "action_items": [
            {
                "custom_id": "AI-001",
                "title": "Test action item",
                "status": "open",
                "assignees": "Jane Doe",
                "due_date": "2026-05-01",
            }
        ],
        "requirements": [],
        "user_stories": [],
    }
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))

    assert output_file.exists()
    assert output_file.stat().st_size > 0


def test_build_creates_all_three_tabs(tmp_path):
    """build() creates a workbook with Action Items, Requirements, and User Stories tabs."""
    from build_clickup_export import build
    from openpyxl import load_workbook

    content = {
        "engagement": "Acme",
        "export_date": "2026-04-22",
        "action_items": [],
        "requirements": [],
        "user_stories": [],
    }
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))

    wb = load_workbook(str(output_file))
    assert "Action Items" in wb.sheetnames
    assert "Requirements" in wb.sheetnames
    assert "User Stories" in wb.sheetnames


def test_build_action_items_row_count(tmp_path):
    """build() writes correct number of data rows to Action Items tab."""
    from build_clickup_export import build
    from openpyxl import load_workbook

    items = [{"custom_id": f"AI-{i:03d}", "title": f"Item {i}"} for i in range(5)]
    content = {
        "engagement": "Test",
        "export_date": "2026-04-22",
        "action_items": items,
        "requirements": [],
        "user_stories": [],
    }
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))

    wb = load_workbook(str(output_file))
    ws = wb["Action Items"]
    # Row 1 is header; rows 2-6 are data
    assert ws.max_row == 6


def test_build_missing_file_exits(tmp_path, capsys):
    """main() exits with code 1 when content file does not exist."""
    import sys
    from build_clickup_export import main

    sys.argv = ["build_clickup_export.py", "/nonexistent/content.json", str(tmp_path / "out.xlsx")]
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "ERROR" in captured.err


def test_slugify_behavior_in_columns():
    """ACTION_ITEM_COLS, REQUIREMENT_COLS, USER_STORY_COLS are non-empty lists of tuples."""
    from build_clickup_export import ACTION_ITEM_COLS, REQUIREMENT_COLS, USER_STORY_COLS

    for col_list in [ACTION_ITEM_COLS, REQUIREMENT_COLS, USER_STORY_COLS]:
        assert len(col_list) > 0
        for name, width in col_list:
            assert isinstance(name, str) and len(name) > 0
            assert isinstance(width, int) and width > 0
