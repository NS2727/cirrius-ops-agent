#!/usr/bin/env python3
"""
Build a formatted RAIDD Log Excel (.xlsx) file from a JSON content file.

Usage:
    python3 build_raidd_export.py <content_json_path> <output_xlsx_path>

Input JSON schema:
{
    "engagement": "Acme Corp",
    "export_date": "2026-04-02",
    "items": [
        {
            "custom_id": "ENG-001",
            "raidd_type": "Risk",
            "title": "Some risk description",
            "status": "monitoring",
            "owners": "Jane Doe, John Smith",
            "date_raised": "2026-03-15",
            "severity": "High",
            "source_type": "Call / Meeting",
            "source_name": "Project Daily Standup",
            "mitigation_plan": "Escalate to...",
            "client_visible": "Yes",
            "url": "https://app.clickup.com/t/EXAMPLE1"
        }
    ]
}
"""

import argparse
import json
import os
import subprocess
import sys

try:
    from openpyxl import Workbook
    from openpyxl.styles import (
        Alignment,
        Border,
        Font,
        PatternFill,
        Side,
    )
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl is not installed. Run: pip3 install openpyxl", file=sys.stderr)
    sys.exit(1)


# --- Constants ---

COLUMNS = [
    ("ID", 12),
    ("RAIDD Type", 14),
    ("Title", 50),
    ("Status", 14),
    ("Owner(s)", 22),
    ("Date Raised", 14),
    ("Severity", 12),
    ("Source Type", 14),
    ("Source Name", 30),
    ("Mitigation Plan", 50),
    ("Client Visible", 14),
    ("URL", 40),
]

# Row fill colors by RAIDD Type
TYPE_FILLS = {
    "Risk":       PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid"),
    "Issue":      PatternFill(start_color="FDEBD0", end_color="FDEBD0", fill_type="solid"),
    "Assumption": PatternFill(start_color="D4E6F1", end_color="D4E6F1", fill_type="solid"),
    "Dependency": PatternFill(start_color="FCF3CF", end_color="FCF3CF", fill_type="solid"),
    "Decision":   PatternFill(start_color="D5F5E3", end_color="D5F5E3", fill_type="solid"),
}

HEADER_FILL = PatternFill(start_color="1A1A2E", end_color="1A1A2E", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
DATA_FONT = Font(name="Calibri", size=10, color="333333")
LINK_FONT = Font(name="Calibri", size=10, color="0563C1", underline="single")
THIN_BORDER = Border(
    left=Side(style="thin", color="D5D8DC"),
    right=Side(style="thin", color="D5D8DC"),
    top=Side(style="thin", color="D5D8DC"),
    bottom=Side(style="thin", color="D5D8DC"),
)


def build(content_path: str, output_path: str) -> None:
    """Build the RAIDD Log Excel file."""

    with open(content_path, "r") as f:
        data = json.load(f)

    engagement = data.get("engagement", "Unknown")
    export_date = data.get("export_date", "")
    items = data.get("items", [])

    wb = Workbook()
    ws = wb.active

    # Sheet name (max 31 chars for Excel)
    sheet_name = f"RAIDD Log - {engagement}"
    ws.title = sheet_name[:31]

    # --- Header row ---
    for col_idx, (col_name, col_width) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
        ws.column_dimensions[get_column_letter(col_idx)].width = col_width

    # --- Data rows ---
    for row_idx, item in enumerate(items, start=2):
        raidd_type = item.get("raidd_type", "")
        row_fill = TYPE_FILLS.get(raidd_type, PatternFill())

        values = [
            item.get("custom_id", ""),
            raidd_type,
            item.get("title", ""),
            item.get("status", ""),
            item.get("owners", ""),
            item.get("date_raised", ""),
            item.get("severity", ""),
            item.get("source_type", ""),
            item.get("source_name", ""),
            item.get("mitigation_plan", ""),
            item.get("client_visible", ""),
            item.get("url", ""),
        ]

        for col_idx, val in enumerate(values, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.font = DATA_FONT
            cell.alignment = Alignment(
                horizontal="left",
                vertical="top",
                wrap_text=(col_idx in (3, 10)),  # Title and Mitigation Plan
            )
            cell.fill = row_fill
            cell.border = THIN_BORDER

        # URL column — hyperlink
        url_cell = ws.cell(row=row_idx, column=12)
        url_val = item.get("url", "")
        if url_val:
            url_cell.hyperlink = url_val
            url_cell.font = LINK_FONT
            url_cell.value = url_val

    # --- Formatting ---
    # Freeze header row
    ws.freeze_panes = "A2"

    # Auto-filter
    last_row = max(len(items) + 1, 2)
    last_col = get_column_letter(len(COLUMNS))
    ws.auto_filter.ref = f"A1:{last_col}{last_row}"

    # Row height for header
    ws.row_dimensions[1].height = 30

    # --- Save ---
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    wb.save(output_path)

    # Strip macOS quarantine attribute
    try:
        subprocess.run(
            ["xattr", "-d", "com.apple.quarantine", output_path],
            capture_output=True,
        )
    except Exception:
        pass  # Not critical

    file_size = os.path.getsize(output_path)
    print(f"SUCCESS: {output_path} ({file_size:,} bytes, {len(items)} rows)")


def main():
    parser = argparse.ArgumentParser(description="Build RAIDD Log Excel export")
    parser.add_argument("content_json", help="Path to content JSON file")
    parser.add_argument("output_xlsx", help="Path for output .xlsx file")
    args = parser.parse_args()

    if not os.path.isfile(args.content_json):
        print(f"ERROR: Content file not found: {args.content_json}", file=sys.stderr)
        sys.exit(1)

    build(args.content_json, args.output_xlsx)


if __name__ == "__main__":
    main()
