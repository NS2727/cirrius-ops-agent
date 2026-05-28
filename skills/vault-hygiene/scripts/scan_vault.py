#!/usr/bin/env python3
"""scan_vault.py — Deterministic vault health scanner for the vault-hygiene skill."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

_SPACES_PATHS = {
    "inbox": "00 INBOX",
    "command_center": "10 Command Center",
    "projects": "20 Projects",
    "areas": "30 Areas",
    "resources": "40 Resources",
    "log": "50 Log",
    "templates": "60 Templates",
    "archive": "70 Archive",
}
_UNDERSCORES_PATHS = {
    "inbox": "00_INBOX",
    "command_center": "10_Command Center",
    "projects": "20_Projects",
    "areas": "30_Areas",
    "resources": "40_Resources",
    "log": "50_Log",
    "templates": "60_Templates",
    "archive": "70_Archive",
}


def _load_vault_paths(vault: Path) -> tuple[dict[str, str], dict[str, str] | None]:
    """Return (PARA folder name map, optional error finding) from cirrius-config.json.

    Three-level fallback:
      1. Explicit ``paths`` key in config — merged over the naming-convention base so
         hand-edited partial configs don't KeyError on missing keys.
      2. ``vault.para_naming == "underscores"`` — returns _UNDERSCORES_PATHS.
      3. No config file or unreadable config — returns _SPACES_PATHS (spaces default).
    An unreadable or corrupt config returns _SPACES_PATHS *and* a scan_error finding so
    the caller can surface the root cause instead of flooding the user with false criticals.
    """
    config_path = vault / ".claude" / "cirrius-config.json"
    if config_path.exists():
        try:
            data = json.loads(config_path.read_text(errors="replace"))
        except (json.JSONDecodeError, OSError) as e:
            error_finding = {
                "check": "scan_error",
                "file": ".claude/cirrius-config.json",
                "detail": f"Config unreadable; path resolution fell back to spaces default: {e}",
            }
            return dict(_SPACES_PATHS), error_finding
        naming = data.get("vault", {}).get("para_naming", "spaces")
        base = _UNDERSCORES_PATHS if naming == "underscores" else _SPACES_PATHS
        if "paths" in data and isinstance(data["paths"], dict):
            return {**base, **data["paths"]}, None
        return dict(base), None
    return dict(_SPACES_PATHS), None

PLUGIN_TOKENS = [
    "[AGENT_NAME]",
    "[USER_NAME]",
    "[agent_name]",
    "[CIRRIUS_ROLE]",
    "[CIRRIUS_EMAIL]",
    "[USER_SLACK_ID]",
    "[VAULT_PATH]",
]

TEMPLATE_TOKENS = [
    "${AGENT_NAME}",
    "${USER_NAME}",
    "${AGENT_NAME_LOWER}",
]

ALL_TOKENS = PLUGIN_TOKENS + TEMPLATE_TOKENS

# Regex for wikilinks: [[target]], [[target|alias]], [[target#anchor]]
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


def _parse_frontmatter(text: str) -> dict[str, str]:
    """Extract YAML frontmatter fields as raw strings (no pyyaml dependency)."""
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    fm = {}
    for line in parts[1].strip().splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip().strip('"').strip("'")
    return fm


def _build_md_index(vault: Path) -> dict[str, Path]:
    """Build a flat {lowercase_stem: path} index of all .md files in vault."""
    index: dict[str, Path] = {}
    for p in vault.rglob("*.md"):
        rel = p.relative_to(vault)
        # Skip .git and plugin directories
        if rel.parts[0] in (".git", "plugin"):
            continue
        index[p.stem.lower()] = p
    return index


def _should_skip(rel: Path) -> bool:
    """Return True if this vault file should be excluded from all scanning checks."""
    parts = rel.parts
    if parts[0] in (".git", "plugin", ".claude"):
        return True
    # Skip agent task output directories to prevent self-referential false positives
    if any("Task Outputs" in part for part in parts):
        return True
    return False


def check_missing_required_files(vault: Path, paths: dict[str, str]) -> list[dict[str, str]]:
    required = [
        f"{paths['inbox']}/Inbox Tasks.md",
        f"{paths['command_center']}/Vault Index.md",
        f"{paths['log']}/Session Scratch/session-scratch.md",
        ".claude/cirrius-config.json",
    ]
    findings = []
    for rel in required:
        if not (vault / rel).exists():
            findings.append({
                "check": "missing_required_file",
                "file": rel,
                "detail": f"Required file missing: {rel}",
            })
    return findings


def check_unfilled_tokens(vault: Path, exclude: Path | None = None) -> list[dict[str, str]]:
    findings = []
    for p in vault.rglob("*.md"):
        rel = p.relative_to(vault)
        if _should_skip(rel):
            continue
        if exclude and p.resolve() == exclude.resolve():
            continue
        try:
            text = p.read_text(errors="replace")
        except OSError:
            continue
        for token in ALL_TOKENS:
            if token in text:
                findings.append({
                    "check": "unfilled_placeholder_token",
                    "file": str(rel),
                    "detail": f"Unresolved token {token}",
                })
    return findings


def check_broken_wikilinks(vault: Path, md_index: dict[str, Path]) -> list[dict[str, str]]:
    findings = []
    for p in vault.rglob("*.md"):
        rel = p.relative_to(vault)
        if _should_skip(rel):
            continue
        try:
            text = p.read_text(errors="replace")
        except OSError:
            continue
        for match in WIKILINK_RE.finditer(text):
            raw = match.group(1)
            # Strip alias (|...), anchor (#...), and path prefix for shortest-match resolution
            target = raw.split("|")[0].split("#")[0].strip()
            target = target.split("/")[-1]  # Obsidian resolves [[path/File]] by basename
            if not target:
                continue
            if target.lower() not in md_index:
                findings.append({
                    "check": "broken_wikilink",
                    "file": str(rel),
                    "detail": f"Broken wikilink: [[{raw}]]",
                })
    return findings


def check_stale_cops(vault: Path, paths: dict[str, str]) -> list[dict[str, str]]:
    findings = []
    cop_globs = [
        f"{paths['projects']}/**/COP - *.md",
        f"{paths['areas']}/**/COP - *.md",
    ]
    seen: set[Path] = set()
    for pattern in cop_globs:
        for p in vault.glob(pattern):
            if p in seen:
                continue
            seen.add(p)
            try:
                text = p.read_text(errors="replace")
            except OSError:
                continue
            fm = _parse_frontmatter(text)
            last_updated = fm.get("last_updated")
            if not last_updated:
                continue
            try:
                last_dt = datetime.strptime(last_updated, "%Y-%m-%d")
            except ValueError:
                rel = p.relative_to(vault)
                findings.append({
                    "check": "malformed_cop_date",
                    "file": str(rel),
                    "detail": f"last_updated '{last_updated}' is not ISO format (YYYY-MM-DD); stale check skipped",
                })
                continue
            review_str = fm.get("review_cycle", "7")
            try:
                review_days = int(review_str)
            except ValueError:
                review_days = 7
            if datetime.now() - last_dt > timedelta(days=review_days):
                rel = p.relative_to(vault)
                findings.append({
                    "check": "stale_cop",
                    "file": str(rel),
                    "detail": f"COP last updated {last_updated}, exceeds {review_days}-day cycle",
                })
    return findings


def check_orphaned_inbox(vault: Path, paths: dict[str, str]) -> list[dict[str, str]]:
    findings = []
    # Collect all task files that reference inbox items
    ref_texts: list[str] = []
    for task_file in vault.glob(f"{paths['inbox']}/*Tasks*.md"):
        try:
            ref_texts.append(task_file.read_text(errors="replace"))
        except OSError as e:
            # Return early — results would be unreliable without the task index
            return [{
                "check": "scan_error",
                "file": str(task_file.relative_to(vault)),
                "detail": f"Could not read task index (orphan check skipped): {e}",
            }]
    combined_refs = "\n".join(ref_texts)

    for p in vault.glob(f"{paths['inbox']}/**/*.md"):
        rel = p.relative_to(vault)
        # Skip the task index files themselves
        if "Tasks" in p.stem:
            continue
        # Check if referenced by wikilink in any tasks file
        if f"[[{p.stem}]]" not in combined_refs:
            findings.append({
                "check": "orphaned_inbox_file",
                "file": str(rel),
                "detail": "Inbox file not referenced in any Tasks index",
            })
    return findings


def check_session_scratch_size(vault: Path, paths: dict[str, str]) -> list[dict[str, str]]:
    findings = []
    scratch = vault / paths["log"] / "Session Scratch" / "session-scratch.md"
    if scratch.exists():
        try:
            lines = scratch.read_text(errors="replace").splitlines()
            if len(lines) > 500:
                findings.append({
                    "check": "session_scratch_size",
                    "file": f"{paths['log']}/Session Scratch/session-scratch.md",
                    "detail": f"Session scratch has {len(lines)} lines (threshold: 500)",
                })
        except OSError:
            pass
    return findings


def check_missing_cop_for_area(vault: Path, paths: dict[str, str]) -> list[dict[str, str]]:
    findings = []
    areas_dir = vault / paths["areas"]
    if not areas_dir.exists():
        return findings
    for d in areas_dir.iterdir():
        if not d.is_dir() or not d.name.startswith("Area - "):
            continue
        cops = list(d.glob("COP - *.md"))
        if not cops:
            rel = d.relative_to(vault)
            findings.append({
                "check": "missing_cop_for_area",
                "file": str(rel),
                "detail": "Area directory has no COP file",
            })
    return findings


def scan_vault(vault: Path, exclude_output: Path | None = None) -> dict:
    """Run all checks and return structured findings."""
    md_index = _build_md_index(vault)
    paths, config_error = _load_vault_paths(vault)

    critical = []
    if config_error:
        critical.append(config_error)
    critical.extend(check_missing_required_files(vault, paths))
    critical.extend(check_unfilled_tokens(vault, exclude=exclude_output))
    critical.extend(check_broken_wikilinks(vault, md_index))

    warnings = []
    warnings.extend(check_stale_cops(vault, paths))
    warnings.extend(check_orphaned_inbox(vault, paths))

    info = []
    info.extend(check_session_scratch_size(vault, paths))
    info.extend(check_missing_cop_for_area(vault, paths))

    return {
        "vault": str(vault),
        "scanned_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "critical": critical,
        "warnings": warnings,
        "info": info,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Scan vault for hygiene issues.")
    p.add_argument("--vault", required=True, help="Absolute path to vault root")
    p.add_argument("--output", required=True, help="Path to write JSON findings")
    args = p.parse_args()

    vault_path = Path(args.vault)
    if not vault_path.exists():
        print(f"ERROR: Vault path not found: {vault_path}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output)
    findings = scan_vault(vault_path, exclude_output=output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        output_path.write_text(json.dumps(findings, indent=2))
    except OSError as e:
        print(f"ERROR: Could not write output file {output_path}: {e}", file=sys.stderr)
        sys.exit(1)
    print(args.output)


if __name__ == "__main__":
    main()
