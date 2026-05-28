---
description: "Run cirrius-doctor health check and diagnose failures in-context"
---

# /cirrius:doctor

Run the `cirrius-doctor` diagnostic and surface structured results with log tails for failures.

## Context

**Diagnostic CLI:** `cirrius-doctor` (exits 0 on success, 1 on any failure)
**Log directory:** `~/.cirrius-ops-agent/logs/`

**Log mapping for failures:**

| Service | Log file |
|---------|----------|
| Core checks (CLI, auth, plugin, Obsidian, vault, config, deps) | No log — use the inline fix hint |

## Process

1. **Run the diagnostic** — execute `cirrius-doctor` via Bash. Capture stdout and stderr. The command may exit non-zero; capture output regardless of exit code.

2. **Parse the output** — collect every line containing `✓`, `⚠`, or `✗`. For each warning or failure, capture the next line if it starts with `Fix:`.

3. **Report results by path:**
   - **All green** — report: `Doctor: ✓ N passed, 0 warnings, 0 failures` — done.
   - **Warnings only** — list each `⚠` line with its fix hint. No log tailing needed.
   - **Any failures** — for each `✗` line:
     - Show the failure and its inline fix hint

4. **Offer remediation** — after the summary, ask: "Would you like me to attempt automated fixes for the failures above?" Do **NOT** fix anything without explicit user confirmation.

## Output Format

```
**Doctor Results**

{structured list of ✓ / ⚠ / ✗ results}

{for each failure with a relevant log: fenced block with last 20 lines}

Would you like me to attempt automated fixes for the failures above?
```
