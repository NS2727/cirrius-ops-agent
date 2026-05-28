"""Tests for slugify_base and related helpers in publish_to_pages.py."""
import re
import pytest


def test_slugify_base_basic():
    """slugify_base converts spaces and special chars to hyphens and lowercases."""
    from publish_to_pages import slugify_base

    result = slugify_base("GDI + Cirrius - Weekly Status Report - 2026.04.10")
    assert result == result.lower()
    assert " " not in result
    assert "+" not in result


def test_slugify_base_strips_leading_trailing_hyphens():
    """slugify_base strips leading and trailing hyphens."""
    from publish_to_pages import slugify_base

    result = slugify_base("  --hello world--  ")
    assert not result.startswith("-")
    assert not result.endswith("-")


def test_slugify_base_max_length():
    """slugify_base truncates to max_length without trailing hyphens."""
    from publish_to_pages import slugify_base

    long_name = "word " * 30  # 150 chars
    result = slugify_base(long_name, max_length=30)
    assert len(result) <= 30
    assert not result.endswith("-")


def test_slugify_base_removes_download_hint():
    """slugify_base removes the '(DOWNLOAD + OPEN IN BROWSER)' hint."""
    from publish_to_pages import slugify_base

    name = "Pre-Read (DOWNLOAD + OPEN IN BROWSER)"
    result = slugify_base(name)
    assert "download" not in result
    assert "open" not in result
    assert "browser" not in result


def test_slugify_appends_uuid_suffix():
    """slugify appends an 8-char hex UUID suffix to the base slug."""
    from publish_to_pages import slugify

    result = slugify("Test Report")
    parts = result.rsplit("-", 1)
    assert len(parts) == 2
    suffix = parts[1]
    assert len(suffix) == 8
    assert re.fullmatch(r"[0-9a-f]{8}", suffix)


def test_slugify_different_calls_produce_different_suffixes():
    """slugify produces unique slugs on successive calls (UUID randomness)."""
    from publish_to_pages import slugify

    results = {slugify("Same Name") for _ in range(10)}
    # With high probability all 10 should be unique
    assert len(results) > 1


def test_strip_download_hint():
    """strip_download_hint removes the hint from <title> tags."""
    from publish_to_pages import strip_download_hint

    html = "<html><head><title>My Report (DOWNLOAD + OPEN IN BROWSER)</title></head></html>"
    result = strip_download_hint(html)
    assert "DOWNLOAD" not in result
    assert "OPEN IN BROWSER" not in result
    assert "My Report" in result


def test_format_date_long_valid():
    """format_date_long converts YYYY-MM-DD to 'Month D, YYYY'."""
    from publish_to_pages import format_date_long

    assert format_date_long("2026-04-22") == "April 22, 2026"
    assert format_date_long("2026-01-01") == "January 1, 2026"


def test_format_date_long_empty_input():
    """format_date_long returns empty string for missing or zero-value dates."""
    from publish_to_pages import format_date_long

    assert format_date_long("") == ""
    assert format_date_long(None) == ""
    assert format_date_long("0000-00-00") == ""
