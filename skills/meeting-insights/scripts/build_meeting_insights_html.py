#!/usr/bin/env python3
"""Build a self-contained Meeting Insights HTML page from content JSON.

Usage:
    python3 build_meeting_insights_html.py content.json output.html [--engagement-key gdi]
"""

import argparse
import base64
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PAGES_PUBLISHER_DIR = os.path.normpath(
    os.path.join(SCRIPT_DIR, "..", "..", "pages-publisher")
)


def load_engagement_config(engagement_key: str = "", config_file: str = "") -> dict:
    """Load engagement config from explicit path or pages-publisher reference."""
    if config_file and os.path.isfile(config_file):
        with open(config_file, encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError as e:
                print(f"ERROR: Invalid JSON in {config_file}: {e}", file=sys.stderr)
                sys.exit(1)
    if engagement_key:
        path = os.path.join(
            PAGES_PUBLISHER_DIR, "references", "engagements", f"{engagement_key}.json"
        )
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError as e:
                    print(f"ERROR: Invalid JSON in {path}: {e}", file=sys.stderr)
                    sys.exit(1)
    return {}


def logo_data_uri(logo_path: str) -> str:
    if not logo_path or not os.path.isfile(logo_path):
        return ""
    ext = os.path.splitext(logo_path)[1].lower().lstrip(".")
    mime = {
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "gif": "image/gif",
        "svg": "image/svg+xml",
        "webp": "image/webp",
    }.get(ext, "image/png")
    with open(logo_path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def lighten_hex(hex_color: str, amount: float = 0.15) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (
        f"#{int(r + (255 - r) * amount):02x}"
        f"{int(g + (255 - g) * amount):02x}"
        f"{int(b + (255 - b) * amount):02x}"
    )


def esc(s) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


RAIDD_COLORS = {
    "Risk":       "#c0392b",
    "Assumption": "#2980b9",
    "Issue":      "#e67e22",
    "Decision":   "#27ae60",
    "Dependency": "#8e44ad",
}


def build_html(content: dict, config: dict) -> str:
    primary       = config.get("primary_color", "#1a365d")
    secondary     = config.get("secondary_color", "#c9a84c")
    primary_light = lighten_hex(primary, 0.15)
    logo_uri      = logo_data_uri(config.get("logo_path", ""))

    meeting_name  = esc(content.get("meeting_name", "Meeting Insights"))
    subheading    = esc(content.get("subheading", ""))
    datetime_str  = esc(content.get("datetime", ""))
    attendees     = esc(content.get("attendees", ""))
    summary       = esc(content.get("summary", ""))

    # ── Logo pill (white box, matching pre-read/index style) ────────────────
    logo_html = (
        f'<div style="background:white;padding:5px 12px;border-radius:4px;'
        f'margin-left:24px;display:inline-flex;align-items:center;">'
        f'<img src="{logo_uri}" '
        f'style="height:42px;max-width:160px;object-fit:contain;display:block;">'
        f'</div>'
    ) if logo_uri else ""

    # ── Header subtitle ─────────────────────────────────────────────────────
    sub_parts = [p for p in [subheading, datetime_str] if p]
    subtitle_html = (
        f'<div class="subtitle">{" &middot; ".join(sub_parts)}</div>'
        if sub_parts else ""
    )

    # ── Decisions ───────────────────────────────────────────────────────────
    decisions_html = ""
    for d in content.get("decisions", []):
        decisions_html += (
            f'<div class="card">'
            f'<div class="card-title">{esc(d.get("title",""))}</div>'
            f'<div class="card-body">{esc(d.get("body",""))}</div>'
            f'<div class="card-owner">Owner: {esc(d.get("owner",""))}</div>'
            f'</div>'
        )

    # ── Action items ────────────────────────────────────────────────────────
    ai_rows = "".join(
        f'<tr>'
        f'<td class="num">{esc(item.get("num",""))}</td>'
        f'<td>{esc(item.get("desc",""))}</td>'
        f'<td>{esc(item.get("owner",""))}</td>'
        f'<td>{esc(item.get("due",""))}</td>'
        f'</tr>'
        for item in content.get("action_items", [])
    )

    # ── RAIDD ───────────────────────────────────────────────────────────────
    raidd_rows = ""
    for item in content.get("raidd", []):
        rtype = item.get("type", "")
        color = RAIDD_COLORS.get(rtype, "#888888")
        raidd_rows += (
            f'<tr>'
            f'<td><span class="badge" style="background:{color}">{esc(rtype.upper())}</span></td>'
            f'<td>{esc(item.get("desc",""))}</td>'
            f'<td>{esc(item.get("owner",""))}</td>'
            f'<td>{esc(item.get("date",""))}</td>'
            f'</tr>'
        )

    # ── Open questions ──────────────────────────────────────────────────────
    questions_html = "".join(
        f'<li>{esc(q)}</li>' for q in content.get("open_questions", [])
    )

    # ── Next meeting ────────────────────────────────────────────────────────
    next_html = ""
    if content.get("next_datetime") or content.get("next_focus"):
        next_html = (
            '<section><h2>Next Meeting</h2>'
            + (f'<p>{esc(content["next_datetime"])}</p>' if content.get("next_datetime") else "")
            + (f'<p style="margin-top:0.4rem;font-size:0.9rem;color:#555">'
               f'{esc(content["next_focus"])}</p>' if content.get("next_focus") else "")
            + '</section>'
        )

    # ── Footer links ────────────────────────────────────────────────────────
    footer_links = []
    if content.get("recording_url"):
        footer_links.append(
            f'<a href="{esc(content["recording_url"])}" target="_blank">Recording</a>'
        )
    if content.get("transcript_url"):
        footer_links.append(
            f'<a href="{esc(content["transcript_url"])}" target="_blank">Transcript</a>'
        )
    footer_links_html = (
        " &ensp;&middot;&ensp; ".join(footer_links) if footer_links else ""
    )

    # ── Sections (only render if content exists) ────────────────────────────
    def section(title, inner):
        return f'<section><h2>{title}</h2>{inner}</section>' if inner else ""

    decisions_section = section("Decisions", decisions_html)
    ai_section = section(
        "Action Items",
        f'<table><thead><tr><th>#</th><th>Action</th><th>Owner</th><th>Due</th></tr></thead>'
        f'<tbody>{ai_rows}</tbody></table>'
    ) if ai_rows else ""
    raidd_section = section(
        "RAIDD Log",
        f'<table><thead><tr><th>Type</th><th>Description</th><th>Owner</th><th>Date</th></tr></thead>'
        f'<tbody>{raidd_rows}</tbody></table>'
    ) if raidd_rows else ""
    questions_section = section("Open Questions", f'<ul>{questions_html}</ul>') if questions_html else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{meeting_name} — Meeting Insights</title>
<style>
  :root {{ --primary: {primary}; --secondary: {secondary}; --primary-light: {primary_light}; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #1a1a2e; background: #f4f6f9; line-height: 1.5; }}
  header {{
    background: linear-gradient(135deg, var(--primary), var(--primary-light));
    color: white;
    padding: 24px 40px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  header h1 {{ font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em; }}
  header .subtitle {{ opacity: 0.85; font-size: 0.9rem; margin-top: 4px; }}
  main {{ max-width: 860px; margin: 2rem auto; padding: 0 1.5rem 3rem; }}
  .meta-block {{
    background: white;
    border-radius: 6px;
    padding: 1rem 1.25rem;
    margin-bottom: 1.75rem;
    border-left: 4px solid var(--secondary);
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  }}
  .meta-line {{ font-size: 0.85rem; color: #666; margin-bottom: 0.5rem; }}
  .summary-text {{ font-size: 0.97rem; color: #2c2c2c; }}
  section {{ margin-bottom: 2rem; }}
  h2 {{
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: var(--secondary);
    border-bottom: 2px solid var(--secondary);
    padding-bottom: 0.4rem;
    margin-bottom: 0.9rem;
  }}
  .card {{
    background: white;
    border-radius: 6px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    border-left: 3px solid var(--primary);
  }}
  .card-title {{ font-weight: 600; font-size: 0.95rem; margin-bottom: 0.35rem; color: var(--primary); }}
  .card-body {{ font-size: 0.9rem; color: #333; margin-bottom: 0.4rem; }}
  .card-owner {{ font-size: 0.8rem; color: #888; }}
  table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 6px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
  th {{ background: var(--primary); color: white; padding: 0.6rem 0.75rem; font-size: 0.78rem; font-weight: 600; text-align: left; letter-spacing: 0.4px; }}
  td {{ padding: 0.65rem 0.75rem; font-size: 0.88rem; border-bottom: 1px solid #eee; vertical-align: top; }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: #f8f9fa; }}
  td.num {{ width: 36px; color: #aaa; text-align: center; font-size: 0.82rem; }}
  .badge {{
    display: inline-block;
    color: white;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 3px;
    letter-spacing: 0.5px;
    white-space: nowrap;
  }}
  ul {{ padding-left: 1.4rem; }}
  li {{ font-size: 0.9rem; padding: 0.3rem 0; color: #333; }}
  footer {{
    text-align: center;
    padding: 2rem;
    color: #adb5bd;
    font-size: 0.78rem;
    border-top: 1px solid #e2e6ea;
    margin-top: 1rem;
  }}
  footer a {{ color: #adb5bd; text-decoration: none; font-size: inherit; font-weight: inherit; }}
  footer a:hover {{ color: var(--secondary); }}
</style>
</head>
<body>
  <header>
    <div>
      <h1>{meeting_name}</h1>
      {subtitle_html}
    </div>
    {logo_html}
  </header>
  <main>
    <div class="meta-block">
      {"<p class='meta-line'><strong>Attendees:</strong> " + attendees + "</p>" if attendees else ""}
      <p class="summary-text">{summary}</p>
    </div>
    {decisions_section}
    {ai_section}
    {raidd_section}
    {questions_section}
    {next_html}
  </main>
  <footer>
    <a href="https://cirriussolutions.com/" target="_blank" rel="noopener">Cirrius Solutions</a>
    &copy; 2026 &mdash; Meeting Insights
    {"&ensp;&middot;&ensp;" + footer_links_html if footer_links_html else ""}
  </footer>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(
        description="Build Meeting Insights HTML from content JSON"
    )
    parser.add_argument("content_json", help="Path to content JSON file")
    parser.add_argument("output_html", help="Path for output HTML file")
    parser.add_argument(
        "--engagement-key", default="",
        help="Engagement key for branding (e.g. gdi, thrasher)"
    )
    parser.add_argument(
        "--config-file", default="",
        help="Direct path to engagement config JSON (overrides --engagement-key)"
    )
    args = parser.parse_args()

    with open(args.content_json, encoding="utf-8") as f:
        content = json.load(f)

    config = load_engagement_config(
        engagement_key=args.engagement_key,
        config_file=args.config_file,
    ) if (args.engagement_key or args.config_file) else {}
    html = build_html(content, config)

    with open(args.output_html, "w", encoding="utf-8") as f:
        f.write(html)

    print(json.dumps({"success": True, "output": args.output_html}))
    sys.exit(0)


if __name__ == "__main__":
    main()
