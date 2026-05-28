# /dream

Weekly vault maintenance orchestrator. Runs memory-compact → inbox-triage → vault-prune → vault-hygiene in sequence, each step appending a structured YAML entry to a digest file. Enforces the PARA principle "ruthlessly archive" across all operational surfaces.

**Scheduled:** `0 22 * * 0` (Sunday 10 PM)

## Digest

Each step appends a structured YAML entry to `[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-dream.md`. The digest is created fresh per run (not appended across weeks).

```yaml
- step_id: {skill_name}
  verdict: applied  # applied | skipped | error
  files_moved: {N}
  files_skipped: {M}
  reason: "{summary of what happened}"
  duration_seconds: {elapsed}
```

If a step errors, log the error in the digest entry (`verdict: error`, `reason: "{error message}"`) and continue to the next step. Never halt mid-run.

## Execution

### Step 1: Memory Compact
- **Type:** [ai] + [deterministic]
- **Inputs:** `[PATHS.LOG]/Session Scratch/session-scratch.md`, `10_Command Center/[AGENT_NAME] Memory Bank.md`, COP Situation Logs
- **Outputs:** archived session scratch at `[PATHS.ARCHIVE]/Session_Scratch/{YYYY-MM-DD}.md`, reset session scratch, updated Memory Bank, digest entry
- **Depends on:** none

Invoke `/memory-compact` (command at `plugin/commands/memory-compact.md` — execute its workflow directly).

After completion, append digest entry:
```yaml
- step_id: memory-compact
  verdict: applied
  observations_routed: {N}
  sections_compacted: {M}
  reason: "{N} observations routed, {M} sections compacted, scratch archived and reset"
  duration_seconds: {elapsed}
```

### Step 2: Inbox Triage
- **Type:** [ai] + [deterministic]
- **Inputs:** `[PATHS.INBOX]/Inbox Tasks.md`, `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/`
- **Outputs:** triaged inbox items, archived completed items, digest entry
- **Depends on:** Step 1

Invoke `inbox-triage --auto`. Phases 1 and 2 run deterministically: inventory open/completed counts, archive all `[x]` tasks and their linked output files. Phase 3 (interactive triage) is skipped — no user is in the loop.

After completion, append digest entry:
```yaml
- step_id: inbox-triage
  verdict: applied
  completed_archived: {N}
  output_files_moved: {M}
  open_remaining: {K}
  reason: "{N} completed tasks archived, {M} output files moved, {K} open tasks remain (interactive triage skipped)"
  duration_seconds: {elapsed}
```

### Step 3: Vault Prune
- **Type:** [ai] + [deterministic]
- **Inputs:** active COPs (`[PATHS.PROJECTS]/`, `[PATHS.AREAS]/`), open tasks (`Inbox Tasks.md`), all operational surfaces
- **Outputs:** archived files in `[PATHS.ARCHIVE]/...`, `[PATHS.LOG]/Dream Logs/{date}-prune.md` (vault-prune's own digest), digest entry
- **Depends on:** Step 1 (memory-compact must archive scratch before vault-prune evaluates 7d retention), Step 2

Invoke `vault-prune --apply`.

vault-prune emits its own detailed digest at `[PATHS.LOG]/Dream Logs/{date}-prune.md`. The /dream digest gets a summary entry:
```yaml
- step_id: vault-prune
  verdict: applied
  files_moved: {N}
  files_skipped: {M}
  files_kept_relevant: {K}
  cop_entries_folded: {J}
  reason: "{N} stale + irrelevant archived, {K} stale + relevant kept, {J} COP entries folded"
  duration_seconds: {elapsed}
```

### Step 4: Vault Hygiene
- **Type:** [ai] + [deterministic]
- **Inputs:** `$VAULT` (all `.md` files for structural scan)
- **Outputs:** `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/vault-hygiene-{DATE}.md` (report), auto-fixed safe items, digest entry
- **Depends on:** Step 3 (run after archive moves to avoid flagging files that were just archived)

Invoke `vault-hygiene --apply`.

After completion, append digest entry:
```yaml
- step_id: vault-hygiene
  verdict: applied
  critical: {N}
  warnings: {M}
  info: {K}
  auto_fixed: {F}
  reason: "{N} critical, {M} warnings, {K} info, {F} auto-fixed"
  duration_seconds: {elapsed}
```

### Step 5: Write Dream Digest
- **Type:** [deterministic]
- **Inputs:** all digest entries from Steps 1-4
- **Outputs:** `[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-dream.md`
- **Depends on:** Step 4

Write the completed digest to `$VAULT/[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-dream.md`:

```markdown
---
type: agent_output
task: /dream
date: "YYYY-MM-DD"
status: success  # success | partial (if any step errored)
---

# Weekly Dream — YYYY-MM-DD

{YAML block with all step entries}

## Summary

- **Memory Compact:** {one-line summary}
- **Inbox Triage:** {one-line summary}
- **Vault Prune:** {one-line summary} (details: Dream Logs/{date}-prune.md)
- **Vault Hygiene:** {one-line summary} (details: [AGENT_NAME] Task Outputs/vault-hygiene-{date}.md)
```

### Step 6: Session Log
- **Type:** [deterministic]
- **Inputs:** digest summary
- **Outputs:** session-scratch entry
- **Depends on:** Step 5

Log per [session-logging convention](./../skills/_conventions/session-logging.md):

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) /dream complete — memory-compact ✓, inbox-triage ✓, vault-prune ({N} archived), vault-hygiene ({M} critical) → [PATHS.LOG]/Dream Logs/{date}-dream.md
```

## Notes

- This command replaces the previous `/dream` alias to `/memory-curate`. Memory curation is now handled by `/deep-dream` (monthly).
- `/dream` runs automatically every Sunday at 10 PM via the scheduled field.
- For manual invocation: `/dream` or "run weekly maintenance" or "dream".
- The digest file is the primary audit trail — scan it to verify what happened and reverse any unwanted actions.
- vault-prune emits its own detailed digest in addition to the summary entry in the /dream digest.

## Pulse Role

/dream orchestrates pulse skills (memory-compact) but is not itself a pulse skill — it does not produce or consume the aggregate signal package. See [pulse-pipeline convention](./../skills/_conventions/pulse-pipeline.md).
