---
name: vault-hygiene
description: |
  Audit [USER_NAME]'s vault for structural health issues: stale frontmatter, orphaned inbox files, broken wikilinks, missing required files, COP drift, and unfilled placeholder tokens.
  [AGENT_NAME] generates a tiered (critical / warning / info) report with actionable remediation steps.
  Supports --apply (default, auto-fixes safe items), --dry-run (report-only preview).
  Scope: structural integrity only. Retention and volume management is handled by vault-prune, not this skill.
  Use when: (1) [USER_NAME] says "vault hygiene", "audit vault", "check vault health",
  (2) Weekly scheduled run (Sunday at 10 PM) for proactive vault health monitoring,
  (3) [USER_NAME] wants to find and fix structural issues in the vault,
  (4) Invoked by /dream orchestrator weekly as Step 4.
triggers: ["vault hygiene", "audit vault", "vault health", "check vault", "clean vault", "vault doctor"]
inputs: []
outputs: ["[PATHS.INBOX]/[AGENT_NAME] Task Outputs/vault-hygiene-{DATE}.md"]
---

Audit vault structural health. Scope: **structural integrity only** — stale frontmatter, orphaned inbox files, broken wikilinks, missing required files, COP drift, unfilled placeholder tokens. Retention and volume management is handled by `vault-prune`, not this skill.

**Reads:** `$VAULT` (all `.md` files for structural scan), `.claude/cirrius-config.json` (identity config)
**Writes:** `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/vault-hygiene-{DATE}.md` (report), in-place fixes for safe auto-fix items (--apply mode only)
**Archive paths:** none (structural-only — no file moves)
**Idempotent:** Running twice is a no-op — auto-fixes are safe to re-apply, and the report overwrites the same-day file.

## Execution

### Step 0: Detect Mode
- **Type:** [deterministic]
- **Inputs:** CLI flags or invocation context
- **Outputs:** `mode` variable (`apply` | `dry-run`)
- **Depends on:** none

Parse invocation:
- `--apply` → apply mode: run scan, auto-fix safe items (orphaned inbox refs, missing required frontmatter fields where safe), write report (default)
- `--dry-run` → preview mode: run scan, write report only, no auto-fixes
- No flag → default to `--apply`

Safe auto-fixes (applied in `--apply` mode):
- Orphaned `[PATHS.INBOX]/` file references → update index
- Missing required frontmatter fields where a safe default exists (e.g., `updated_by`, `last_updated`)

Unsafe items (never auto-fixed, report-only regardless of mode):
- Broken wikilinks (may be intentional forward references)
- Unfilled placeholder tokens (require manual input)
- COP drift (requires user judgment)
- Stale frontmatter dates (may need context)

### Step 1: Resolve Vault and Load Config
- **Type:** [deterministic]
- **Inputs:** filesystem
- **Outputs:** `$VAULT`, `agent_name`, `agent_name_lowercase`
- **Depends on:** Step 0

1. Resolve vault root per [vault-path-resolution convention](./../_conventions/vault-path-resolution.md). Set `$VAULT`.
2. Load identity config: read `$VAULT/.claude/cirrius-config.json`. Extract `agent.name` (for output path), `agent.name_lowercase` (for file naming).

### Step 2: Run Scanner
- **Type:** [deterministic]
- **Inputs:** `$VAULT`
- **Outputs:** `findings{}` (JSON with critical/warning/info arrays)
- **Depends on:** Step 1

```
python3 plugin/skills/vault-hygiene/scripts/scan_vault.py \
  --vault "$VAULT" \
  --output /tmp/vault-hygiene-findings.json
```

Read output JSON.

### Step 3: Apply Safe Auto-Fixes
- **Type:** [deterministic]
- **Inputs:** `findings{}`, `mode`
- **Outputs:** list of applied fixes, updated `findings{}` (fixed items marked as resolved)
- **Depends on:** Step 2

If `mode == apply`:
- For each finding tagged as `auto_fixable: true` in scanner output, apply the fix
- Track applied fixes for the report

If `mode == dry-run`:
- Skip all fixes
- Tag fixable findings as "would fix in --apply mode" in report

### Step 4: Synthesize Report
- **Type:** [ai]
- **Inputs:** `findings{}`, applied fixes list
- **Outputs:** tiered report content
- **Depends on:** Step 3

Synthesize findings into a tiered report:
- **Critical** — Must-fix issues that will break downstream skills
- **Warnings** — Drift that should be addressed soon
- **Info** — Low-priority hygiene items

For each finding, provide:
- File path (relative to vault root)
- What was found
- Status: `fixed` (auto-fixed in this run) or `open` (requires manual action)
- Recommended remediation step (concise; 1 sentence, copy-pasteable command when possible)

### Step 5: Write Report
- **Type:** [deterministic]
- **Inputs:** tiered report content
- **Outputs:** `$VAULT/[PATHS.INBOX]/[AGENT_NAME] Task Outputs/vault-hygiene-YYYY-MM-DD.md`
- **Depends on:** Step 4

Write report to `$VAULT/[PATHS.INBOX]/[AGENT_NAME] Task Outputs/vault-hygiene-YYYY-MM-DD.md`.

Report format:
```
---
type: agent_output
task: /vault-hygiene
date: "YYYY-MM-DD"
mode: apply  # or dry-run
critical_count: N
warning_count: M
info_count: K
auto_fixed_count: F
---

# Vault Hygiene Report — YYYY-MM-DD

**Summary:** N critical · M warnings · K info · F auto-fixed
**Mode:** --apply / --dry-run

## Critical (fix before next COP refresh)
...findings table...

## Warnings
...findings table...

## Info
...findings table...

## Auto-Fixed This Run
...list of fixes applied (--apply mode) or "would fix" (--dry-run mode)...

## Scan Metadata
- Vault: [vault path]
- Mode: --apply / --dry-run
- Scanned: YYYY-MM-DDTHH:MM:SS
```

### Step 6: Session Log
- **Type:** [deterministic]
- **Inputs:** action summary
- **Outputs:** session-scratch entry
- **Depends on:** Step 5

Log to session-scratch per [session-logging convention](./../_conventions/session-logging.md):
```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) vault-hygiene scan complete ({mode}) — [N] critical, [M] warnings, [K] info, [F] auto-fixed
```
For each critical token finding also log:
```
[YYYY-MM-DD HH:MM] GAP Placeholder token found unfilled in [file] | [token] — requires manual fix
```

### Step 7: Report to User
- **Type:** [ai]
- **Inputs:** report summary
- **Outputs:** in-conversation summary
- **Depends on:** Step 6

Report summary to [USER_NAME] in-conversation with the top critical items called out.

## Guardrails

- **Structural scope only.** This skill audits structural health (frontmatter, links, required files, tokens, COP drift). Retention, volume, and archival are handled by `vault-prune` — do NOT flag files as "stale" or suggest archiving.
- **Safe auto-fixes only.** In `--apply` mode, only fix items where the correct action is unambiguous (orphaned refs, missing default fields). Never auto-fix broken wikilinks, unfilled placeholders, or COP drift.
- **Token scanning skips the report file itself.** The output file will contain token strings as examples; do not flag it.
- **Wikilink false-positive suppression.** Obsidian resolves links by shortest unambiguous match. Only flag a link as broken if no `.md` file in the vault matches the link target (case-insensitive, ignoring path, alias `|`, and anchor `#`).
- **Duplicate detection is not implemented.** Do not attempt to detect duplicate notes — semantic matching is out of scope and requires LLM inference with high false-positive risk.
- **COP stale threshold.** Default `review_cycle` if frontmatter is missing: 7 days. Do not flag a COP as stale if `last_updated` is missing (only flag if explicitly set and past threshold).

## References

- [session-logging convention](./../_conventions/session-logging.md)
- [vault-path-resolution convention](./../_conventions/vault-path-resolution.md)
- [personalization convention](./../_conventions/personalization.md) — token registry
- Related: `vault-prune` — retention and volume management (separate scope from structural hygiene)
