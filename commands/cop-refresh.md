---
description: "Refresh open COPs with yesterday's signal from email, calendar, vault files, dev repo commits, and session-scratch"
---

# /cop-refresh

Execute the `/cop-refresh` workflow in the cop-manager skill. Scans signal across all open COPs (or a single named COP), updates direct-write sections per the permissions model, and writes an aggregate summary consumed by the next morning's `/create-daily-note` job.

Runs nightly at 0:05 via a Claude Routine. Can be run manually any time.

## Target: $ARGUMENTS

- Empty → refresh all open COPs (default, nightly mode)
- A COP name (e.g., `Cirrius`, `RAISE`, `Rollo POC`) → refresh only that COP
- `week-ahead` → refresh all COPs and emit the expanded Monday summary format

## Process

See `plugin/skills/cop-manager/SKILL.md` → `## Workflow: /cop-refresh`.

Six phases:
1. Discover open COPs (glob + frontmatter filter)
2. Shared pre-scan (yesterday's email, today/tomorrow's calendar, last 24h vault file changes, last 24h dev repo commits, last 7d session-scratch — fetch once)
3. Build dispatch file → `00 INBOX/[AGENT_NAME] Task Outputs/cop-dispatch-{date}.md`
4. Fan-out per-COP refresh via `Explore` subagents (parallel batches of 3-4)
5. Lead synthesizes packets → COP edits (C&R rewrite + Situation Log + frontmatter stamp)
6. Aggregate summary + session-scratch entry

## Outputs

**Per-COP** (for every COP with signal in the window):
- **Situation Log** — new dated entry summarizing 24h signal
- **Conclusions & Recommendations** — REQUIRED: update `Last assessed: YYYY-MM-DD by [agent_name]` AND **rewrite** (not append) the Recommendation paragraph to reflect today's net state. Update the Overall health/status pill if it changed.
- Tasks, RFIs, Metrics, Running Estimate (Facts/Assumptions/Constraints), Dependencies, Resources & Links — only when signal warrants

**Per-COP** (for every COP with NO signal — `stamp_only`):
- Frontmatter only: `last_nightly_refresh`, `last_nightly_status: stamp_only`, `last_updated`
- No Situation Log entry; no C&R update

**Per-COP frontmatter fields stamped on every run:**
- `last_nightly_refresh` — ISO timestamp of this run
- `last_nightly_status` — `success` | `stamp_only` | `skipped` | `failed`
- `last_updated` — ISO date
- `updated_by: [agent_name]`

**Run-level:**
- Dispatch file (audit trail of signal routing per COP)
- Aggregate summary → `00 INBOX/[AGENT_NAME] Task Outputs/cop-refresh-{date}.md`
- Session-scratch entry

## Permissions

Only direct-write sections are modified. Proposed changes to Mission / End State / Critical Tasks / Decision Points are logged as `PROPOSED:` entries in the Situation Log and surfaced in the aggregate summary under `## Proposals Awaiting [USER_NAME]'s Review`. Never write directly to `propose` sections.

## Invocation Context

- **Routine:** 0:05 daily via Claude Routine
- **Interactive:** `/cop-refresh` (all), `/cop-refresh Cirrius` (one), `/cop-refresh week-ahead` (Monday summary)

## References

- [Aggregate Signal Package Schema](../skills/cop-manager/SKILL.md#reference-aggregate-signal-package-schema) — versioned frontmatter contract for the cop-refresh output file
