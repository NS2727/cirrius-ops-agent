#!/usr/bin/env python3
"""cirrius-doctor -- Diagnostic tool for Cirrius Ops Agent installations."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# ── ANSI colors ──────────────────────────────────────────────────────────────

GREEN = "\033[0;32m"
YELLOW = "\033[1;33m"
RED = "\033[0;31m"
NC = "\033[0m"

# ── Counters ─────────────────────────────────────────────────────────────────

pass_count = 0
warn_count = 0
fail_count = 0


def check_pass(msg: str) -> None:
    global pass_count
    print(f"  {GREEN}\u2713{NC} {msg}")
    pass_count += 1


def check_warn(msg: str, fix: str = "") -> None:
    global warn_count
    print(f"  {YELLOW}\u26a0{NC} {msg}")
    if fix:
        print(f"         Fix: {fix}")
    warn_count += 1


def check_fail(msg: str, fix: str = "") -> None:
    global fail_count
    print(f"  {RED}\u2717{NC} {msg}")
    if fix:
        print(f"         Fix: {fix}")
    fail_count += 1


# ── Path resolution ──────────────────────────────────────────────────────────

def _install_dir() -> Path:
    return Path.home() / ".cirrius-ops-agent"


def _find_config() -> tuple[Path | None, str]:
    """Return (config_path, vault_path) or (None, '')."""
    candidates = []
    env_vault = os.environ.get("CIRRIUS_VAULT_PATH", "")
    if env_vault:
        candidates.append(Path(env_vault).expanduser() / ".claude" / "cirrius-config.json")
    candidates.append(Path.home() / "CirriusVault" / ".claude" / "cirrius-config.json")
    for p in candidates:
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                vault = data.get("vault", {}).get("path", "")
                return p, vault
            except (json.JSONDecodeError, OSError):
                return p, ""
    return None, ""


# ── Helpers ──────────────────────────────────────────────────────────────────

def _cmd_exists(name: str) -> bool:
    return shutil.which(name) is not None


def _run_quiet(args: list[str], timeout: int = 15) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, capture_output=True, text=True, timeout=timeout,
    )


# ── Core checks ─────────────────────────────────────────────────────────────

def check_claude_cli() -> None:
    if _cmd_exists("claude"):
        check_pass("Claude CLI on PATH")
    else:
        check_fail("Claude CLI not on PATH",
                    "npm install -g @anthropic-ai/claude-code")


def check_claude_auth() -> None:
    if not _cmd_exists("claude"):
        return
    try:
        r = _run_quiet(["claude", "auth", "status"])
        authenticated = r.returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        authenticated = False
    if authenticated:
        check_pass("Claude CLI authenticated")
    else:
        check_fail("Claude CLI not authenticated", "claude login")


def check_cirrius_plugin() -> None:
    if not _cmd_exists("claude"):
        return
    try:
        r = _run_quiet(["claude", "plugin", "list"])
        installed = "cirrius" in (r.stdout or "").lower()
    except (subprocess.TimeoutExpired, OSError):
        installed = False
    if installed:
        check_pass("Cirrius plugin installed")
    else:
        check_fail("Cirrius plugin not installed",
                    "claude plugin install cirrius@cirrius-ops-agent --scope user")


def check_obsidian() -> None:
    if sys.platform == "darwin":
        if Path("/Applications/Obsidian.app").is_dir():
            check_pass("Obsidian installed")
        else:
            check_fail("Obsidian not installed", "brew install --cask obsidian")
    elif sys.platform == "win32":
        obsidian_found = _cmd_exists("obsidian") or (
            Path(os.environ.get("LOCALAPPDATA", "")) / "Obsidian" / "Obsidian.exe"
        ).is_file()
        if obsidian_found:
            check_pass("Obsidian installed")
        else:
            check_fail("Obsidian not installed", "winget install Obsidian.Obsidian")
    else:
        check_warn("Obsidian check skipped (unsupported platform)")


def check_vault(vault_path: str) -> str:
    """Return resolved vault path."""
    if vault_path and Path(vault_path).expanduser().is_dir():
        check_pass(f"Vault exists at {vault_path}")
        return vault_path
    fallback = Path.home() / "CirriusVault"
    if fallback.is_dir():
        check_pass(f"Vault exists at {fallback}")
        return str(fallback)
    check_fail("Vault not found", "cirrius-vault-init")
    return ""


def check_config_placeholders(config_file: Path | None) -> None:
    if config_file is None:
        default = Path.home() / "CirriusVault" / ".claude" / "cirrius-config.json"
        if default.is_file():
            config_file = default
        else:
            check_fail("cirrius-config.json not found", "cirrius-vault-init")
            return
    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError:
        check_fail("cirrius-config.json not readable", "cirrius-vault-init")
        return
    placeholders = ("YourFirstName", "YourAgentName", "YourFullName", "YourEmail", "YourRole")
    if any(p in content for p in placeholders):
        check_fail("cirrius-config.json has unfilled placeholders",
                    "cirrius-vault-init (re-run to personalize)")
    else:
        check_pass("cirrius-config.json has no unfilled placeholders")


def check_env_file(install_dir: Path) -> None:
    env_file = install_dir / ".env"
    if not env_file.is_file():
        check_fail(".env not found",
                    f"cp {install_dir}/.env.example {install_dir}/.env")
        return
    try:
        content = env_file.read_text(encoding="utf-8")
    except OSError:
        check_fail(".env not readable")
        return
    template_markers = (
        "yoursecuritytoken",
        "your-client-id.apps.googleusercontent.com",
        "your-client-secret",
    )
    if any(m in content for m in template_markers):
        check_warn(f".env has template placeholder values \u2014 edit {env_file}")
    else:
        check_pass(".env configured (no template placeholders)")


def check_plugin_cache_orphans() -> None:
    if sys.platform == "win32":
        cache_dir = Path(os.environ.get("LOCALAPPDATA", "")) / "Claude" / "plugins" / "cache"
    else:
        cache_dir = Path.home() / ".claude" / "plugins" / "cache"
    if not cache_dir.is_dir():
        check_pass("Plugin cache: no orphaned staging dirs")
        return
    orphans = [d for d in cache_dir.iterdir()
               if d.is_dir() and d.name.startswith("temp_local_")]
    if orphans:
        if sys.platform == "win32":
            fix = f'Remove-Item -Recurse -Force "{cache_dir}\\temp_local_*"'
        else:
            fix = f"rm -rf {cache_dir}/temp_local_*"
        check_warn(
            f"Plugin cache has {len(orphans)} orphaned staging dir(s) in {cache_dir}",
            fix,
        )
    else:
        check_pass("Plugin cache: no orphaned staging dirs")


def check_python_deps() -> None:
    try:
        r = _run_quiet([sys.executable, "-c", "import openpyxl, pypdf"])
        if r.returncode == 0:
            check_pass("Python skill deps importable (openpyxl, pypdf)")
        else:
            install_dir = _install_dir()
            check_fail("Python skill deps missing",
                        f"pip3 install -r {install_dir}/setup/requirements.txt")
    except (subprocess.TimeoutExpired, OSError):
        check_fail("Python skill deps missing")


def check_gh_cli() -> None:
    if not _cmd_exists("gh"):
        fix = "winget install GitHub.cli" if sys.platform == "win32" else "brew install gh"
        check_fail("GitHub CLI (gh) not on PATH", fix)
        return
    try:
        r = _run_quiet(["gh", "auth", "status"])
        authenticated = r.returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        authenticated = False
    if authenticated:
        check_pass("GitHub CLI installed and authenticated")
    else:
        check_fail("GitHub CLI not authenticated", "gh auth login")


# ── Optional integration checks ─────────────────────────────────────────────

def check_clickup_mcp(install_dir: Path) -> None:
    mcp_list = ""
    if _cmd_exists("claude"):
        try:
            r = _run_quiet(["claude", "mcp", "list"], timeout=5)
            mcp_list = r.stdout or ""
        except (subprocess.TimeoutExpired, OSError):
            pass
    mcp_lower = mcp_list.lower()
    if "claude_ai_clickup" in mcp_lower or "claude.ai clickup" in mcp_lower:
        check_pass("ClickUp connected (claude.ai connector)")
        return
    if "clickup" in mcp_lower:
        check_pass("ClickUp MCP configured (standalone)")
        return
    check_warn("ClickUp not configured (optional) — connect via claude.ai settings or see setup/mcp-setup.md")


def check_google_workspace(install_dir: Path) -> None:
    # Tier 1: OAuth app configured in .env (prerequisite for cirrius-google connect)
    env_file = install_dir / ".env"
    client_id_configured = False
    if env_file.is_file():
        try:
            content = env_file.read_text(encoding="utf-8")
            if ("GOOGLE_OAUTH_CLIENT_ID=" in content
                    and "your-client-id.apps.googleusercontent.com" not in content):
                client_id_configured = True
        except OSError:
            pass

    if not client_id_configured:
        check_warn(
            "Google Workspace not configured (optional)",
            "Set GOOGLE_OAUTH_CLIENT_ID / GOOGLE_OAUTH_CLIENT_SECRET in .env, then run: cirrius-google connect",
        )
        return

    # Tier 2: At least one account registered in cirrius-google accounts.json
    accounts_json = Path.home() / ".cirrius-ops-agent" / "gws" / "accounts.json"
    accounts = []
    if accounts_json.is_file():
        try:
            accounts = json.loads(accounts_json.read_text(encoding="utf-8")).get("accounts", [])
        except (json.JSONDecodeError, OSError):
            pass

    if not accounts:
        check_warn(
            "Google Workspace OAuth app configured but no accounts connected",
            "Run: cirrius-google connect --label Cirrius",
        )
        return

    # Tier 3: Default account's credentials file exists on disk
    default = next((a for a in accounts if a.get("is_default")), accounts[0])
    creds_path = Path(default.get("credentials_path", ""))
    if not creds_path.is_file():
        check_warn(
            "Google Workspace account registered but credentials file missing",
            f"Run: cirrius-google remove {default.get('id', '')} && cirrius-google connect --label Cirrius",
        )
        return

    check_pass(f"Google Workspace connected ({len(accounts)} account(s))")


def check_harvest_1password() -> None:
    if not _cmd_exists("op"):
        check_warn("1Password CLI (op) not on PATH \u2014 Harvest credentials will fall back to env vars")
        return
    try:
        r = _run_quiet(["op", "read", "op://Cirrius Agent Services/Harvest/api_token"])
        if r.returncode == 0:
            check_pass("Harvest credentials accessible via 1Password")
        else:
            check_warn(
                "Harvest vault item not found or 1Password locked (optional \u2014 env var fallback active)",
                "create 'Harvest' item in 'Cirrius Agent Services' 1Password vault\n"
                "         with fields: api_token, account_id",
            )
    except (subprocess.TimeoutExpired, OSError):
        check_warn("Harvest vault item not found or 1Password locked (optional)")


def check_1password_cli_integration() -> None:
    """Verify 1Password desktop CLI integration is active."""
    if not _cmd_exists("op"):
        check_warn(
            "1Password CLI (op) not on PATH",
            "brew install 1password-cli (macOS) / winget install AgileBits.1Password.CLI (Windows)",
        )
        return
    try:
        r = _run_quiet(["op", "account", "list"], timeout=5)
        if r.returncode == 0 and (r.stdout or "").strip():
            check_pass("1Password desktop CLI integration active")
        else:
            check_warn(
                "1Password desktop CLI integration not active",
                "1Password → Settings → Developer → Enable desktop app integration",
            )
    except (subprocess.TimeoutExpired, OSError):
        check_warn("1Password CLI integration status unknown (op account list timed out)")


def check_salesforce_sf() -> None:
    if not _cmd_exists("sf"):
        fix = "brew install salesforce/cli/sf (macOS) / npm i -g @salesforce/cli (Windows)"
        check_warn("Salesforce CLI (sf) not on PATH (optional)", fix)
        return
    check_pass("Salesforce CLI (sf) on PATH")
    try:
        r = _run_quiet(["sf", "org", "list", "--json"])
        data = json.loads(r.stdout or "{}")
        result = data.get("result", {})
        org_count = len(result.get("nonScratchOrgs", []) + result.get("scratchOrgs", []))
    except (json.JSONDecodeError, subprocess.TimeoutExpired, OSError):
        org_count = 0
    if org_count > 0:
        check_pass(f"Salesforce CLI authenticated ({org_count} org(s))")
    else:
        check_warn("Salesforce CLI: no authenticated orgs (optional)",
                    "sf org login web --alias cirrius-prod --set-default")


# ── Main ─────────────────────────────────────────────────────────────────────

def _print_summary() -> None:
    print()
    print("\u2500" * 45)
    print(f"  {GREEN}\u2713 {pass_count} passed{NC}   "
          f"{YELLOW}\u26a0 {warn_count} warnings{NC}   "
          f"{RED}\u2717 {fail_count} failed{NC}")
    print("\u2500" * 45)
    print()


def main() -> int:
    global pass_count, warn_count, fail_count
    pass_count = warn_count = fail_count = 0

    # Kept for --help / unknown-flag handling; no flags remain in v3.
    argparse.ArgumentParser(
        prog="cirrius-doctor",
        description="Diagnose a Cirrius Ops Agent installation.",
    ).parse_args()

    config_file, vault_path = _find_config()
    install_dir = _install_dir()

    print()
    print("  \u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557")
    print("  \u2551        Cirrius Doctor \u2014 Health Check       \u2551")
    print("  \u255a\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255d")
    print()

    # ── Core ─────────────────────────────────────────────────────────────────
    print("Core:")
    check_claude_cli()
    check_claude_auth()
    check_cirrius_plugin()
    check_obsidian()
    vault_path = check_vault(vault_path)
    check_config_placeholders(config_file)
    check_env_file(install_dir)
    check_plugin_cache_orphans()
    check_python_deps()
    check_gh_cli()

    # ── Optional integrations ────────────────────────────────────────────────
    print()
    print("Optional integrations:")
    check_clickup_mcp(install_dir)
    check_google_workspace(install_dir)
    check_1password_cli_integration()
    check_harvest_1password()
    check_salesforce_sf()

    _print_summary()
    return 1 if fail_count > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
