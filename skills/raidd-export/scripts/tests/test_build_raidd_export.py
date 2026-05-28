"""Tests for build_raidd_export.py."""
import json
import pytest


def test_build_creates_xlsx(tmp_path):
    """build() creates a valid .xlsx file."""
    from build_raidd_export import build

    content = {
        "engagement": "Test Corp",
        "export_date": "2026-04-22",
        "items": [
            {
                "custom_id": "ENG-001",
                "raidd_type": "Risk",
                "title": "Test risk",
                "status": "monitoring",
                "owners": "Jane Doe",
                "date_raised": "2026-04-01",
                "severity": "High",
                "url": "https://app.clickup.com/t/EXAMPLE1",
            }
        ],
    }
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))

    assert output_file.exists()
    assert output_file.stat().st_size > 0


def test_build_sheet_name_truncated(tmp_path):
    """build() truncates sheet name to 31 chars for Excel compliance."""
    from build_raidd_export import build
    from openpyxl import load_workbook

    engagement = "A Very Long Engagement Name That Exceeds Limit"
    content = {"engagement": engagement, "export_date": "2026-04-22", "items": []}
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))

    wb = load_workbook(str(output_file))
    assert all(len(name) <= 31 for name in wb.sheetnames)


def test_build_row_count(tmp_path):
    """build() writes the correct number of data rows."""
    from build_raidd_export import build
    from openpyxl import load_workbook

    items = [{"custom_id": f"E-{i}", "raidd_type": "Risk", "title": f"Risk {i}"} for i in range(3)]
    content = {"engagement": "Test", "export_date": "2026-04-22", "items": items}
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))

    wb = load_workbook(str(output_file))
    ws = wb.active
    # Row 1 is header; rows 2-4 are data
    assert ws.max_row == 4


def test_build_empty_items(tmp_path):
    """build() succeeds with an empty items list."""
    from build_raidd_export import build

    content = {"engagement": "Test", "export_date": "2026-04-22", "items": []}
    content_file = tmp_path / "content.json"
    content_file.write_text(json.dumps(content), encoding="utf-8")
    output_file = tmp_path / "out.xlsx"

    build(str(content_file), str(output_file))  # Should not raise

    assert output_file.exists()


def test_build_missing_file_exits(tmp_path, capsys):
    """main() exits with code 1 when content file does not exist."""
    import sys
    from build_raidd_export import main

    sys.argv = ["build_raidd_export.py", "/nonexistent/content.json", str(tmp_path / "out.xlsx")]
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "ERROR" in captured.err
