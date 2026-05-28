#!/usr/bin/env python3
"""Publish a self-contained HTML file to GitHub Pages.

Copies the file into a local clone of the external-artifacts repo,
commits, pushes, and prints a JSON result with the public URL.

Usage:
    python3 publish_to_pages.py \
        --html-file /path/to/report.html \
        --engagement-key gdi \
        --output-name "GDI + Cirrius - Weekly Status Report - 2026.04.10"
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import traceback
import uuid

REPO_REMOTE = "git@github.com:CirriusSolutions/external-artifacts.git"
PAGES_BASE_URL = "https://cirriussolutions.github.io/external-artifacts"
DEFAULT_REPO_PATH = os.path.expanduser("~/external-artifacts")

INTERNAL_REPO_REMOTE = "git@github.com:CirriusSolutions/internal-artifacts.git"
INTERNAL_PAGES_BASE_URL = "https://cirriussolutions.github.io/internal-artifacts"
INTERNAL_REPO_PATH = os.path.expanduser("~/internal-artifacts")


def slugify_base(name: str, max_length: int = 80) -> str:
    """Convert a human-readable name to a URL-friendly base slug (no UUID suffix)."""
    slug = name.lower()
    slug = re.sub(r"\(download\s*\+\s*open\s+in\s+browser\)", "", slug)
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    if len(slug) > max_length:
        slug = slug[:max_length].rstrip("-")
    return slug


def slugify(name: str, max_length: int = 80) -> str:
    """Convert a human-readable name to a URL-friendly slug with UUID suffix."""
    base = slugify_base(name, max_length)
    suffix = uuid.uuid4().hex[:8]
    return f"{base}-{suffix}"


def strip_download_hint(html_content: str) -> str:
    """Remove '(DOWNLOAD + OPEN IN BROWSER)' from <title> tags."""
    return re.sub(
        r"(<title>)(.*?)\(DOWNLOAD\s*\+\s*OPEN\s+IN\s+BROWSER\)(.*?)(</title>)",
        r"\1\2\3\4",
        html_content,
        flags=re.IGNORECASE,
    )


def inject_favicon(html_content: str, favicon_uri: str) -> str:
    """Inject a favicon <link> tag into <head> if one isn't already present."""
    if not favicon_uri or '<link rel="icon"' in html_content:
        return html_content
    tag = f'<link rel="icon" type="image/png" href="{favicon_uri}">'
    return html_content.replace("</head>", f"{tag}\n</head>", 1)


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENGAGEMENTS_DIR = os.path.join(SCRIPT_DIR, "..", "references", "engagements")

MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]


def load_engagement_config(engagement_key: str) -> dict:
    """Load per-engagement config JSON if it exists, else return empty dict."""
    config_path = os.path.join(ENGAGEMENTS_DIR, f"{engagement_key}.json")
    if os.path.isfile(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError as e:
                print(f"ERROR: Invalid JSON in {config_path}: {e}", file=sys.stderr)
                sys.exit(1)
    return {}


def logo_to_data_uri(logo_path: str) -> str:
    """Base64-encode a logo and return a data URI with the correct MIME type."""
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
        data = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{data}"


def lighten_hex(hex_color: str, amount: float = 0.15) -> str:
    """Blend a hex color toward white by `amount` (0–1)."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r2 = int(r + (255 - r) * amount)
    g2 = int(g + (255 - g) * amount)
    b2 = int(b + (255 - b) * amount)
    return f"#{r2:02x}{g2:02x}{b2:02x}"


def format_date_long(date_str: str) -> str:
    """Convert YYYY-MM-DD to 'Month D, YYYY' (e.g. 'April 14, 2026').

    Returns empty string for missing, empty, or zero-value dates.
    """
    if not date_str or date_str <= "0000":
        return ""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", date_str)
    if not m:
        return date_str
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if mo < 1 or mo > 12:
        return ""
    return f"{MONTH_NAMES[mo]} {d}, {y}"


def load_manifest(engagement_dir: str) -> dict:
    """Load the manifest.json for an engagement directory, or return empty dict."""
    manifest_path = os.path.join(engagement_dir, "manifest.json")
    if os.path.isfile(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError as e:
                print(f"ERROR: Invalid JSON in {manifest_path}: {e}", file=sys.stderr)
                sys.exit(1)
    return {}


def save_manifest(engagement_dir: str, manifest: dict) -> str:
    """Write manifest.json to the engagement directory. Returns the file path."""
    manifest_path = os.path.join(engagement_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return manifest_path


def determine_section(output_name: str, sections: list) -> str:
    """Match an output name against section patterns and return the section label.

    Checks both the raw name and a slugified form so that patterns like
    'pre-read' match output names containing 'Pre Read' (spaces).
    """
    lower = output_name.lower()
    slugified = re.sub(r"[^a-z0-9]+", "-", lower).strip("-")
    for sec in sections:
        if sec["pattern"] in lower or sec["pattern"] in slugified:
            return sec["label"]
    return "Other"


def clean_item_label(raw_label: str) -> str:
    """Strip trailing date portions from a display-name so the label is date-free."""
    cleaned = re.sub(
        r"\s*[—–-]\s*(?:January|February|March|April|May|June|July|August"
        r"|September|October|November|December)\s+\d{1,2},?\s+\d{4}\s*$",
        "", raw_label
    )
    cleaned = re.sub(r"\s*[—–-]\s*\d{4}[.\-]\d{2}[.\-]\d{2}\s*$", "", cleaned)
    return cleaned.strip()


def extract_file_metadata(filename: str, engagement_key: str, sections: list) -> dict:
    """Parse a filename into date, section, and display label."""
    base = filename.replace(".html", "")
    # Strip UUID suffix
    base = re.sub(r"-[0-9a-f]{8}$", "", base)
    # Extract date
    date_match = re.search(r"(\d{4}-\d{2}-\d{2})", base)
    date_sort = date_match.group(1) if date_match else "0000-00-00"
    date_display = format_date_long(date_sort) if date_match else ""
    # Strip date from base
    base_no_date = re.sub(r"-?\d{4}-\d{2}-\d{2}", "", base).strip("-")

    # Determine section
    matched_section = None
    section_pattern = ""
    section_strip = []
    for sec in sections:
        if sec["pattern"] in base_no_date.lower():
            matched_section = sec["label"]
            section_pattern = sec["pattern"]
            section_strip = [t.lower() for t in sec.get("strip_terms", [])]
            break

    # Build label: strip engagement key prefix, section pattern, strip_terms
    label_parts = base_no_date.lower()
    label_parts = re.sub(rf"^{re.escape(engagement_key)}-", "", label_parts)
    label_parts = label_parts.replace(section_pattern, "")
    for term in section_strip:
        label_parts = re.sub(rf"\b{re.escape(term)}\b", "", label_parts)
    label_parts = re.sub(r"-{2,}", "-", label_parts).strip("-")
    label = label_parts.replace("-", " ").strip().title() or "Report"

    # Append date to label
    if date_display:
        label = f"{label} &middot; {date_display}"

    return {
        "filename": filename,
        "date_sort": date_sort,
        "label": label,
        "section": matched_section or "Other",
    }


def generate_index(engagement_dir: str, engagement_key: str, display_name: str, config: dict = None) -> str:
    """Generate a branded index.html listing deliverables grouped by section."""
    if config is None:
        config = {}

    primary = config.get("primary_color", "#1a1a2e")
    secondary = config.get("secondary_color", "#c9a84c")
    primary_light = lighten_hex(primary, 0.15)
    project_subtitle = config.get("project_subtitle", "")
    logo_path = config.get("logo_path", "")
    sections_cfg = config.get("sections", [])
    eff_display = config.get("display_name", display_name)

    logo_uri = logo_to_data_uri(logo_path) if logo_path else ""
    favicon_path = config.get("favicon_path", logo_path)
    favicon_uri = logo_to_data_uri(favicon_path) if favicon_path else ""

    # Load manifest for explicit metadata; fall back to filename parsing
    manifest = load_manifest(engagement_dir)

    # Collect and classify files
    all_files = []
    for f in os.listdir(engagement_dir):
        if f == "index.html" or not f.endswith(".html"):
            continue
        if f in manifest:
            entry = manifest[f]
            ds = entry.get("date_sort", "")
            date_display = format_date_long(ds) if ds and ds > "0000" else ""
            label = entry["label"]
            if date_display:
                label = f"{label} &middot; {date_display}"
            all_files.append({
                "filename": f,
                "date_sort": entry.get("date_sort", "0000-00-00"),
                "label": label,
                "section": entry.get("section", "Other"),
            })
        else:
            all_files.append(extract_file_metadata(f, engagement_key, sections_cfg))

    # Sort newest first within each section
    all_files.sort(key=lambda x: x["date_sort"], reverse=True)

    # Group by section — preserve section order from config, then "Other"
    section_order = [s["label"] for s in sections_cfg] + ["Other"]
    grouped: dict[str, list] = {s: [] for s in section_order}
    for entry in all_files:
        sec = entry["section"]
        if sec not in grouped:
            grouped[sec] = []
        grouped[sec].append(entry)

    # Build section HTML blocks
    section_html = ""
    for sec_label in section_order:
        entries = grouped.get(sec_label, [])
        if not entries:
            continue
        rows = ""
        for entry in entries:
            rows += (
                f'        <tr>\n'
                f'          <td><a href="{entry["filename"]}">{entry["label"]}</a></td>\n'
                f'        </tr>\n'
            )
        section_html += f"""
    <section>
      <h2>{sec_label}</h2>
      <table>
{rows}      </table>
    </section>"""

    # Header: title left, logo pill right (matches pre-read style)
    subtitle_html = f'<div class="subtitle">{project_subtitle}</div>' if project_subtitle else ""
    if logo_uri:
        logo_pill = (
            f'<div style="background:white;padding:5px 12px;border-radius:4px;'
            f'margin-left:24px;display:inline-flex;align-items:center;">'
            f'<img src="{logo_uri}" alt="{eff_display}" '
            f'style="height:42px;max-width:160px;object-fit:contain;display:block;">'
            f'</div>'
        )
    else:
        logo_pill = ""
    header_content = (
        f'<div><h1>{eff_display}</h1>{subtitle_html}</div>'
        f'{logo_pill}'
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{eff_display} — Engagement Deliverables</title>
{f'<link rel="icon" type="image/png" href="{favicon_uri}">' if favicon_uri else ""}
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #1a1a2e; background: #f4f6f9; }}
  header {{
    background: linear-gradient(135deg, {primary}, {primary_light});
    color: white;
    padding: 24px 40px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  header h1 {{ font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em; margin: 0; }}
  header .subtitle {{ opacity: 0.85; font-size: 0.9rem; margin-top: 4px; }}
  main {{ max-width: 760px; margin: 2.5rem auto; padding: 0 1.5rem 3rem; }}
  section {{ margin-bottom: 2.5rem; }}
  h2 {{
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: {secondary};
    border-bottom: 2px solid {secondary};
    padding-bottom: 0.4rem;
    margin-bottom: 0.75rem;
  }}
  table {{ width: 100%; border-collapse: collapse; }}
  tr {{ border-bottom: 1px solid #e2e6ea; }}
  tr:last-child {{ border-bottom: none; }}
  tr:hover {{ background: #eef1f5; }}
  td {{ padding: 0.7rem 0.5rem; }}
  a {{ color: {primary}; text-decoration: none; font-weight: 500; font-size: 0.95rem; }}
  a:hover {{ color: {secondary}; }}
  footer {{ text-align: center; padding: 2rem; color: #adb5bd; font-size: 0.78rem; border-top: 1px solid #e2e6ea; margin-top: 1rem; }}
  footer a {{ color: #adb5bd; text-decoration: none; font-size: inherit; font-weight: inherit; }}
  footer a:hover {{ color: {secondary}; }}
</style>
</head>
<body>
  <header>
    {header_content}
  </header>
  <main>
{section_html}
  </main>
  <footer><a href="https://cirriussolutions.com/" target="_blank" rel="noopener">Cirrius Solutions</a> &copy; 2026 &mdash; Engagement Deliverables</footer>
</body>
</html>"""

    index_path = os.path.join(engagement_dir, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)
    return index_path


def git_run(args: list[str], cwd: str) -> subprocess.CompletedProcess:
    """Run a git command in the given directory."""
    return subprocess.run(
        ["git"] + args,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=60,
    )


def ensure_repo(repo_path: str, repo_remote: str = REPO_REMOTE) -> None:
    """Clone the repo if it doesn't exist, otherwise pull latest."""
    if not os.path.isdir(os.path.join(repo_path, ".git")):
        subprocess.run(
            ["git", "clone", repo_remote, repo_path],
            capture_output=True,
            text=True,
            timeout=120,
            check=True,
        )
    else:
        # Use --rebase so a local commit (e.g. from a previously failed push)
        # gets replayed on top of any remote changes rather than aborting.
        result = git_run(["pull", "--rebase", "origin", "main"], cwd=repo_path)
        if result.returncode != 0:
            raise RuntimeError(
                f"git pull --rebase failed in {repo_path}: "
                f"{result.stderr.strip() or result.stdout.strip()}"
            )


def publish(html_file: str, engagement_key: str, output_name: str, repo_path: str, display_name: str = "", item_label: str = "", internal: bool = False) -> dict:
    """Publish an HTML file and return the result dict.

    Args:
        item_label: Explicit label for this artifact in the engagement index.
                    If provided, used as-is (no derivation). Recommended for
                    all calling skills to guarantee clean, predictable labels.
    """
    if not os.path.isfile(html_file):
        return {"success": False, "error": f"HTML file not found: {html_file}"}

    # Resolve repo settings based on internal flag
    if internal:
        effective_remote = INTERNAL_REPO_REMOTE
        effective_base_url = INTERNAL_PAGES_BASE_URL
        if repo_path == DEFAULT_REPO_PATH:
            repo_path = INTERNAL_REPO_PATH
    else:
        effective_remote = REPO_REMOTE
        effective_base_url = PAGES_BASE_URL

    # Ensure repo is ready
    ensure_repo(repo_path, repo_remote=effective_remote)

    # Generate slug and paths
    base_slug = slugify_base(output_name)
    slug = slugify(output_name)
    filename = f"{slug}.html"
    rel_path = os.path.join(engagement_key, filename)
    dest_dir = os.path.join(repo_path, engagement_key)
    dest_file = os.path.join(dest_dir, filename)

    # Create engagement directory
    os.makedirs(dest_dir, exist_ok=True)

    # Remove previous versions of this deliverable (same base name, different UUID suffix)
    stale_pattern = re.compile(rf"^{re.escape(base_slug)}-[0-9a-f]{{8}}\.html$")
    if os.path.isdir(dest_dir):
        for existing in os.listdir(dest_dir):
            if stale_pattern.match(existing) and existing != filename:
                stale_rel = os.path.join(engagement_key, existing)
                git_run(["rm", "--force", stale_rel], cwd=repo_path)

    # Load engagement config (branding + sections) — needed before HTML write for favicon
    eng_config = load_engagement_config(engagement_key)

    # Copy and clean the HTML
    with open(html_file, "r", encoding="utf-8") as f:
        content = f.read()
    content = strip_download_hint(content)
    favicon_path = eng_config.get("favicon_path", eng_config.get("logo_path", ""))
    content = inject_favicon(content, logo_to_data_uri(favicon_path) if favicon_path else "")
    with open(dest_file, "w", encoding="utf-8") as f:
        f.write(content)
    if not display_name:
        display_name = eng_config.get("display_name", engagement_key.replace("-", " ").title())

    # --- Manifest: record explicit metadata for this file ---
    sections_cfg = eng_config.get("sections", [])
    item_section = determine_section(output_name, sections_cfg)

    # Resolve item label: explicit > display_name > output_name fallback
    if not item_label:
        if display_name and display_name != eng_config.get("display_name", ""):
            item_label = clean_item_label(display_name)
        else:
            # Fallback: derive from slugified output_name
            raw = re.sub(rf"^{re.escape(engagement_key)}-", "",
                         slugify_base(output_name))
            raw = re.sub(r"-?\d{4}-\d{2}-\d{2}", "", raw).strip("-")
            # Strip section pattern so label doesn't repeat the section heading
            for sec in sections_cfg:
                raw = raw.replace(sec["pattern"], "").strip("-")
                for term in sec.get("strip_terms", []):
                    raw = re.sub(rf"\b{re.escape(term.lower())}\b", "",
                                 raw).strip("-")
            raw = re.sub(r"-{2,}", "-", raw).strip("-")
            item_label = raw.replace("-", " ").strip().title() or "Report"

    # Extract date — handle both YYYY-MM-DD and YYYY.MM.DD formats
    date_match = re.search(r"(\d{4})[-.](\d{2})[-.](\d{2})", output_name)
    item_date = f"{date_match.group(1)}-{date_match.group(2)}-{date_match.group(3)}" if date_match else ""

    manifest = load_manifest(dest_dir)
    # Prune entries for files that no longer exist on disk
    manifest = {k: v for k, v in manifest.items()
                if os.path.isfile(os.path.join(dest_dir, k))}
    manifest[filename] = {
        "label": item_label,
        "section": item_section,
        "date_sort": item_date,
    }
    manifest_path = save_manifest(dest_dir, manifest)
    manifest_rel = os.path.join(engagement_key, "manifest.json")

    # Generate index page
    generate_index(dest_dir, engagement_key, display_name, config=eng_config)
    index_rel_path = os.path.join(engagement_key, "index.html")

    # Git add, commit, push
    git_run(["add", rel_path, index_rel_path, manifest_rel], cwd=repo_path)

    result = git_run(
        ["commit", "-m", f"Publish: {rel_path}"],
        cwd=repo_path,
    )
    if result.returncode != 0:
        return {"success": False, "error": f"Git commit failed: {result.stderr.strip()}"}

    result = git_run(["push", "origin", "main"], cwd=repo_path)
    if result.returncode != 0:
        return {"success": False, "error": f"Git push failed: {result.stderr.strip()}"}

    url = f"{effective_base_url}/{engagement_key}/{filename}"
    index_url = f"{effective_base_url}/{engagement_key}/"
    return {"success": True, "url": url, "index_url": index_url, "path": rel_path}


def regenerate_index(engagement_key: str, repo_path: str, internal: bool = False) -> dict:
    """Pull the repo and regenerate the index page for an engagement without publishing a new artifact."""
    effective_remote = INTERNAL_REPO_REMOTE if internal else REPO_REMOTE
    effective_base_url = INTERNAL_PAGES_BASE_URL if internal else PAGES_BASE_URL
    if internal and repo_path == DEFAULT_REPO_PATH:
        repo_path = INTERNAL_REPO_PATH

    ensure_repo(repo_path, repo_remote=effective_remote)

    dest_dir = os.path.join(repo_path, engagement_key)
    if not os.path.isdir(dest_dir):
        return {"success": False, "error": f"Engagement directory not found: {dest_dir}"}

    eng_config = load_engagement_config(engagement_key)
    display_name = eng_config.get("display_name", engagement_key.replace("-", " ").title())
    generate_index(dest_dir, engagement_key, display_name, config=eng_config)

    index_rel = os.path.join(engagement_key, "index.html")
    git_run(["add", index_rel], cwd=repo_path)
    result = git_run(["commit", "-m", f"Regenerate index: {engagement_key}"], cwd=repo_path)
    if result.returncode != 0:
        return {"success": False, "error": f"Git commit failed: {result.stderr.strip()}"}

    result = git_run(["push", "origin", "main"], cwd=repo_path)
    if result.returncode != 0:
        return {"success": False, "error": f"Git push failed: {result.stderr.strip()}"}

    index_url = f"{effective_base_url}/{engagement_key}/"
    return {"success": True, "index_url": index_url}


def main():
    parser = argparse.ArgumentParser(description="Publish HTML to GitHub Pages")
    parser.add_argument("--html-file", help="Path to the HTML file")
    parser.add_argument("--engagement-key", required=True, help="Engagement slug (e.g., gdi)")
    parser.add_argument("--output-name", help="Human-readable name for the file")
    parser.add_argument("--display-name", default="", help="Human-friendly engagement name for index page")
    parser.add_argument("--item-label", default="", help="Explicit label for this artifact in the engagement index (recommended)")
    parser.add_argument("--repo-path", default=DEFAULT_REPO_PATH, help="Path to local repo clone")
    parser.add_argument("--internal", action="store_true", help="Publish to internal-artifacts repo instead of external-artifacts")
    parser.add_argument("--regenerate-index-only", action="store_true", help="Regenerate the engagement index without publishing a new artifact")
    args = parser.parse_args()

    try:
        if args.regenerate_index_only:
            result = regenerate_index(
                engagement_key=args.engagement_key,
                repo_path=os.path.expanduser(args.repo_path),
                internal=args.internal,
            )
        else:
            if not args.html_file or not args.output_name:
                parser.error("--html-file and --output-name are required unless --regenerate-index-only is set")
            result = publish(
                html_file=args.html_file,
                engagement_key=args.engagement_key,
                output_name=args.output_name,
                repo_path=os.path.expanduser(args.repo_path),
                display_name=args.display_name,
                item_label=args.item_label,
                internal=args.internal,
            )
    except Exception as e:
        traceback.print_exc()
        result = {"success": False, "error": str(e)}

    print(json.dumps(result))
    sys.exit(0)


if __name__ == "__main__":
    main()
