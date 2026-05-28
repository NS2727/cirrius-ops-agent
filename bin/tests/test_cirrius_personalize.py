"""Tests for plugin/bin/cirrius-personalize.

Covers: source loading, all 5 target types, --check exit codes,
--vault walk/skip/backup, --restamp idempotency, fallback priority order.
Live OAuth / network calls excluded per repo convention.
"""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml

_SCRIPT = Path(__file__).parent.parent / "cirrius-personalize"


def _load_module():
    """Load cirrius-personalize as a module (no .py extension requires explicit loader)."""
    loader = importlib.machinery.SourceFileLoader("cirrius_personalize", str(_SCRIPT))
    spec = importlib.util.spec_from_loader("cirrius_personalize", loader)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_config(tmp_path, name="Tim", agent="Atlas", role="CEO"):
    config = {
        "user": {"name": name, "email": "tim@test.com", "cirrius_role": role},
        "agent": {"name": agent, "name_lowercase": agent.lower()},
        "vault": {"path": str(tmp_path / "vault")},
    }
    cfg = tmp_path / "cirrius-config.json"
    cfg.write_text(json.dumps(config))
    return cfg


def _write_env(tmp_path, **kwargs):
    env_file = tmp_path / ".env"
    lines = [f"{k}={v}" for k, v in kwargs.items()]
    env_file.write_text("\n".join(lines) + "\n")
    return env_file


def _write_manifest(tmp_path, source, output, target_type="plist"):
    manifest = tmp_path / "manifest.yaml"
    with open(manifest, "w") as f:
        yaml.dump({"targets": [{"source": str(source), "output": str(output), "type": target_type}]}, f)
    return manifest


# ---------------------------------------------------------------------------
# TestParseEnvFile
# ---------------------------------------------------------------------------

class TestParseEnvFile:
    def test_parses_key_value(self, tmp_path):
        mod = _load_module()
        env = _write_env(tmp_path, FOO="bar", BAZ="qux")
        result = mod._parse_env_file(env)
        assert result == {"FOO": "bar", "BAZ": "qux"}

    def test_skips_comments_and_blanks(self, tmp_path):
        mod = _load_module()
        env = tmp_path / ".env"
        env.write_text("# comment\n\nKEY=val\n")
        result = mod._parse_env_file(env)
        assert result == {"KEY": "val"}

    def test_strips_quotes(self, tmp_path):
        mod = _load_module()
        env = tmp_path / ".env"
        env.write_text('KEY="quoted"\nKEY2=\'single\'\n')
        result = mod._parse_env_file(env)
        assert result == {"KEY": "quoted", "KEY2": "single"}

    def test_empty_file(self, tmp_path):
        mod = _load_module()
        env = tmp_path / ".env"
        env.write_text("")
        assert mod._parse_env_file(env) == {}


# ---------------------------------------------------------------------------
# TestParseCirriusConfig
# ---------------------------------------------------------------------------

class TestParseCirriusConfig:
    def test_canonical_mappings(self, tmp_path):
        mod = _load_module()
        cfg = _write_config(tmp_path, name="Tim", agent="Atlas", role="CEO")
        result = mod._parse_cirrius_config(cfg)
        assert result["USER_NAME"] == "Tim"
        assert result["AGENT_NAME"] == "Atlas"
        assert result["CIRRIUS_ROLE"] == "CEO"
        assert result["CIRRIUS_EMAIL"] == "tim@test.com"

    def test_passthrough_fields(self, tmp_path):
        mod = _load_module()
        cfg = _write_config(tmp_path)
        result = mod._parse_cirrius_config(cfg)
        assert result["AGENT_NAME_LOWERCASE"] == "atlas"

    def test_missing_fields_no_crash(self, tmp_path):
        mod = _load_module()
        cfg = tmp_path / "config.json"
        cfg.write_text(json.dumps({"user": {}}))
        result = mod._parse_cirrius_config(cfg)
        assert "USER_NAME" not in result

    def test_bad_json_exits(self, tmp_path):
        mod = _load_module()
        cfg = tmp_path / "config.json"
        cfg.write_text("not json")
        with pytest.raises(SystemExit):
            mod._parse_cirrius_config(cfg)

    def test_skips_underscore_sections(self, tmp_path):
        mod = _load_module()
        cfg = tmp_path / "config.json"
        cfg.write_text(json.dumps({"_setup": "ignored", "user": {"name": "Tim"}}))
        result = mod._parse_cirrius_config(cfg)
        assert "_SETUP" not in result
        assert result.get("USER_NAME") == "Tim"


# ---------------------------------------------------------------------------
# TestLoadSources
# ---------------------------------------------------------------------------

class TestLoadSources:
    def test_config_overrides_env(self, tmp_path, monkeypatch):
        mod = _load_module()
        env = _write_env(tmp_path, USER_NAME="EnvUser")
        cfg = _write_config(tmp_path, name="ConfigUser")
        monkeypatch.setattr(mod, "DEFAULT_ENV_FILE", env)
        subs = mod.load_sources(config_path=str(cfg), env_path=str(env))
        assert subs["USER_NAME"] == "ConfigUser"

    def test_env_overrides_os_environ(self, tmp_path, monkeypatch):
        mod = _load_module()
        monkeypatch.setenv("MY_VAR", "from_os")
        env = _write_env(tmp_path, MY_VAR="from_dotenv")
        monkeypatch.setattr(mod, "DEFAULT_ENV_FILE", env)
        # No config file — use a nonexistent path
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"), env_path=str(env))
        assert subs["MY_VAR"] == "from_dotenv"

    def test_os_environ_fallback(self, tmp_path, monkeypatch):
        mod = _load_module()
        monkeypatch.setenv("FALLBACK_VAR", "from_os")
        monkeypatch.setattr(mod, "DEFAULT_ENV_FILE", tmp_path / "missing.env")
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"))
        assert subs["FALLBACK_VAR"] == "from_os"

    def test_username_derived_from_USER_env(self, tmp_path, monkeypatch):
        """USERNAME token must resolve even when os.environ only has USER (macOS)."""
        mod = _load_module()
        monkeypatch.delenv("USERNAME", raising=False)
        monkeypatch.setenv("USER", "testuser")
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"), env_path=str(tmp_path / "noenv"))
        assert subs.get("USERNAME") == "testuser"

    def test_plist_template_produces_no_unresolved_USERNAME(self, tmp_path, monkeypatch):
        """Stamping the scheduler plist with load_sources() leaves no ${USERNAME} tokens."""
        mod = _load_module()
        plist = tmp_path / "test.plist"
        plist.write_text("<string>/Users/${USERNAME}/.cirrius-ops-agent</string>")
        dst = tmp_path / "out.plist"
        monkeypatch.setenv("USER", "testuser")
        monkeypatch.delenv("USERNAME", raising=False)
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"), env_path=str(tmp_path / "noenv"))
        mod.substitute_file(plist, dst, subs)
        assert "${USERNAME}" not in dst.read_text()

    def test_username_derived_from_LOGNAME_env(self, tmp_path, monkeypatch):
        """USERNAME falls back to LOGNAME when neither USERNAME nor USER is set."""
        mod = _load_module()
        monkeypatch.delenv("USERNAME", raising=False)
        monkeypatch.delenv("USER", raising=False)
        monkeypatch.setenv("LOGNAME", "loguser")
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"), env_path=str(tmp_path / "noenv"))
        assert subs.get("USERNAME") == "loguser"

    def test_username_empty_when_all_absent(self, tmp_path, monkeypatch):
        """USERNAME is empty string (not unresolved token) when USER and LOGNAME are absent."""
        mod = _load_module()
        monkeypatch.delenv("USERNAME", raising=False)
        monkeypatch.delenv("USER", raising=False)
        monkeypatch.delenv("LOGNAME", raising=False)
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"), env_path=str(tmp_path / "noenv"))
        assert subs.get("USERNAME") == ""

    def test_existing_USERNAME_not_overwritten_by_USER(self, tmp_path, monkeypatch):
        """If USERNAME is already in env (Windows), USER must not overwrite it."""
        mod = _load_module()
        monkeypatch.setenv("USERNAME", "winuser")
        monkeypatch.setenv("USER", "posixuser")
        subs = mod.load_sources(config_path=str(tmp_path / "nope.json"), env_path=str(tmp_path / "noenv"))
        assert subs.get("USERNAME") == "winuser"


# ---------------------------------------------------------------------------
# TestSubstituteText
# ---------------------------------------------------------------------------

class TestSubstituteText:
    def test_replaces_known_tokens(self, tmp_path):
        mod = _load_module()
        result = mod.substitute_text("Hello ${USER_NAME}!", {"USER_NAME": "Tim"})
        assert result == "Hello Tim!"

    def test_leaves_unresolved_unchanged(self, tmp_path):
        mod = _load_module()
        result = mod.substitute_text("${UNKNOWN} stays", {})
        assert result == "${UNKNOWN} stays"

    def test_multi_token(self, tmp_path):
        mod = _load_module()
        subs = {"A": "1", "B": "2"}
        result = mod.substitute_text("${A} and ${B}", subs)
        assert result == "1 and 2"

    def test_mixed_resolved_unresolved(self, tmp_path):
        mod = _load_module()
        result = mod.substitute_text("${A} ${B}", {"A": "yes"})
        assert result == "yes ${B}"


# ---------------------------------------------------------------------------
# TestSubstituteFile
# ---------------------------------------------------------------------------

class TestSubstituteFile:
    def test_writes_output(self, tmp_path):
        mod = _load_module()
        src = tmp_path / "template.plist"
        src.write_text("<string>/Users/${USERNAME}/path</string>")
        dst = tmp_path / "out" / "result.plist"
        mod.substitute_file(src, dst, {"USERNAME": "tim"})
        assert dst.read_text() == "<string>/Users/tim/path</string>"

    def test_preserves_xml_structure(self, tmp_path):
        mod = _load_module()
        plist_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<plist>\n<dict>\n"
            "  <key>Path</key>\n"
            "  <string>/Users/${USERNAME}/.app</string>\n"
            "</dict>\n</plist>\n"
        )
        src = tmp_path / "tmpl.plist"
        src.write_text(plist_content)
        dst = tmp_path / "out.plist"
        mod.substitute_file(src, dst, {"USERNAME": "tim"})
        output = dst.read_text()
        assert "<string>/Users/tim/.app</string>" in output
        assert '<?xml version="1.0"' in output

    def test_idempotent(self, tmp_path):
        mod = _load_module()
        src = tmp_path / "tmpl.txt"
        src.write_text("Hello ${NAME}")
        dst = tmp_path / "out.txt"
        subs = {"NAME": "World"}
        mod.substitute_file(src, dst, subs)
        first = dst.read_text()
        # Run again with output as source
        mod.substitute_file(dst, dst, subs)
        assert dst.read_text() == first


# ---------------------------------------------------------------------------
# TestSubstituteMcpJson
# ---------------------------------------------------------------------------

class TestSubstituteMcpJson:
    def test_substitutes_and_formats(self, tmp_path):
        mod = _load_module()
        src = tmp_path / "mcp.json"
        src.write_text(json.dumps({"path": "/Users/${USERNAME}/.app"}))
        dst = tmp_path / "out.json"
        mod.substitute_mcp_json(src, dst, {"USERNAME": "tim"})
        data = json.loads(dst.read_text())
        assert data["path"] == "/Users/tim/.app"
        # Verify formatted with indent=2
        assert "  " in dst.read_text()

    def test_invalid_json_after_sub_exits(self, tmp_path):
        mod = _load_module()
        src = tmp_path / "bad.json"
        src.write_text('{"key": "${VAL}"}')
        dst = tmp_path / "out.json"
        # VAL contains something that breaks JSON structure
        with pytest.raises(SystemExit):
            mod.substitute_mcp_json(src, dst, {"VAL": '"unmatched'})


# ---------------------------------------------------------------------------
# TestCheckCommand
# ---------------------------------------------------------------------------

class TestCheckCommand:
    def test_exit_0_when_clean(self, tmp_path):
        mod = _load_module()
        dst = tmp_path / "clean.plist"
        dst.write_text("<string>/Users/tim/path</string>")
        assert mod.cmd_check(_write_manifest(tmp_path, "x", dst)) == 0

    def test_exit_1_when_unresolved(self, tmp_path):
        mod = _load_module()
        dst = tmp_path / "dirty.plist"
        dst.write_text("<string>/Users/${USERNAME}/path</string>")
        assert mod.cmd_check(_write_manifest(tmp_path, "x", dst)) == 1

    def test_skips_missing_output(self, tmp_path):
        mod = _load_module()
        assert mod.cmd_check(_write_manifest(tmp_path, "x", tmp_path / "nope")) == 0


# ---------------------------------------------------------------------------
# TestVaultWalk
# ---------------------------------------------------------------------------

class TestVaultWalk:
    def test_substitutes_text_files(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "note.md").write_text("Hello ${USER_NAME}")
        n = mod.walk_vault(vault, {"USER_NAME": "Tim"})
        assert n == 1
        assert (vault / "note.md").read_text() == "Hello Tim"

    def test_creates_bak(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "note.md").write_text("Hello ${USER_NAME}")
        mod.walk_vault(vault, {"USER_NAME": "Tim"})
        assert (vault / "note.md.bak").exists()
        assert (vault / "note.md.bak").read_text() == "Hello ${USER_NAME}"

    def test_skips_binary_suffixes(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "image.png").write_bytes(b"\x89PNG fake")
        n = mod.walk_vault(vault, {"USER_NAME": "Tim"})
        assert n == 0

    def test_skips_bak_files(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "old.md.bak").write_text("${USER_NAME}")
        n = mod.walk_vault(vault, {"USER_NAME": "Tim"})
        assert n == 0

    def test_no_change_means_no_bak(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "clean.md").write_text("no placeholders here")
        n = mod.walk_vault(vault, {"USER_NAME": "Tim"})
        assert n == 0
        assert not (vault / "clean.md.bak").exists()

    def test_walks_subdirectories(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        sub = vault / "sub" / "deep"
        sub.mkdir(parents=True)
        (sub / "note.md").write_text("${AGENT_NAME}")
        n = mod.walk_vault(vault, {"AGENT_NAME": "Atlas"})
        assert n == 1
        assert (sub / "note.md").read_text() == "Atlas"

    def test_bak_not_overwritten_on_rerun(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "note.md").write_text("Hello ${USER_NAME}")
        mod.walk_vault(vault, {"USER_NAME": "Tim"})
        # second run — bak should still hold the original template content
        mod.walk_vault(vault, {"USER_NAME": "Bob"})
        assert (vault / "note.md.bak").read_text() == "Hello ${USER_NAME}"


# ---------------------------------------------------------------------------
# TestRestamp
# ---------------------------------------------------------------------------

class TestRestamp:
    def test_restamp_skips_already_substituted(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "done.md").write_text("Already resolved, no placeholders")
        n = mod.walk_vault(vault, {"USER_NAME": "Tim"}, restamp=True)
        assert n == 0

    def test_restamp_processes_files_with_placeholders(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "has.md").write_text("Still has ${USER_NAME}")
        n = mod.walk_vault(vault, {"USER_NAME": "Tim"}, restamp=True)
        assert n == 1
        assert (vault / "has.md").read_text() == "Still has Tim"


# ---------------------------------------------------------------------------
# TestCLI
# ---------------------------------------------------------------------------

class TestCLI:
    def test_help_exits_0(self, tmp_path):
        mod = _load_module()
        with pytest.raises(SystemExit) as exc_info:
            mod._build_parser().parse_args(["--help"])
        assert exc_info.value.code == 0


# ---------------------------------------------------------------------------
# TestFindConfig
# ---------------------------------------------------------------------------

class TestFindConfig:
    def test_explicit_path_returned_directly(self, tmp_path, monkeypatch):
        mod = _load_module()
        explicit = str(tmp_path / "custom-config.json")
        result = mod._find_config(explicit_path=explicit)
        assert result == (tmp_path / "custom-config.json")

    def test_vault_path_from_env_file(self, tmp_path, monkeypatch):
        mod = _load_module()
        vault = tmp_path / "myvault"
        vault.mkdir()
        cfg = vault / ".claude" / "cirrius-config.json"
        cfg.parent.mkdir(parents=True)
        cfg.write_text("{}")
        env_file = tmp_path / ".env"
        env_file.write_text(f"VAULT_PATH={vault}\n")
        monkeypatch.setattr(mod, "DEFAULT_ENV_FILE", env_file)
        result = mod._find_config()
        assert result == cfg

    def test_default_vault_fallback(self, tmp_path, monkeypatch):
        mod = _load_module()
        monkeypatch.setattr(mod, "DEFAULT_ENV_FILE", tmp_path / "nonexistent.env")
        result = mod._find_config()
        assert result == Path.home() / "CirriusVault" / ".claude" / "cirrius-config.json"


# ---------------------------------------------------------------------------
# TestCmdSingle
# ---------------------------------------------------------------------------

class TestCmdSingle:
    def test_writes_output(self, tmp_path):
        mod = _load_module()
        src = tmp_path / "tmpl.plist"
        src.write_text("<string>${USER_NAME}</string>")
        dst = tmp_path / "out.plist"
        mod.cmd_single(str(src), str(dst), {"USER_NAME": "Tim"}, target_type="plist")
        assert dst.read_text() == "<string>Tim</string>"

    def test_exits_on_missing_template(self, tmp_path):
        mod = _load_module()
        with pytest.raises(SystemExit):
            mod.cmd_single(str(tmp_path / "nope.plist"), str(tmp_path / "out.plist"), {})


# ---------------------------------------------------------------------------
# TestCmdVault
# ---------------------------------------------------------------------------

class TestCmdVault:
    def test_exits_when_no_vault_path(self, tmp_path):
        mod = _load_module()
        with pytest.raises(SystemExit):
            mod.cmd_vault({})

    def test_exits_when_vault_missing(self, tmp_path):
        mod = _load_module()
        with pytest.raises(SystemExit):
            mod.cmd_vault({"VAULT_PATH": str(tmp_path / "nonexistent")})

    def test_stamps_vault(self, tmp_path):
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "note.md").write_text("Hi ${USER_NAME}")
        mod.cmd_vault({"VAULT_PATH": str(vault), "USER_NAME": "Tim"})
        assert (vault / "note.md").read_text() == "Hi Tim"


# ---------------------------------------------------------------------------
# TestCmdAll
# ---------------------------------------------------------------------------

class TestCmdAll:
    def test_writes_targets(self, tmp_path):
        mod = _load_module()
        src = tmp_path / "tmpl.plist"
        src.write_text("<string>${USER_NAME}</string>")
        dst = tmp_path / "out.plist"
        mod.cmd_all({"USER_NAME": "Tim"}, _write_manifest(tmp_path, src, dst))
        assert dst.read_text() == "<string>Tim</string>"

    def test_resolves_sources_from_repo_root_not_setup_dir(self, tmp_path):
        """Sources in the manifest are repo-root-relative, not setup/-relative.

        Manifest lives at <root>/setup/manifest.yaml; source is 'services/x.plist'
        which should resolve to <root>/services/x.plist, not <root>/setup/services/x.plist.
        """
        mod = _load_module()
        # Mirror the actual layout: manifest at <root>/setup/, source at <root>/services/
        setup_dir = tmp_path / "setup"
        setup_dir.mkdir()
        services_dir = tmp_path / "services"
        services_dir.mkdir()
        src = services_dir / "x.plist"
        src.write_text("<string>${USER_NAME}</string>")
        dst = tmp_path / "out.plist"

        manifest = setup_dir / "manifest.yaml"
        manifest.write_text(yaml.dump({
            "targets": [{"source": "services/x.plist", "output": str(dst), "type": "plist"}]
        }))

        mod.cmd_all({"USER_NAME": "Tim"}, manifest)
        assert dst.exists(), "output not written — source not resolved from repo root"
        assert dst.read_text() == "<string>Tim</string>"

    def test_warns_and_continues_on_missing_source(self, tmp_path):
        mod = _load_module()
        mod.cmd_all({}, _write_manifest(tmp_path, "nope.plist", tmp_path / "out.plist"))  # must not raise
        assert not (tmp_path / "out.plist").exists()


# ---------------------------------------------------------------------------
# TestDefaultManifestSymlinkResolution
# ---------------------------------------------------------------------------

class TestDefaultManifestSymlinkResolution:
    def test_default_manifest_resolves_through_symlink(self, tmp_path):
        """When invoked via a PATH symlink (e.g. ~/.local/bin/cirrius-personalize),
        DEFAULT_MANIFEST must follow the symlink to the real script location.
        Without .resolve(), traversal lands in the wrong directory and the manifest
        cannot be read."""
        fake_bin = tmp_path / "bin"
        fake_bin.mkdir()
        symlink = fake_bin / "cirrius-personalize"
        symlink.symlink_to(_SCRIPT)
        # --check reads DEFAULT_MANIFEST. If symlink resolution fails, the
        # computed manifest path will not exist and read_manifest will exit
        # with "could not read manifest".
        result = subprocess.run(
            [str(symlink), "--check"],
            capture_output=True,
            text=True,
        )
        assert "could not read manifest" not in result.stderr, (
            f"DEFAULT_MANIFEST did not resolve through symlink. stderr: {result.stderr}"
        )


# ---------------------------------------------------------------------------
# TestReadManifest
# ---------------------------------------------------------------------------

class TestReadManifest:
    def test_exits_on_missing_file(self, tmp_path):
        mod = _load_module()
        with pytest.raises(SystemExit):
            mod.read_manifest(tmp_path / "nonexistent.yaml")

    def test_exits_on_malformed_yaml(self, tmp_path):
        mod = _load_module()
        bad = tmp_path / "bad.yaml"
        bad.write_text("key: [\nbad yaml")
        with pytest.raises(SystemExit):
            mod.read_manifest(bad)


# ---------------------------------------------------------------------------
# TestGenerateLexiconBlock
# ---------------------------------------------------------------------------

class TestGenerateLexiconBlock:
    def test_substitutes_known_keys(self, tmp_path):
        mod = _load_module()
        subs = {
            "AGENT_NAME": "Helm",
            "USER_NAME": "Tim",
            "CIRRIUS_ROLE": "CEO",
            "CIRRIUS_EMAIL": "tim@cirrius.com",
            "VAULT_PATH": "/Users/tim/Vault",
        }
        block = mod.generate_lexicon_block(subs)
        assert "| `[AGENT_NAME]` | Helm |" in block
        assert "| `[USER_NAME]` | Tim |" in block
        assert "| `[CIRRIUS_ROLE]` | CEO |" in block
        assert "| `[CIRRIUS_EMAIL]` | tim@cirrius.com |" in block
        assert "| `[VAULT_PATH]` | /Users/tim/Vault |" in block

    def test_falls_back_to_placeholder_when_key_missing(self, tmp_path):
        mod = _load_module()
        block = mod.generate_lexicon_block({})
        assert "| `[AGENT_NAME]` | [AGENT_NAME] |" in block

    def test_contains_begin_and_end_markers(self, tmp_path):
        mod = _load_module()
        block = mod.generate_lexicon_block({"AGENT_NAME": "X"})
        assert mod.LEXICON_BEGIN in block
        assert mod.LEXICON_END in block


# ---------------------------------------------------------------------------
# TestInjectLexiconBlock
# ---------------------------------------------------------------------------

class TestInjectLexiconBlock:
    def test_replaces_existing_block(self, tmp_path):
        mod = _load_module()
        original = (
            "Before\n"
            "<!-- BEGIN cirrius-personalize: lexicon (DO NOT EDIT) -->\nold content\n"
            "<!-- END cirrius-personalize: lexicon -->\n"
            "After\n"
        )
        subs = {"AGENT_NAME": "Helm", "USER_NAME": "Tim", "CIRRIUS_ROLE": "CEO",
                "CIRRIUS_EMAIL": "e@e.com", "VAULT_PATH": "/v"}
        result = mod.inject_lexicon_block(original, subs)
        assert "old content" not in result
        assert "| `[AGENT_NAME]` | Helm |" in result

    def test_preserves_text_outside_markers(self, tmp_path):
        mod = _load_module()
        original = (
            "# Title\nBefore text\n"
            f"{mod.LEXICON_BEGIN} (regen) -->\ncontent\n{mod.LEXICON_END}\n"
            "After text\n"
        )
        result = mod.inject_lexicon_block(original, {"AGENT_NAME": "X", "USER_NAME": "Y",
                                                      "CIRRIUS_ROLE": "Z", "CIRRIUS_EMAIL": "a@b.com",
                                                      "VAULT_PATH": "/p"})
        assert result.startswith("# Title\nBefore text\n")
        assert result.endswith("After text\n")

    def test_no_markers_returns_unchanged(self, tmp_path):
        mod = _load_module()
        content = "# No markers here\nSome text.\n"
        result = mod.inject_lexicon_block(content, {"AGENT_NAME": "Helm"})
        assert result == content

    def test_malformed_missing_end_returns_unchanged(self, tmp_path):
        mod = _load_module()
        content = f"{mod.LEXICON_BEGIN} -->\nno end marker\n"
        result = mod.inject_lexicon_block(content, {"AGENT_NAME": "Helm"})
        assert result == content

    def test_round_trip_idempotent(self, tmp_path):
        mod = _load_module()
        subs = {"AGENT_NAME": "Helm", "USER_NAME": "Tim", "CIRRIUS_ROLE": "CEO",
                "CIRRIUS_EMAIL": "t@c.com", "VAULT_PATH": "/vault"}
        original = (
            "# Manual\n"
            f"{mod.LEXICON_BEGIN} -->\ncontent\n{mod.LEXICON_END}\n"
            "More content\n"
        )
        first = mod.inject_lexicon_block(original, subs)
        second = mod.inject_lexicon_block(first, subs)
        assert first == second


# ---------------------------------------------------------------------------
# TestVaultWalkWithLexicon
# ---------------------------------------------------------------------------

class TestVaultWalkWithLexicon:
    def test_claude_md_gets_lexicon_injected(self, tmp_path):
        mod = _load_module()
        subs = {"AGENT_NAME": "Helm", "USER_NAME": "Tim", "CIRRIUS_ROLE": "CEO",
                "CIRRIUS_EMAIL": "t@c.com", "VAULT_PATH": str(tmp_path)}
        claude_md = tmp_path / "CLAUDE.md"
        claude_md.write_text(
            "# ${AGENT_NAME} Manual\n"
            f"{mod.LEXICON_BEGIN} -->\nold\n{mod.LEXICON_END}\n",
            encoding="utf-8",
        )
        mod.walk_vault(tmp_path, subs)
        result = claude_md.read_text(encoding="utf-8")
        assert "# Helm Manual" in result
        assert "| `[AGENT_NAME]` | Helm |" in result
        assert "\nold\n" not in result

    def test_lexicon_only_file_not_skipped_in_restamp_mode(self, tmp_path):
        mod = _load_module()
        subs = {"AGENT_NAME": "Helm", "USER_NAME": "Tim", "CIRRIUS_ROLE": "CEO",
                "CIRRIUS_EMAIL": "t@c.com", "VAULT_PATH": str(tmp_path)}
        f = tmp_path / "CLAUDE.md"
        f.write_text(
            f"{mod.LEXICON_BEGIN} -->\nold content\n{mod.LEXICON_END}\n",
            encoding="utf-8",
        )
        count = mod.walk_vault(tmp_path, subs, restamp=True)
        assert count == 1
        assert "old content" not in f.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# TestVaultWalkPathsTokens
# ---------------------------------------------------------------------------

class TestVaultWalkPathsTokens:
    """Verify that ${PATHS_*} tokens in vault-template CLAUDE.md are stamped correctly."""

    def _subs(self, inbox: str, archive: str, log: str, command_center: str,
               projects: str, areas: str) -> dict:
        return {
            "AGENT_NAME": "Atlas",
            "USER_NAME": "Tim",
            "CIRRIUS_ROLE": "Senior Consultant",
            "CIRRIUS_EMAIL": "tim@cirriussolutions.com",
            "VAULT_PATH": "/Users/tim/CirriusVault",
            "PATHS_INBOX": inbox,
            "PATHS_COMMAND_CENTER": command_center,
            "PATHS_PROJECTS": projects,
            "PATHS_AREAS": areas,
            "PATHS_RESOURCES": "40 Resources",
            "PATHS_LOG": log,
            "PATHS_TEMPLATES": "60 Templates",
            "PATHS_ARCHIVE": archive,
        }

    def test_spaces_naming_substituted(self, tmp_path):
        """Space-separated paths (default) are stamped correctly."""
        mod = _load_module()
        subs = self._subs(
            inbox="00 INBOX", archive="70 Archive", log="50 Log",
            command_center="10 Command Center", projects="20 Projects", areas="30 Areas",
        )
        f = tmp_path / "CLAUDE.md"
        f.write_text(
            "## Task Management\n"
            "| `${PATHS_INBOX}/${AGENT_NAME} Tasks.md` | ${AGENT_NAME} |\n"
            "- Output files go to `${PATHS_INBOX}/${AGENT_NAME} Task Outputs/`\n"
            "- Archive to `${PATHS_ARCHIVE}/Archived ${AGENT_NAME} Task Inputs/`\n"
            f"{mod.LEXICON_BEGIN} -->\nold\n{mod.LEXICON_END}\n",
            encoding="utf-8",
        )
        mod.walk_vault(tmp_path, subs)
        result = f.read_text(encoding="utf-8")
        assert "00 INBOX/Atlas Tasks.md" in result
        assert "00 INBOX/Atlas Task Outputs/" in result
        assert "70 Archive/Archived Atlas Task Inputs/" in result
        # No unresolved tokens remain
        assert "${PATHS_INBOX}" not in result
        assert "${PATHS_ARCHIVE}" not in result

    def test_underscores_naming_substituted(self, tmp_path):
        """Underscore-separated paths are stamped correctly for legacy vaults."""
        mod = _load_module()
        subs = self._subs(
            inbox="00_INBOX", archive="70_Archive", log="50_Log",
            command_center="10_Command Center", projects="20_Projects", areas="30_Areas",
        )
        f = tmp_path / "CLAUDE.md"
        f.write_text(
            "- From `${PATHS_INBOX}/${AGENT_NAME} Task Inputs/`\n"
            "- Log to `${PATHS_LOG}/Session Scratch/session-scratch.md`\n"
            "- Update `${PATHS_COMMAND_CENTER}/Vault Index.md`\n"
            f"{mod.LEXICON_BEGIN} -->\nold\n{mod.LEXICON_END}\n",
            encoding="utf-8",
        )
        mod.walk_vault(tmp_path, subs)
        result = f.read_text(encoding="utf-8")
        assert "00_INBOX/Atlas Task Inputs/" in result
        assert "50_Log/Session Scratch/session-scratch.md" in result
        assert "10_Command Center/Vault Index.md" in result
        assert "${PATHS_LOG}" not in result
        assert "${PATHS_COMMAND_CENTER}" not in result

    def test_cop_paths_substituted(self, tmp_path):
        """PATHS_PROJECTS, PATHS_AREAS, and PATHS_RESOURCES used in COP table are stamped correctly."""
        mod = _load_module()
        subs = self._subs(
            inbox="00 INBOX", archive="70 Archive", log="50 Log",
            command_center="10 Command Center", projects="20 Projects", areas="30 Areas",
        )
        f = tmp_path / "CLAUDE.md"
        f.write_text(
            "| Area COPs | `COP - {Name}.md` in `${PATHS_AREAS}/Area - {Name}/` |\n"
            "| Project COPs | `COP - {Name}.md` in `${PATHS_PROJECTS}/` |\n"
            "- Knowledge library in `${PATHS_RESOURCES}/`\n"
            f"{mod.LEXICON_BEGIN} -->\nold\n{mod.LEXICON_END}\n",
            encoding="utf-8",
        )
        mod.walk_vault(tmp_path, subs)
        result = f.read_text(encoding="utf-8")
        assert "30 Areas/Area - {Name}/" in result
        assert "20 Projects/" in result
        assert "40 Resources/" in result
        assert "${PATHS_AREAS}" not in result
        assert "${PATHS_PROJECTS}" not in result
        assert "${PATHS_RESOURCES}" not in result


# ---------------------------------------------------------------------------
# TestGenerateLexiconBlockBraceInjection
# ---------------------------------------------------------------------------

class TestGenerateLexiconBlockBraceInjection:
    def test_value_with_braces_does_not_crash(self, tmp_path):
        mod = _load_module()
        # Vault paths or user values containing braces must not cause KeyError
        subs = {
            "AGENT_NAME": "Helm",
            "USER_NAME": "Tim",
            "CIRRIUS_ROLE": "CEO",
            "CIRRIUS_EMAIL": "t@c.com",
            "VAULT_PATH": "/Users/{tim}/CirriusVault",  # brace in value
        }
        block = mod.generate_lexicon_block(subs)
        assert "/Users/{tim}/CirriusVault" in block

    def test_value_with_format_directive_does_not_crash(self, tmp_path):
        mod = _load_module()
        subs = {
            "AGENT_NAME": "{not_a_key}",
            "USER_NAME": "Tim",
            "CIRRIUS_ROLE": "CEO",
            "CIRRIUS_EMAIL": "t@c.com",
            "VAULT_PATH": "/v",
        }
        block = mod.generate_lexicon_block(subs)
        assert "{not_a_key}" in block


# ---------------------------------------------------------------------------
# TestVaultWalkNoopOnFullyStamped
# ---------------------------------------------------------------------------

class TestVaultWalkNoopOnFullyStamped:
    def test_noop_on_fully_stamped_vault(self, tmp_path):
        """walk_vault must not create a backup when a second run produces identical content."""
        mod = _load_module()
        subs = {"AGENT_NAME": "Helm", "USER_NAME": "Tim", "CIRRIUS_ROLE": "CEO",
                "CIRRIUS_EMAIL": "t@c.com", "VAULT_PATH": str(tmp_path)}
        # First pass: stamp a file with a lexicon stub
        f = tmp_path / "CLAUDE.md"
        f.write_text(
            "# ${AGENT_NAME} Manual\n"
            f"{mod.LEXICON_BEGIN} -->\nold\n{mod.LEXICON_END}\n",
            encoding="utf-8",
        )
        mod.walk_vault(tmp_path, subs)
        stamped_content = f.read_text(encoding="utf-8")
        bak = f.with_suffix(".md.bak")
        bak.unlink(missing_ok=True)  # remove backup so second run re-evaluates

        # Second pass on already-stamped content: no ${...} tokens remain,
        # but lexicon block is present — inject regenerates identical content → no write
        n2 = mod.walk_vault(tmp_path, subs)
        assert f.read_text(encoding="utf-8") == stamped_content
        assert not bak.exists()
        assert n2 == 0


# ---------------------------------------------------------------------------
# TestInjectLexiconBlockMultipleBlocks
# ---------------------------------------------------------------------------

class TestInjectLexiconBlockMultipleBlocks:
    def test_only_first_block_replaced_when_duplicated(self, tmp_path):
        """Documents current behavior: only the first lexicon block is regenerated."""
        mod = _load_module()
        original = (
            f"{mod.LEXICON_BEGIN} -->\nfirst old\n{mod.LEXICON_END}\n"
            "Middle text\n"
            f"{mod.LEXICON_BEGIN} -->\nsecond old\n{mod.LEXICON_END}\n"
        )
        subs = {"AGENT_NAME": "Helm", "USER_NAME": "Tim", "CIRRIUS_ROLE": "CEO",
                "CIRRIUS_EMAIL": "t@c.com", "VAULT_PATH": "/v"}
        result = mod.inject_lexicon_block(original, subs)
        assert "first old" not in result
        assert "second old" in result  # second block is left unchanged — current behavior


# ---------------------------------------------------------------------------
# TestRemoveExampleStubs
# ---------------------------------------------------------------------------

class TestRemoveExampleStubs:
    def test_removes_example_when_real_exists(self, tmp_path):
        mod = _load_module()
        claude_dir = tmp_path / ".claude"
        claude_dir.mkdir()
        (claude_dir / "cirrius-config.json.example").write_text("{}")
        (claude_dir / "cirrius-config.json").write_text('{"user": {}}')
        mod._remove_example_stubs(claude_dir)
        assert not (claude_dir / "cirrius-config.json.example").exists()
        assert (claude_dir / "cirrius-config.json").exists()

    def test_preserves_example_when_real_missing(self, tmp_path):
        mod = _load_module()
        claude_dir = tmp_path / ".claude"
        claude_dir.mkdir()
        (claude_dir / "settings.local.json.example").write_text("{}")
        mod._remove_example_stubs(claude_dir)
        assert (claude_dir / "settings.local.json.example").exists()

    def test_noop_when_no_examples_present(self, tmp_path):
        mod = _load_module()
        claude_dir = tmp_path / ".claude"
        claude_dir.mkdir()
        mod._remove_example_stubs(claude_dir)  # must not raise

    def test_removes_both_when_both_real_exist(self, tmp_path):
        mod = _load_module()
        claude_dir = tmp_path / ".claude"
        claude_dir.mkdir()
        (claude_dir / "cirrius-config.json.example").write_text("{}")
        (claude_dir / "cirrius-config.json").write_text("{}")
        (claude_dir / "settings.local.json.example").write_text("{}")
        (claude_dir / "settings.local.json").write_text("{}")
        mod._remove_example_stubs(claude_dir)
        assert not (claude_dir / "cirrius-config.json.example").exists()
        assert not (claude_dir / "settings.local.json.example").exists()

    def test_selective_only_removes_stub_with_real_counterpart(self, tmp_path):
        mod = _load_module()
        claude_dir = tmp_path / ".claude"
        claude_dir.mkdir()
        (claude_dir / "cirrius-config.json.example").write_text("{}")
        (claude_dir / "cirrius-config.json").write_text("{}")
        (claude_dir / "settings.local.json.example").write_text("{}")
        # settings.local.json absent
        mod._remove_example_stubs(claude_dir)
        assert not (claude_dir / "cirrius-config.json.example").exists()
        assert (claude_dir / "settings.local.json.example").exists()


# ---------------------------------------------------------------------------
# TestCmdVaultWithExplicitConfig
# ---------------------------------------------------------------------------

class TestCmdVaultWithExplicitConfig:
    def test_vault_stamped_with_explicit_config_path(self, tmp_path):
        """Mirrors what cirrius-vault-init does: cirrius-personalize --vault --config <path>."""
        mod = _load_module()

        vault = tmp_path / "CirriusVault"
        vault.mkdir()
        config_dir = vault / ".claude"
        config_dir.mkdir()
        config = {
            "user": {"name": "Tim", "email": "t@c.com", "cirrius_role": "CEO"},
            "agent": {"name": "Helm", "name_lowercase": "helm"},
            "vault": {"path": str(vault)},
        }
        (config_dir / "cirrius-config.json").write_text(json.dumps(config))

        # Write a vault file with placeholder and lexicon stub
        (vault / "CLAUDE.md").write_text(
            "# ${AGENT_NAME} Manual\n"
            f"<!-- BEGIN cirrius-personalize: lexicon -->\nold\n<!-- END cirrius-personalize: lexicon -->\n"
        )

        subs = mod.load_sources(config_path=str(config_dir / "cirrius-config.json"))
        mod.cmd_vault(subs)

        result = (vault / "CLAUDE.md").read_text()
        assert "# Helm Manual" in result
        assert "| `[AGENT_NAME]` | Helm |" in result


# ---------------------------------------------------------------------------
# TestWindowsCrossplatVerify — US-011 targeted verification
# ---------------------------------------------------------------------------

class TestWindowsCrossplatVerify:
    """Verify cirrius-personalize works correctly on Windows (verify-only story)."""

    def test_load_sources_with_USERNAME_env_simulating_windows(self, tmp_path, monkeypatch):
        """On Windows, USERNAME is set natively. load_sources must preserve it
        and not overwrite with USER (which doesn't exist on Windows)."""
        mod = _load_module()
        monkeypatch.setenv("USERNAME", "WinConsultant")
        monkeypatch.delenv("USER", raising=False)
        monkeypatch.delenv("LOGNAME", raising=False)
        subs = mod.load_sources(
            config_path=str(tmp_path / "nope.json"),
            env_path=str(tmp_path / "noenv"),
        )
        assert subs["USERNAME"] == "WinConsultant"

    def test_walk_vault_with_pathlib_constructed_paths(self, tmp_path):
        """walk_vault uses pathlib throughout — verify Path-constructed nested
        directories work (pathlib handles separators on any platform)."""
        mod = _load_module()
        vault = tmp_path / "CirriusVault"
        # Build nested structure using Path / operator (not hardcoded separators)
        deep = vault / "20_Projects" / "Engagements" / "acme"
        deep.mkdir(parents=True)
        (deep / "config.md").write_text("vault=${VAULT_PATH}\nagent=${AGENT_NAME}")
        n = mod.walk_vault(vault, {"VAULT_PATH": str(vault), "AGENT_NAME": "Atlas"})
        assert n == 1
        result = (deep / "config.md").read_text()
        assert str(vault) in result
        assert "Atlas" in result

    def test_walk_vault_skips_uppercase_binary_suffixes(self, tmp_path):
        """Binary detection must be case-insensitive: .PDF, .Xlsx, .JPG all skipped."""
        mod = _load_module()
        vault = tmp_path / "vault"
        vault.mkdir()
        (vault / "report.PDF").write_bytes(b"%PDF-fake")
        (vault / "data.Xlsx").write_bytes(b"PK\x03\x04fake")
        (vault / "photo.JPG").write_bytes(b"\xff\xd8\xff\xe0fake")
        (vault / "real.md").write_text("${AGENT_NAME}")
        n = mod.walk_vault(vault, {"AGENT_NAME": "Atlas"})
        assert n == 1  # only real.md modified

    def test_all_file_io_uses_pathlib_not_os_path(self):
        """Static check: cirrius-personalize has zero os.path usage."""
        script = Path(__file__).parent.parent / "cirrius-personalize"
        source = script.read_text(encoding="utf-8")
        assert "os.path." not in source, "Found os.path usage — should use pathlib"

    def test_all_file_io_specifies_utf8_encoding(self):
        """Static check: every read_text/write_text call includes encoding='utf-8'."""
        script = Path(__file__).parent.parent / "cirrius-personalize"
        source = script.read_text(encoding="utf-8")
        for i, line in enumerate(source.splitlines(), 1):
            if ".read_text(" in line or ".write_text(" in line:
                assert "encoding" in line, (
                    f"Line {i}: {line.strip()} — missing encoding parameter"
                )
