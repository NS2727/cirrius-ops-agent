#!/usr/bin/env python3
"""
snapshot_gap.py - parse a gap/SOW tracker spreadsheet into a structured snapshot,
and answer "is my cached snapshot stale?" so a daily routine only re-pulls the
sheet when it actually changed.

The sheet is NEVER written. Input is a LOCAL .xlsx export of the Google Sheet
(export it first via the Drive connector: get_drive_file_download_url / download
with exportMimeType application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,
because get_drive_file_content only returns tab 1 of a native Sheet).

Modes
-----
build : parse one tab of the xlsx into gap_snapshot.json
    python3 snapshot_gap.py build --xlsx bobs_gap.xlsx --out snapshot.json \
        [--tab last] [--modified-time 2026-05-30T21:00:04Z]

check : compare a live modifiedTime against the cached snapshot (no parsing)
    python3 snapshot_gap.py check --snapshot snapshot.json --modified-time <iso>
    -> prints STALE (re-pull) or FRESH (reuse cache); exit 0 STALE, exit 3 FRESH
"""
import argparse, json, os, re, sys, datetime

CANON = {
    "line_item":   ["project line item", "line item"],
    "include":     ["include?", "include", "inc?"],
    "optional":    ["optional?", "optional"],
    "config_hrs":  ["config hrs", "config hours", "hrs", "hours"],
    "mvp":         ["mvp?", "mvp"],
    "gap_items":   ["gap items", "gap"],
    "notes":       ["notes"],
}
# requirement-ish columns get merged into one "requirement" field (longest wins)
REQ_KEYS = ["requirement", "requirement from sow", "requirement from initial sow",
            "comprehensive requirements", "requirements gathered"]
SECTION_MARKERS = ["not in current sow", "not in sow", "out of scope", "future phase",
                   "optional items", "additional scope"]
BULLET_CHARS = "•*-•‣◦⁃∙ "


def norm(s):
    return re.sub(r"\s+", " ", str(s or "").strip()).lower()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")[:60]


def clean(v):
    if v is None:
        return ""
    return re.sub(r"[ \t]+\n", "\n", str(v).strip())


def split_bullets(cell):
    """GAP cell -> list of bullet strings (newline-delimited, bullet chars stripped)."""
    txt = clean(cell)
    if not txt:
        return []
    out = []
    for ln in txt.split("\n"):
        ln = ln.strip().lstrip(BULLET_CHARS).strip()
        if ln:
            out.append(ln)
    return out


def to_hours(v):
    if v is None or str(v).strip() == "":
        return None
    try:
        return float(str(v).replace(",", "").strip())
    except ValueError:
        return None


def map_columns(header_cells):
    """header row -> {field: col_index}. requirement-ish cols collected separately."""
    colmap, req_cols = {}, []
    for i, cell in enumerate(header_cells):
        h = norm(cell)
        if not h:
            continue
        matched = False
        for field, syns in CANON.items():
            if any(h == s or h.startswith(s) for s in syns):
                colmap.setdefault(field, i)
                matched = True
                break
        if matched:
            continue
        if any(k in h for k in REQ_KEYS):
            req_cols.append(i)
    return colmap, req_cols


def find_header(rows):
    for r, row in enumerate(rows):
        for cell in row:
            if norm(cell) in ("project line item", "line item"):
                return r
    return 0


def parse_sheet(ws):
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return [], {}, []
    hr = find_header(rows)
    header = list(rows[hr])
    colmap, req_cols = map_columns(header)
    li = colmap.get("line_item", 0)
    parsed = []
    for row in rows[hr + 1:]:
        row = list(row)

        def get(field):
            idx = colmap.get(field)
            if idx is None or idx >= len(row):
                return ""
            return clean(row[idx])

        line_item = clean(row[li]) if li < len(row) else ""
        gap = split_bullets(row[colmap["gap_items"]]) if "gap_items" in colmap and colmap["gap_items"] < len(row) else []
        # merge requirement-ish columns: longest non-empty
        req = ""
        for c in req_cols:
            if c < len(row):
                cand = clean(row[c])
                if len(cand) > len(req):
                    req = cand
        include, optional, hrs, mvp, notes = (get("include"), get("optional"),
                                              get("config_hrs"), get("mvp"), get("notes"))
        if not any([line_item, include, optional, hrs, mvp, notes, gap, req]):
            continue  # fully blank row
        is_section = bool(line_item) and not any([include, optional, hrs, gap]) and (
            norm(line_item) in SECTION_MARKERS or norm(line_item) in [m for m in SECTION_MARKERS])
        parsed.append({
            "row_key": slug(line_item) or f"row-{len(parsed)+1}",
            "line_item": line_item,
            "include": include,
            "optional": optional,
            "config_hrs": to_hours(hrs),
            "mvp": mvp,
            "requirement": req,
            "gap_items": gap,
            "notes": notes,
            "is_section": is_section,
        })
    totals = {
        "line_items": sum(1 for r in parsed if not r["is_section"]),
        "config_hrs_total": round(sum(r["config_hrs"] or 0 for r in parsed), 1),
        "rows_with_gap": sum(1 for r in parsed if r["gap_items"]),
        "rows_without_gap": sum(1 for r in parsed if not r["gap_items"] and not r["is_section"]),
    }
    return parsed, totals, header


def pick_tab(wb, tab):
    names = wb.sheetnames
    if tab in (None, "last"):
        return names[-1]
    if tab == "first":
        return names[0]
    if tab.isdigit():
        return names[int(tab)]
    for n in names:
        if norm(n) == norm(tab):
            return n
    return names[-1]


def build(args):
    import openpyxl
    wb = openpyxl.load_workbook(args.xlsx, data_only=True, read_only=True)
    tab = pick_tab(wb, args.tab)
    rows, totals, header = parse_sheet(wb[tab])
    snap = {
        "source": {
            "xlsx": os.path.abspath(args.xlsx),
            "tab": tab,
            "all_tabs": wb.sheetnames,
            "modified_time": args.modified_time or "",
            "config_key": args.config or "",
        },
        "snapshotted_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "header": [clean(h) for h in header],
        "totals": totals,
        "rows": rows,
    }
    with open(args.out, "w") as f:
        json.dump(snap, f, indent=2, ensure_ascii=False)
    print(f"Snapshot written: {args.out}")
    print(f"  tab: {tab}  (all tabs: {', '.join(wb.sheetnames)})")
    print(f"  line items: {totals['line_items']}  config hrs: {totals['config_hrs_total']}"
          f"  rows w/ gap: {totals['rows_with_gap']}  w/o: {totals['rows_without_gap']}")
    return 0


def check(args):
    if not os.path.exists(args.snapshot):
        print("STALE")
        print("  reason: no snapshot exists yet", file=sys.stderr)
        return 0
    snap = json.load(open(args.snapshot))
    cached = (snap.get("source", {}) or {}).get("modified_time", "")
    live = args.modified_time or ""
    if not cached or not live or live > cached:
        print("STALE")
        print(f"  cached={cached!r} live={live!r}", file=sys.stderr)
        return 0
    print("FRESH")
    print(f"  cached={cached!r} live={live!r}", file=sys.stderr)
    return 3


def main():
    ap = argparse.ArgumentParser(description="Parse a gap/SOW tracker xlsx into a snapshot, or check snapshot freshness.")
    sub = ap.add_subparsers(dest="mode", required=True)

    b = sub.add_parser("build", help="parse xlsx -> snapshot.json")
    b.add_argument("--xlsx", required=True, help="local .xlsx export of the gap sheet")
    b.add_argument("--out", required=True)
    b.add_argument("--tab", default="last", help="last | first | <index> | <tab name> (default: last/authoritative)")
    b.add_argument("--modified-time", default="", help="Drive modifiedTime of the sheet (ISO); enables freshness checks")
    b.add_argument("--config", default="", help="config key from references/gap-trackers.md (for traceability)")
    b.set_defaults(func=build)

    c = sub.add_parser("check", help="is the cached snapshot stale vs a live modifiedTime?")
    c.add_argument("--snapshot", required=True)
    c.add_argument("--modified-time", required=True, help="live Drive modifiedTime (ISO)")
    c.set_defaults(func=check)

    args = ap.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
