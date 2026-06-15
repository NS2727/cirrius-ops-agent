#!/usr/bin/env python3
"""Build a Pre-Read HTML page from a JSON content file and HTML template.

Usage:
    python3 build_pre_read.py <content.json> <output.html> [--template <path>]

The content JSON must follow the schema in references/content-schema.md.
The template defaults to assets/pre-read-template.html relative to this script.
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from html import escape
from typing import Optional

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TEMPLATE = os.path.join(SCRIPT_DIR, "..", "assets", "pre-read-template.html")

# Default brand colors (Cirrius navy + gold) — used when no branding provided
DEFAULT_PRIMARY = "#1a365d"
DEFAULT_PRIMARY_LIGHT = "#2a4a7f"
DEFAULT_ACCENT = "#e2a612"


# ── Branding helpers ─────────────────────────────────────────────────────────

def hex_to_rgb(h: str):
    """Convert a hex color string to an (r, g, b) tuple."""
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def lighten(h: str, f: float = 0.88) -> str:
    """Lighten a hex color by blending it toward white by factor f (0–1)."""
    r, g, b = hex_to_rgb(h)
    return "#{:02x}{:02x}{:02x}".format(
        min(int(r + (255 - r) * f), 255),
        min(int(g + (255 - g) * f), 255),
        min(int(b + (255 - b) * f), 255),
    )


def load_logo_b64(logo_path: str) -> Optional[str]:
    """Load a logo file and return a data URI string, or None if unavailable."""
    if not logo_path:
        return None
    # Resolve relative paths against the skill root (one level up from scripts/)
    if not os.path.isabs(logo_path):
        logo_path = os.path.normpath(os.path.join(SCRIPT_DIR, "..", logo_path))
    if not os.path.exists(logo_path):
        return None
    ext = os.path.splitext(logo_path)[1].lower().lstrip(".")
    mime = {
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "gif": "image/gif",
        "svg": "image/svg+xml",
        "webp": "image/webp",
    }.get(ext, "image/png")
    with open(logo_path, "rb") as fh:
        data = base64.b64encode(fh.read()).decode()
    return f"data:{mime};base64,{data}"


# ── Escaping helpers ─────────────────────────────────────────────────────────

def js_escape(s: str) -> str:
    """Escape a value for safe insertion into a single-quoted JS string literal.

    The template injects a few token values into JS string contexts (STORAGE_KEY,
    EXPORT_NOTES_TITLE). An unescaped apostrophe in a value like "Bob's" or
    "Lowe's" would terminate the literal and throw a SyntaxError, killing all
    page JS (no tabs, only the first renders). Backslash must be escaped first so
    the escapes added below are not themselves doubled. HTML-context tokens do
    NOT use this — apostrophes are valid in HTML text.
    """
    return (
        s.replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\r", "\\r")
        .replace("\n", "\\n")
    )


# ── Render helpers ──────────────────────────────────────────────────────────

def render_references(refs: list) -> str:
    """Render right-aligned reference lines for the header."""
    lines = []
    for i, ref in enumerate(refs):
        mt = "margin-top:4px;" if i == 0 else ""
        lines.append(
            f'    <div style="{mt}font-size:0.78rem;opacity:0.7;text-align:right">'
            f"Reference: <em>{ref}</em></div>"
        )
    return "\n".join(lines)


def render_budget_strip(budget: dict) -> str:
    """Render a 3-4 metric budget strip for the Purpose tab.

    For managed_services: hours logged, budget remaining, outstanding invoice, engagement end.
    For delivery_project: hours consumed, % consumed, engagement end.
    Metrics are conditionally included based on available fields.
    """
    engagement_type = budget.get("engagement_type", "managed_services")
    metrics = []

    if engagement_type == "managed_services":
        period = budget.get("period_label", "This Month")
        hours_logged = budget.get("hours_logged", 0)
        budget_hours = budget.get("budget_hours", 0)
        hours_remaining = budget.get("hours_remaining", 0)
        pct_remaining = budget.get("pct_remaining", 0)

        metrics.append({
            "label": f"{period} Hours Logged",
            "value": str(hours_logged),
            "sub": f"of {budget_hours} hr monthly budget",
            "color": "#2d3748",
        })
        remaining_color = (
            "#38a169" if pct_remaining > 30
            else "#b7791f" if pct_remaining > 10
            else "#e53e3e"
        )
        metrics.append({
            "label": "Budget Remaining",
            "value": f"{hours_remaining} hrs",
            "sub": f"{pct_remaining}% of monthly",
            "color": remaining_color,
        })
        if budget.get("outstanding_invoice_amount"):
            inv_sub = f'Invoice #{budget.get("outstanding_invoice_number", "")} &middot; {budget.get("outstanding_invoice_date", "")}'
            metrics.append({
                "label": "Outstanding Invoice",
                "value": budget["outstanding_invoice_amount"],
                "sub": inv_sub,
                "color": "#b7791f",
            })
        if budget.get("weeks_remaining") is not None:
            metrics.append({
                "label": "Engagement Remaining",
                "value": f'{budget["weeks_remaining"]} weeks',
                "sub": f'through {budget.get("engagement_end", "")}',
                "color": "#2d3748",
            })

    else:  # delivery_project
        hours_consumed = budget.get("hours_logged", budget.get("hours_consumed", 0))
        budget_hours = budget.get("budget_hours", 0)
        pct_consumed = budget.get("pct_consumed", 0)
        period = budget.get("period_label", "to date")

        burn_color = (
            "#38a169" if pct_consumed < 60
            else "#b7791f" if pct_consumed < 85
            else "#e53e3e"
        )
        metrics.append({
            "label": "Hours Consumed",
            "value": str(hours_consumed),
            "sub": f"of {budget_hours} hr project budget",
            "color": "#2d3748",
        })
        metrics.append({
            "label": "% Budget Consumed",
            "value": f"{pct_consumed}%",
            "sub": period,
            "color": burn_color,
        })
        if budget.get("weeks_remaining") is not None:
            metrics.append({
                "label": "Engagement Remaining",
                "value": f'{budget["weeks_remaining"]} weeks',
                "sub": f'through {budget.get("engagement_end", "")}',
                "color": "#2d3748",
            })

    cols = len(metrics)
    cells = "".join(
        f'<div style="text-align:center;">'
        f'<div style="font-size:0.72rem;color:#718096;text-transform:uppercase;'
        f'letter-spacing:0.05em;margin-bottom:4px;">{m["label"]}</div>'
        f'<div style="font-size:1.4rem;font-weight:700;color:{m["color"]};">{m["value"]}</div>'
        f'<div style="font-size:0.75rem;color:#718096;">{m["sub"]}</div>'
        f'</div>'
        for m in metrics
    )
    return (
        f'<div style="display:grid;grid-template-columns:repeat({cols},1fr);'
        f'gap:12px;margin-top:16px;padding:16px;background:#f7fafc;'
        f'border-radius:8px;border:1px solid #e2e8f0;">'
        f'{cells}'
        f'</div>'
    )


def render_purpose_tab(purpose: dict, attendees: str, budget: Optional[dict] = None) -> str:
    """Render the full Purpose tab content (callout + card + attendees).

    If budget is provided, a budget metrics strip is rendered inside the purpose
    card after body_html.
    """
    parts = []

    # Blue callout
    parts.append(
        '    <div class="card" style="background:#f0f4ff;border-left:4px solid var(--primary);">\n'
        f'      <p style="font-size:0.9rem;color:#2a4a7f;margin:0">'
        f'<strong>Primary Outcome:</strong> {purpose["primary_outcome"]}</p>\n'
        "    </div>"
    )

    # Main purpose card
    card = ['    <div class="card">\n      <h2>Purpose of This Call</h2>']
    card.append(f'      {purpose["body_html"]}')

    # Budget strip (optional)
    if budget:
        card.append(f'      {render_budget_strip(budget)}')

    ps = purpose.get("progress_since", {})
    if ps.get("items"):
        card.append(f'\n      <h3>{ps["heading"]}</h3>\n      <ul>')
        for item in ps["items"]:
            card.append(f"        <li>{item}</li>")
        card.append("      </ul>")

    ea = purpose.get("executive_attention", {})
    if ea.get("items"):
        card.append(f'\n      <h3>{ea["heading"]}</h3>\n      <ul>')
        for item in ea["items"]:
            card.append(
                f'        <li><span class="badge {item["badge_class"]}">'
                f'{item["badge_text"]}</span> {item["text"]}</li>'
            )
        card.append("      </ul>")

    card.append(
        "\n      <div class=\"notes-area\">\n"
        '        <label>Meeting Notes</label>\n'
        '        <textarea placeholder="Capture notes during discussion..." '
        'data-key="purpose-notes"></textarea>\n'
        "      </div>\n    </div>"
    )
    parts.append("\n".join(card))

    # Attendees card
    parts.append(
        '    <div class="card">\n      <h2>Attendees</h2>\n'
        f"      <p>{escape(attendees)}</p>\n    </div>"
    )

    return "\n\n".join(parts)


def render_decisions_tab(decisions: list) -> str:
    """Render the full Decisions Needed tab content."""
    parts = []

    # Blue callout
    parts.append(
        '    <div class="card" style="background:#f0f4ff;border-left:4px solid var(--primary);">\n'
        '      <p style="font-size:0.9rem;color:#2a4a7f;margin:0">'
        "<strong>Each item below represents a specific outcome we need to leave "
        "this call with.</strong> Come prepared to decide. If a decision cannot be "
        "made today, we need a committed owner and a hard date before we close.</p>\n"
        "    </div>"
    )

    for d in decisions:
        notes_key = f'decision-{d["number"]}'
        prefix = "Action needed:" if "action" in d.get("action_needed", "").lower() else "Decision needed:"
        parts.append(
            f'    <div class="card">\n'
            f'      <h2><span class="badge {d["badge_class"]}">{d["badge_text"]}</span>'
            f' &nbsp;{d["number"]} &mdash; {d["title"]}</h2>\n'
            f'      {d["body_html"]}\n'
            f"      <p><strong>{prefix}</strong> {d['action_needed']}</p>\n"
            f'      <div class="owner">{escape(d["owner"])}</div>\n'
            f'      <div class="notes-area">\n'
            f"        <label>Notes &amp; Decision</label>\n"
            f'        <textarea placeholder="Record the decision..." '
            f'data-key="{notes_key}"></textarea>\n'
            f"      </div>\n"
            f"    </div>"
        )

    return "\n\n".join(parts)


def _render_readiness_card(section: dict, notes_key: str, placeholder: str) -> str:
    """Render a single readiness card with heading, table, and notes."""
    rows = []
    for item in section["items"]:
        rows.append(
            f"          <tr><td>{item['item']}</td>"
            f'<td><span class="badge {item["status_badge"]}">{item["status_text"]}</span></td>'
            f"<td>{escape(item['owner'])}</td>"
            f"<td>{item['due']}</td></tr>"
        )

    return (
        f'    <div class="card">\n'
        f'      <h2>{section["heading"]} '
        f'<span class="badge {section["badge_class"]}">{section["badge_text"]}</span></h2>\n'
        f'      <table class="readiness-table">\n'
        f"        <thead><tr><th>Item</th><th>Status</th><th>Owner</th><th>Due</th></tr></thead>\n"
        f"        <tbody>\n" + "\n".join(rows) + "\n"
        f"        </tbody>\n"
        f"      </table>\n"
        f'      <div class="notes-area">\n'
        f"        <label>Notes</label>\n"
        f'        <textarea placeholder="{placeholder}" '
        f'data-key="{notes_key}"></textarea>\n'
        f"      </div>\n"
        f"    </div>"
    )


def render_readiness_tab(readiness: dict, client_name: str = "Client") -> str:
    """Render the full Readiness tab content.

    client_name is used to personalise the notes placeholder for the client card
    (e.g. "Capture updates on Thrasher-owned items...").
    """
    parts = []

    parts.append(
        '    <div class="card" style="background:#f0f4ff;border-left:4px solid var(--primary);">\n'
        f'      <p style="font-size:0.9rem;color:#2a4a7f;margin:0">'
        f'<strong>{readiness["callout"]}</strong> {readiness["callout_detail"]}</p>\n'
        "    </div>"
    )

    parts.append(_render_readiness_card(
        readiness["cirrius"], "readiness-cirrius",
        "Capture updates on Cirrius-owned items..."))
    parts.append(_render_readiness_card(
        readiness["client"], "readiness-client",
        f"Capture updates on {client_name}-owned items..."))
    parts.append(_render_readiness_card(
        readiness["joint"], "readiness-joint",
        "Capture updates on joint items..."))

    return "\n\n".join(parts)


def render_action_items(items: list) -> str:
    """Render pre-populated action item divs."""
    parts = []
    for item in items:
        checked = " checked" if item.get("done") else ""
        done_cls = " done" if item.get("done") else ""
        parts.append(
            f'        <div class="action-item">\n'
            f"          <input type=\"checkbox\"{checked} />\n"
            f'          <span class="ai-text{done_cls}">{item["text"]}</span>\n'
            f'          <span class="ai-owner">{escape(item["owner"])}</span>\n'
            f'          <span class="ai-due">{item["due"]}</span>\n'
            f"        </div>"
        )
    return "\n".join(parts)


def render_risk_rows(risks: list) -> str:
    """Render risk register table body rows."""
    rows = []
    for r in risks:
        rows.append(
            f"          <tr>\n"
            f'            <td>{r["risk"]}</td>\n'
            f'            <td><span class="badge {r["status_badge"]}">'
            f'{r["status_text"]}</span></td>\n'
            f'            <td>{r["mitigation"]}</td>\n'
            f"            <td>{escape(r['owner'])}</td>\n"
            f'            <td>{r["target_date"]}</td>\n'
            f"          </tr>"
        )
    return "\n".join(rows)


# ── Word export content ─────────────────────────────────────────────────────

def render_word_body(content: dict) -> str:
    """Render the static content for the Word export HTML (tabs 1-4)."""
    meta = content["meta"]
    purpose = content["purpose"]
    p = []

    # Header
    p.append(f'<h1>{meta["project_title"]}</h1>')
    p.append(f'<p class="meta"><strong>{meta["date_display"]} &middot; '
             f'{meta["time_display"]} &middot; {meta["platform"]}</strong></p>')
    p.append(f'<p class="meta">Prepared by {escape(meta["prepared_by"])}</p>')
    p.append(f'<p class="meta">Attendees: {escape(meta["attendees"])}</p>')

    # Purpose
    p.append("<h2>1. Purpose</h2>")
    p.append(purpose["body_html"])

    ps = purpose.get("progress_since", {})
    if ps.get("items"):
        p.append(f'<h3>{ps["heading"]}</h3><ul>')
        for item in ps["items"]:
            p.append(f"  <li>{item}</li>")
        p.append("</ul>")

    ea = purpose.get("executive_attention", {})
    if ea.get("items"):
        p.append(f'<h3>{ea["heading"]}</h3><ul>')
        for item in ea["items"]:
            p.append(f'  <li><strong>[{item["badge_text"]}]</strong> {item["text"]}</li>')
        p.append("</ul>")
    p.append("${n('purpose-notes') ? `<div class=\"notes-box\">"
             "${n('purpose-notes')}</div>` : ''}")

    # Decisions
    p.append("<h2>2. Decisions Needed</h2>")
    for d in content["decisions"]:
        p.append(f'<h3>{d["number"]} &mdash; {d["title"]}</h3>')
        p.append(d["body_html"])
        prefix = "Action needed:" if "action" in d.get("action_needed", "").lower() else "Decision needed:"
        p.append(f"<p><strong>{prefix}</strong> {d['action_needed']}</p>")
        p.append(f'<p><em>Owner: {escape(d["owner"])}</em></p>')
        nk = f'decision-{d["number"]}'
        p.append("${n('" + nk + "') ? `<div class=\"notes-box\">"
                 "${n('" + nk + "')}</div>` : ''}")

    # Readiness
    p.append("<h2>3. Pre-Kickoff Readiness</h2>")
    section_keys = [
        ("cirrius", "readiness-cirrius"),
        ("client", "readiness-client"),
        ("joint", "readiness-joint"),
    ]
    for key, notes_key in section_keys:
        section = content["readiness"][key]
        p.append(f'<h3>{section["heading"]}</h3>')
        p.append("<table>\n  <thead><tr><th>Item</th><th>Status</th>"
                 "<th>Owner</th><th>Due</th></tr></thead>\n  <tbody>")
        for item in section["items"]:
            p.append(f'    <tr><td>{item["item"]}</td><td>{item["status_text"]}</td>'
                     f"<td>{escape(item['owner'])}</td><td>{item['due']}</td></tr>")
        p.append("  </tbody>\n</table>")
        p.append("${n('" + notes_key + "') ? `<div class=\"notes-box\">"
                 "${n('" + notes_key + "')}</div>` : ''}")

    # Tab 4 (Action Items) header — rows injected by JS
    return "\n".join(p)


def render_word_risks(risks: list) -> str:
    """Render the risks section for the Word export."""
    p = ["<h2>6. Risks</h2>"]
    p.append("<table>\n  <thead><tr><th>Risk</th><th>Status</th>"
             "<th>Mitigation</th><th>Owner</th><th>Target Date</th></tr></thead>\n  <tbody>")
    for r in risks:
        p.append(f'    <tr><td>{r["risk"]}</td><td>{r["status_text"]}</td>'
                 f'<td>{r["mitigation"]}</td><td>{escape(r["owner"])}</td>'
                 f'<td>{r["target_date"]}</td></tr>')
    p.append("  </tbody>\n</table>")
    p.append("${n('risks') ? `<div class=\"notes-box\">${n('risks')}</div>` : ''}")
    return "\n".join(p)


def render_word_parking() -> str:
    """Render the parking lot section for the Word export."""
    return (
        "<h2>7. Parking Lot</h2>\n"
        "${n('parking-lot') ? `<div class=\"notes-box\">"
        "${n('parking-lot')}</div>` : '<p><em>No items captured.</em></p>'}"
    )


# ── Main build ──────────────────────────────────────────────────────────────

def build(content_path: str, output_path: str, template_path: str) -> None:
    """Load content JSON, render HTML fragments, replace tokens, write output."""

    with open(content_path, "r", encoding="utf-8") as f:
        content = json.load(f)

    with open(template_path, "r", encoding="utf-8") as f:
        html = f.read()

    meta = content["meta"]
    page_title = f'{meta["export_filename"]} (OPEN IN BROWSER)'
    client_name = meta.get("client_name", "Client")
    budget = content.get("budget")  # Optional — renders budget strip if present

    # Branding: colors + logo
    branding = meta.get("branding", {})
    primary_color = branding.get("primary_color", DEFAULT_PRIMARY)
    accent_color = branding.get("secondary_color", DEFAULT_ACCENT)
    # Derive a lighter primary for the gradient (secondary_color used as accent;
    # primary_light is computed by lightening primary ~15% toward white)
    primary_light_color = branding.get("primary_light_color") or lighten(primary_color, 0.15)

    logo_b64 = load_logo_b64(branding.get("logo_path", ""))
    if logo_b64:
        logo_html = (
            f'<div style="background:white;padding:5px 10px;border-radius:4px;margin-left:24px;display:inline-flex;align-items:center;">'
            f'<img src="{logo_b64}" alt="{client_name} logo" '
            f'style="height:38px;max-width:150px;object-fit:contain;display:block;">'
            f'</div>'
        )
    else:
        logo_html = ""

    # Simple token replacements
    tokens = {
        "{{PAGE_TITLE}}": page_title,
        "{{PROJECT_TITLE}}": meta["project_title"],
        "{{SUBTITLE}}": meta["subtitle"],
        "{{DATE_DISPLAY}}": meta["date_display"],
        "{{TIME_DISPLAY}}": meta["time_display"],
        "{{PLATFORM}}": meta["platform"],
        "{{PREPARED_BY}}": meta["prepared_by"],
        # STORAGE_KEY and EXPORT_NOTES_TITLE land inside single-quoted JS string
        # literals in the template — JS-escape so an apostrophe (e.g. "Bob's")
        # cannot terminate the string and break all page JS.
        "{{STORAGE_KEY}}": js_escape(meta["storage_key"]),
        "{{EXPORT_FILENAME}}": meta["export_filename"],
        "{{EXPORT_NOTES_TITLE}}": js_escape(meta["export_notes_title"]),
        "{{RISKS_INTRO}}": content["risks"]["intro"],
        "{{CLIENT_NAME}}": client_name,
        "{{PRIMARY_COLOR}}": primary_color,
        "{{PRIMARY_LIGHT_COLOR}}": primary_light_color,
        "{{ACCENT_COLOR}}": accent_color,
        "{{LOGO_HTML}}": logo_html,
    }

    for token, value in tokens.items():
        html = html.replace(token, value)

    # Block token replacements
    html = html.replace("{{REFERENCES_BLOCK}}", render_references(meta["references"]))
    html = html.replace("{{PURPOSE_TAB_CONTENT}}", render_purpose_tab(content["purpose"], meta["attendees"], budget))
    html = html.replace("{{DECISIONS_TAB_CONTENT}}", render_decisions_tab(content["decisions"]))
    html = html.replace("{{READINESS_TAB_CONTENT}}", render_readiness_tab(content["readiness"], client_name))
    html = html.replace("{{ACTION_ITEMS_CONTENT}}", render_action_items(content["action_items"]))
    html = html.replace("{{RISKS_ROWS}}", render_risk_rows(content["risks"]["items"]))

    # Word export blocks
    html = html.replace("{{WORD_EXPORT_BODY}}", render_word_body(content))
    html = html.replace("{{WORD_EXPORT_RISKS}}", render_word_risks(content["risks"]["items"]))
    html = html.replace("{{WORD_EXPORT_PARKING}}", render_word_parking())

    # Validate no unreplaced tokens remain
    remaining = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if remaining:
        print(f"WARNING: Unreplaced tokens: {remaining}", file=sys.stderr)

    # Write output
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    # Strip macOS quarantine attribute
    try:
        subprocess.run(["xattr", "-d", "com.apple.quarantine", output_path],
                       capture_output=True)
    except FileNotFoundError:
        pass

    print(f"Built: {output_path}")


def main():
    p = argparse.ArgumentParser(description="Build a Pre-Read HTML page from JSON content.")
    p.add_argument("content", help="Path to the content JSON file")
    p.add_argument("output", help="Path for the output HTML file")
    p.add_argument("--template", default=DEFAULT_TEMPLATE, help="Path to the HTML template")
    args = p.parse_args()
    build(args.content, args.output, args.template)


if __name__ == "__main__":
    main()
