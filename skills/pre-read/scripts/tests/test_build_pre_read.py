"""Tests for build_pre_read.py (pre-read skill).

Regression coverage for the apostrophe bug: token values injected into JS
string literals in the template (STORAGE_KEY, EXPORT_NOTES_TITLE) must be
JS-escaped, or a value like "Bob's" terminates the string and throws a
SyntaxError that kills all page JS. HTML-context tokens must NOT be escaped,
since apostrophes are valid there.
"""
import os
import re
import shutil
import subprocess

import pytest


# ── Fixtures / helpers ────────────────────────────────────────────────────────

def _minimal_content():
    """A complete content dict the builder accepts, with apostrophes in the
    JS-context fields (storage_key, export_notes_title) and an HTML-context
    field (project_title)."""
    return {
        "meta": {
            "project_title": "Bob's Heating: SteerCo",
            "subtitle": "Bob's Heating &amp; Cooling",
            "client_name": "Bob's",
            "engagement_type": "delivery_project",
            "date_display": "June 12, 2026",
            "time_display": "2:00 PM ET",
            "platform": "Microsoft Teams",
            "prepared_by": "Nick Stump, Cirrius Solutions",
            "attendees": "Jane Doe, John Smith",
            "references": ["Bob's + Cirrius Pre-Read"],
            "storage_key": "bob's-steerco-2026-06-12",
            "export_filename": "Bob's + Cirrius - SteerCo Pre Read",
            "export_notes_title": "Bob's Heating SteerCo Notes - June 12, 2026",
        },
        "purpose": {
            "primary_outcome": "Leave with executive alignment.",
            "body_html": "<p>First SteerCo for Bob's Heating.</p>",
            "progress_since": {"heading": "Progress", "items": ["<strong>Delivered</strong>"]},
            "executive_attention": {
                "heading": "Attention",
                "items": [{"badge_class": "badge-red", "badge_text": "Needed", "text": "Decide authority"}],
            },
        },
        "decisions": [
            {
                "number": "2.1",
                "title": "Governance",
                "badge_class": "badge-red",
                "badge_text": "Needed",
                "body_html": "<p>Four decision makers.</p>",
                "action_needed": "Establish final authority.",
                "owner": "Brian Perry",
            }
        ],
        "readiness": {
            "callout": "Executive view of readiness.",
            "callout_detail": "Cirrius items on track.",
            "cirrius": {
                "heading": "Cirrius-Owned", "badge_class": "badge-green", "badge_text": "On Track",
                "items": [{"item": "Discovery", "status_badge": "badge-green", "status_text": "Delivered", "owner": "Consultant", "due": "06/10"}],
            },
            "client": {
                "heading": "Bob's-Owned", "badge_class": "badge-yellow", "badge_text": "Action Needed",
                "items": [{"item": "Travel estimate", "status_badge": "badge-yellow", "status_text": "Pending", "owner": "Brian", "due": "Today"}],
            },
            "joint": {
                "heading": "Joint", "badge_class": "badge-blue", "badge_text": "Due Soon",
                "items": [{"item": "Alignment call", "status_badge": "badge-green", "status_text": "Scheduled", "owner": "Team", "due": "Jun 9"}],
            },
        },
        "risks": {
            "intro": "Active risks for Bob's Heating.",
            "items": [{"risk": "No single authority", "status_badge": "badge-monitoring", "status_text": "MONITORING", "mitigation": "Confirm sponsor", "owner": "Consultant", "target_date": "Jun 12"}],
        },
        "action_items": [{"text": "Establish authority", "owner": "Brian", "due": "Today", "done": False}],
    }


def _extract_script(html):
    """Concatenate every <script> block's body, separated by statement breaks."""
    blocks = re.findall(r"<script[^>]*>(.*?)</script>", html, re.DOTALL)
    return "\n;\n".join(blocks)


def _build_html(tmp_path, content):
    import json
    from build_pre_read import build, DEFAULT_TEMPLATE

    content_path = tmp_path / "content.json"
    out_path = tmp_path / "out.html"
    content_path.write_text(json.dumps(content), encoding="utf-8")
    build(str(content_path), str(out_path), DEFAULT_TEMPLATE)
    return out_path.read_text(encoding="utf-8")


# ── js_escape unit tests (no node required) ───────────────────────────────────

def test_js_escape_apostrophe():
    """js_escape backslash-escapes apostrophes so they can't close a literal."""
    from build_pre_read import js_escape

    assert js_escape("Bob's") == "Bob\\'s"


def test_js_escape_backslash_first():
    """Backslashes are doubled, and done before other escapes (no double-escaping)."""
    from build_pre_read import js_escape

    # A literal backslash then an apostrophe → doubled backslash, escaped quote.
    assert js_escape("a\\'b") == "a\\\\\\'b"


def test_js_escape_newlines():
    """Newlines and carriage returns become escape sequences, not raw breaks."""
    from build_pre_read import js_escape

    assert js_escape("a\nb\rc") == "a\\nb\\rc"


def test_js_escape_leaves_plain_text_untouched():
    """A value with nothing to escape passes through unchanged."""
    from build_pre_read import js_escape

    assert js_escape("gdi-steerco-2026-04-01") == "gdi-steerco-2026-04-01"


# ── Full-build regression tests ───────────────────────────────────────────────

def test_build_with_apostrophe_produces_parseable_js(tmp_path):
    """Building content whose JS-context fields contain apostrophes yields a
    <script> block that parses cleanly — the core regression guard."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node not available to syntax-check the script block")

    html = _build_html(tmp_path, _minimal_content())
    script = _extract_script(html)
    assert script, "no <script> block found in built HTML"

    js_path = tmp_path / "extracted.js"
    js_path.write_text(script, encoding="utf-8")
    result = subprocess.run([node, "--check", str(js_path)], capture_output=True, text=True)
    assert result.returncode == 0, f"node --check failed:\n{result.stderr}"


def test_js_context_tokens_are_escaped_in_output(tmp_path):
    """The injected JS-string values appear escaped (not raw) in the output."""
    html = _build_html(tmp_path, _minimal_content())

    assert "const STORAGE_KEY = 'bob\\'s-steerco-2026-06-12';" in html
    assert "let output = 'Bob\\'s Heating SteerCo Notes - June 12, 2026\\n'" in html
    # The raw, unescaped forms must NOT be present in a JS-string position.
    assert "const STORAGE_KEY = 'bob's" not in html


def test_html_context_apostrophe_not_escaped(tmp_path):
    """HTML-context fields keep literal apostrophes — they must not be JS-escaped."""
    html = _build_html(tmp_path, _minimal_content())

    # project_title renders into an <h1>; the apostrophe stays literal.
    assert "<h1>Bob's Heating: SteerCo</h1>" in html
    assert "Bob\\'s Heating: SteerCo" not in html
