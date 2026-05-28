#!/usr/bin/env python3
"""
Build a multi-tab ClickUp Export Excel (.xlsx) file from a JSON content file.

Produces three tabs:
  - Action Items  (from the engagement's Project Management list)
  - Requirements  (from the engagement's Project Plan list, taskType=Requirement)
  - User Stories  (from the engagement's Project Plan list, taskType=User Story)

Usage:
    python3 build_clickup_export.py <content_json_path> <output_xlsx_path>

Input JSON schema:
{
    "engagement": "Acme Corp",
    "export_date": "2026-04-02",
    "action_items": [ { ...fields... } ],
    "requirements":  [ { ...fields... } ],
    "user_stories":  [ { ...fields... } ]
}
"""

import argparse
import json
import os
import subprocess
import sys

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl is not installed. Run: pip3 install openpyxl", file=sys.stderr)
    sys.exit(1)


# ── Shared style constants ────────────────────────────────────────────────────

DATA_FONT       = Font(name="Calibri", size=10, color="333333")
LINK_FONT       = Font(name="Calibri", size=10, color="0563C1", underline="single")
THIN_BORDER     = Border(
    left=Side(style="thin", color="D5D8DC"),
    right=Side(style="thin", color="D5D8DC"),
    top=Side(style="thin", color="D5D8DC"),
    bottom=Side(style="thin", color="D5D8DC"),
)

# Per-tab header fills and zebra stripe fills
TAB_STYLES = {
    "action_items": {
        "header_fill":  PatternFill(start_color="1A1A2E", end_color="1A1A2E", fill_type="solid"),
        "stripe_fill":  PatternFill(start_color="EBF5FB", end_color="EBF5FB", fill_type="solid"),
        "tab_color":    "1F6FAE",   # blue
        "sheet_title":  "Action Items",
    },
    "requirements": {
        "header_fill":  PatternFill(start_color="1E5631", end_color="1E5631", fill_type="solid"),
        "stripe_fill":  PatternFill(start_color="E9F7EF", end_color="E9F7EF", fill_type="solid"),
        "tab_color":    "1E8449",   # green
        "sheet_title":  "Requirements",
    },
    "user_stories": {
        "header_fill":  PatternFill(start_color="4A235A", end_color="4A235A", fill_type="solid"),
        "stripe_fill":  PatternFill(start_color="F5EEF8", end_color="F5EEF8", fill_type="solid"),
        "tab_color":    "7D3C98",   # purple
        "sheet_title":  "User Stories",
    },
}

# ── Column definitions ────────────────────────────────────────────────────────

ACTION_ITEM_COLS = [
    ("ID",               12),
    ("Title",            50),
    ("Status",           14),
    ("Status Detail",    20),
    ("Assignee(s)",      22),
    ("Due Date",         14),
    ("Priority",         10),
    ("Source Type",      16),
    ("Source Name",      28),
    ("Date Raised",      14),
    ("Governance Level", 18),
    ("Blocks Go-Live",   16),
    ("Next Action",      36),
    ("Revisit Date",     14),
    ("Client Visible",   14),
    ("URL",              40),
]

REQUIREMENT_COLS = [
    ("ID",                  12),
    ("Title",               50),
    ("Status",              14),
    ("Status Detail",       20),
    ("Owner",               20),
    ("Priority",            10),
    ("Business Area",       20),
    ("Salesforce Cloud",    20),
    ("Phase",               12),
    ("Sprint",              14),
    ("Blocks Go-Live",      16),
    ("Goal",                50),
    ("Acceptance Criteria", 50),
    ("Client Visible",      14),
    ("URL",                 40),
]

USER_STORY_COLS = [
    ("ID",                  12),
    ("Title",               50),
    ("Status",              14),
    ("Status Detail",       20),
    ("Owner",               20),
    ("As A (Persona)",      24),
    ("I Need / Want",       40),
    ("So That",             36),
    ("Acceptance Criteria", 50),
    ("Priority",            10),
    ("Business Area",       20),
    ("Sprint",              14),
    ("Blocks Go-Live",      16),
    ("Client Visible",      14),
    ("URL",                 40),
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_header_font(fill_color: str) -> Font:
    """White bold Calibri 11pt for any dark header fill."""
    return Font(name="Calibri", size=11, bold=True, color="FFFFFF")


def write_header_row(ws, columns: list, header_fill, header_font) -> None:
    for col_idx, (col_name, col_width) in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
        ws.column_dimensions[get_column_letter(col_idx)].width = col_width
    ws.row_dimensions[1].height = 30


def write_data_cell(ws, row_idx: int, col_idx: int, value,
                    row_fill, wrap: bool = False, is_url: bool = False) -> None:
    cell = ws.cell(row=row_idx, column=col_idx, value=value or "")
    cell.fill = row_fill
    cell.border = THIN_BORDER
    if is_url and value:
        cell.hyperlink = value
        cell.font = LINK_FONT
        cell.value = value
    else:
        cell.font = DATA_FONT
    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=wrap)


def finalize_sheet(ws, columns: list, row_count: int) -> None:
    """Freeze header, apply auto-filter."""
    ws.freeze_panes = "A2"
    last_col = get_column_letter(len(columns))
    last_row = max(row_count + 1, 2)
    ws.auto_filter.ref = f"A1:{last_col}{last_row}"


# ── Sheet builders ────────────────────────────────────────────────────────────

def build_action_items_sheet(ws, items: list, style: dict) -> None:
    header_fill = style["header_fill"]
    stripe_fill = style["stripe_fill"]
    header_font = make_header_font(style["header_fill"].fgColor.rgb)

    write_header_row(ws, ACTION_ITEM_COLS, header_fill, header_font)

    for row_idx, item in enumerate(items, start=2):
        row_fill = stripe_fill if row_idx % 2 == 0 else PatternFill()

        # Wrap columns: Title(2), Next Action(13)
        wrap_cols = {2, 13}
        url_col   = 16

        values = [
            item.get("custom_id", ""),
            item.get("title", ""),
            item.get("status", ""),
            item.get("status_detail", ""),
            item.get("assignees", ""),
            item.get("due_date", ""),
            item.get("priority", ""),
            item.get("source_type", ""),
            item.get("source_name", ""),
            item.get("date_raised", ""),
            item.get("governance_level", ""),
            item.get("blocks_go_live", ""),
            item.get("next_action", ""),
            item.get("revisit_date", ""),
            item.get("client_visible", ""),
            item.get("url", ""),
        ]

        for col_idx, val in enumerate(values, start=1):
            write_data_cell(
                ws, row_idx, col_idx, val, row_fill,
                wrap=(col_idx in wrap_cols),
                is_url=(col_idx == url_col),
            )

    finalize_sheet(ws, ACTION_ITEM_COLS, len(items))


def build_requirements_sheet(ws, items: list, style: dict) -> None:
    header_fill = style["header_fill"]
    stripe_fill = style["stripe_fill"]
    header_font = make_header_font(style["header_fill"].fgColor.rgb)

    write_header_row(ws, REQUIREMENT_COLS, header_fill, header_font)

    for row_idx, item in enumerate(items, start=2):
        row_fill = stripe_fill if row_idx % 2 == 0 else PatternFill()

        # Wrap columns: Title(2), Goal(12), Acceptance Criteria(13)
        wrap_cols = {2, 12, 13}
        url_col   = 15

        values = [
            item.get("custom_id", ""),
            item.get("title", ""),
            item.get("status", ""),
            item.get("status_detail", ""),
            item.get("owner", ""),
            item.get("priority", ""),
            item.get("business_area", ""),
            item.get("salesforce_cloud", ""),
            item.get("phase", ""),
            item.get("sprint", ""),
            item.get("blocks_go_live", ""),
            item.get("goal", ""),
            item.get("acceptance_criteria", ""),
            item.get("client_visible", ""),
            item.get("url", ""),
        ]

        for col_idx, val in enumerate(values, start=1):
            write_data_cell(
                ws, row_idx, col_idx, val, row_fill,
                wrap=(col_idx in wrap_cols),
                is_url=(col_idx == url_col),
            )

    finalize_sheet(ws, REQUIREMENT_COLS, len(items))


def build_user_stories_sheet(ws, items: list, style: dict) -> None:
    header_fill = style["header_fill"]
    stripe_fill = style["stripe_fill"]
    header_font = make_header_font(style["header_fill"].fgColor.rgb)

    write_header_row(ws, USER_STORY_COLS, header_fill, header_font)

    for row_idx, item in enumerate(items, start=2):
        row_fill = stripe_fill if row_idx % 2 == 0 else PatternFill()

        # Wrap columns: Title(2), I Need/Want(7), So That(8), Acceptance Criteria(9)
        wrap_cols = {2, 7, 8, 9}
        url_col   = 15

        values = [
            item.get("custom_id", ""),
            item.get("title", ""),
            item.get("status", ""),
            item.get("status_detail", ""),
            item.get("owner", ""),
            item.get("persona", ""),
            item.get("goal", ""),
            item.get("so_that", ""),
            item.get("acceptance_criteria", ""),
            item.get("priority", ""),
            item.get("business_area", ""),
            item.get("sprint", ""),
            item.get("blocks_go_live", ""),
            item.get("client_visible", ""),
            item.get("url", ""),
        ]

        for col_idx, val in enumerate(values, start=1):
            write_data_cell(
                ws, row_idx, col_idx, val, row_fill,
                wrap=(col_idx in wrap_cols),
                is_url=(col_idx == url_col),
            )

    finalize_sheet(ws, USER_STORY_COLS, len(items))


# ── Main builder ──────────────────────────────────────────────────────────────

def build(content_path: str, output_path: str) -> None:
    with open(content_path, "r") as f:
        data = json.load(f)

    engagement    = data.get("engagement", "Unknown")
    export_date   = data.get("export_date", "")
    action_items  = data.get("action_items", [])
    requirements  = data.get("requirements", [])
    user_stories  = data.get("user_stories", [])

    wb = Workbook()
    wb.remove(wb.active)  # remove default blank sheet

    # ── Action Items tab ──
    ws_ai = wb.create_sheet("Action Items")
    ws_ai.sheet_properties.tabColor = TAB_STYLES["action_items"]["tab_color"]
    build_action_items_sheet(ws_ai, action_items, TAB_STYLES["action_items"])

    # ── Requirements tab ──
    ws_req = wb.create_sheet("Requirements")
    ws_req.sheet_properties.tabColor = TAB_STYLES["requirements"]["tab_color"]
    build_requirements_sheet(ws_req, requirements, TAB_STYLES["requirements"])

    # ── User Stories tab (always included, may be empty) ──
    ws_us = wb.create_sheet("User Stories")
    ws_us.sheet_properties.tabColor = TAB_STYLES["user_stories"]["tab_color"]
    build_user_stories_sheet(ws_us, user_stories, TAB_STYLES["user_stories"])

    # ── Save ──
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    wb.save(output_path)

    # Strip macOS quarantine attribute
    try:
        subprocess.run(
            ["xattr", "-d", "com.apple.quarantine", output_path],
            capture_output=True,
        )
    except Exception:
        pass

    file_size = os.path.getsize(output_path)
    print(
        f"SUCCESS: {output_path} "
        f"({file_size:,} bytes) — "
        f"{len(action_items)} action items, "
        f"{len(requirements)} requirements, "
        f"{len(user_stories)} user stories"
    )


def main():
    parser = argparse.ArgumentParser(description="Build ClickUp multi-tab Excel export")
    parser.add_argument("content_json", help="Path to content JSON file")
    parser.add_argument("output_xlsx",  help="Path for output .xlsx file")
    args = parser.parse_args()

    if not os.path.isfile(args.content_json):
        print(f"ERROR: Content file not found: {args.content_json}", file=sys.stderr)
        sys.exit(1)

    build(args.content_json, args.output_xlsx)


if __name__ == "__main__":
    main()
