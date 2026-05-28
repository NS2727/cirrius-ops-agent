"""Tests for load_engagement_config in build_meeting_insights_html.py."""
import json
import pytest


def test_load_engagement_config_invalid_json(tmp_path, capsys):
    """load_engagement_config exits 1 with an ERROR message on malformed JSON."""
    from build_meeting_insights_html import load_engagement_config

    bad_json = tmp_path / "config.json"
    bad_json.write_text("{not valid json}", encoding="utf-8")

    with pytest.raises(SystemExit) as exc_info:
        load_engagement_config(config_file=str(bad_json))

    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "ERROR: Invalid JSON in" in captured.err
    assert str(bad_json) in captured.err


def test_load_engagement_config_valid_json(tmp_path):
    """load_engagement_config returns parsed dict on valid JSON."""
    from build_meeting_insights_html import load_engagement_config

    good_json = tmp_path / "config.json"
    good_json.write_text(json.dumps({"key": "value"}), encoding="utf-8")

    result = load_engagement_config(config_file=str(good_json))
    assert result == {"key": "value"}


def test_load_engagement_config_missing_file():
    """load_engagement_config returns empty dict when no file and no key."""
    from build_meeting_insights_html import load_engagement_config

    result = load_engagement_config()
    assert result == {}


def test_load_engagement_config_nonexistent_path():
    """load_engagement_config returns empty dict for a nonexistent path."""
    from build_meeting_insights_html import load_engagement_config

    result = load_engagement_config(config_file="/nonexistent/path/config.json")
    assert result == {}
