"""Tests for find_binary in convert_to_pdf.py."""
import pytest


def test_find_binary_returns_first_valid(tmp_path):
    """find_binary returns the first path that exists as a file."""
    from convert_to_pdf import find_binary

    real = tmp_path / "mybin"
    real.write_text("")
    result = find_binary(["/nonexistent/path", str(real)])
    assert result == str(real)


def test_find_binary_returns_none_when_none_found():
    """find_binary returns None when no paths exist."""
    from convert_to_pdf import find_binary

    result = find_binary(["/nonexistent/a", "/nonexistent/b"])
    assert result is None


def test_find_binary_skips_empty_strings():
    """find_binary returns None when all paths are empty strings."""
    from convert_to_pdf import find_binary

    result = find_binary(["", ""])
    assert result is None


def test_find_binary_empty_list():
    """find_binary returns None on an empty list."""
    from convert_to_pdf import find_binary

    result = find_binary([])
    assert result is None
