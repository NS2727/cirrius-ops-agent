---
name: vault-prune
description: |
  Relevance-driven vault retention: evaluate stale files across operational surfaces (session scratch, task I/O, daily notes, COP situation logs) using a two-axis decision (age past retention window + relevance to active work), archive what's no longer load-bearing, and emit a structured digest.
  [AGENT_NAME] enforces the PARA principle "ruthlessly archive" without deleting anything — all moves go to [PATHS.ARCHIVE]/.
  Use when: (1) [USER_NAME] says "prune vault", "clean vault files", "archive stale files",
  (2) Invoked by /dream orchestrator weekly,
  (3) [USER_NAME] wants to review what's safe to archive.
triggers: ["/vault-prune", "prune vault", "clean vault files", "archive stale files"]
inputs:
  - "[PATHS.PROJECTS]/COP - *.md (active project COPs)"
  - "[PATHS.AREAS]/*/COP - *.md (active area COPs)"
  - "Inbox Tasks.md (open inbox tasks)"
  - "[PATHS.LOG]/Daily Notes/ (daily note files)"
  - "[PATHS.INBOX]/[AGENT_NAME] Task Outputs/ (agent task outputs)"
outputs:
  - "[PATHS.ARCHIVE]/Archived_Agent_Task_Outputs/ (archived task outputs >7d)"
  - "[PATHS.ARCHIVE]/Daily_Notes/{YYYY-MM}/ (archived daily notes >14d)"
  - "COP - {Name} - History.md (folded COP situation log entries >14d, via cop-fold)"
  - "[PATHS.LOG]/Dream Logs/{date}-prune.md (digest)"
---

Evaluate vault operational surfaces for stale files, check relevance against active work, and archive what's no longer load-bearing. Two-axis decision: age past surface-specific retention window AND relevance to active projects/areas/tasks.

**Reads:** `[PATHS.PROJECTS]/`, `[PATHS.AREAS]/`, `[PATHS.INBOX]/`, `[PATHS.LOG]/`, `[PATHS.COMMAND_CENTER]/Inbox Tasks.md`
**Writes:** `[PATHS.ARCHIVE]/...` (archived files), `[PATHS.LOG]/Dream Logs/{date}-prune.md` (digest)
**Archive paths:** `[PATHS.ARCHIVE]/Archived_Agent_Task_Outputs/`, `[PATHS.ARCHIVE]/Daily_Notes/{YYYY-MM}/`
**Idempotent:** Files already in `[PATHS.ARCHIVE]/` are not re-evaluated. Running twice is a no-op.

## Execution

### Step 0: Detect Mode
- **Type:** [deterministic]
- **Inputs:** CLI flags or invocation context
- **Outputs:** `mode` variable (`apply` | `dry-run` | `interactive`)
- **Depends on:** none

Parse invocation:
- `--apply` → apply mode (default when invoked by /dream orchestrator)
- `--dry-run` → preview mode, no file moves
- `--interactive` → per-file confirmation before each move
- No flag → default to `--dry-run`

### Step 1: Resolve Vault and Load Active Context
- **Type:** [deterministic]
- **Inputs:** filesystem
- **Outputs:** `$VAULT`, `active_cops[]`, `open_tasks[]`, `top3_priorities[]`
- **Depends on:** Step 0

1. Resolve vault root per [vault-path-resolution convention](./../_conventions/vault-path-resolution.md). Set `$VAULT`.
2. Glob `$VAULT/[PATHS.PROJECTS]/COP - *.md` + `$VAULT/[PATHS.AREAS]/*/COP - *.md` → `active_cops[]` (names + descriptions from frontmatter)
3. Read `$VAULT/[PATHS.COMMAND_CENTER]/Inbox Tasks.md` → `open_tasks[]` (open items)
5. Extract current `#top3` priorities from daily note or Memory Bank frontmatter if present

### Step 2: Scan Surfaces and Build Candidate List
- **Type:** [deterministic]
- **Inputs:** `$VAULT`, surface paths
- **Outputs:** `candidates[]` (file path, surface, age_days, past_window)
- **Depends on:** Step 1

Scan each surface and collect files past the retention window:

| Surface | Path Pattern | Window | Past-window rule |
|---------|-------------|--------|------------------|
| Task Outputs | `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/*` | 7d | File mtime > 7 days ago |
| Daily Notes | `[PATHS.LOG]/Daily Notes/*.md` | 14d | File date from filename > 14 days ago |
| COP Situation Log | `[PATHS.PROJECTS]/COP - *.md`, `[PATHS.AREAS]/*/COP - *.md` | 14d | Entries with `### YYYY-MM-DD` heading > 14 days ago (delegate to cop-fold) |

Skip files already in `[PATHS.ARCHIVE]/` (idempotent). Skip `Inbox Tasks.md` — it's a relevance source, not an archive subject.

### Step 3: Relevance Check
- **Type:** [ai]
- **Inputs:** `candidates[]`, `active_cops[]`, `open_tasks[]`, `top3_priorities[]`
- **Outputs:** `evaluated[]` (file path, relevant: bool, reason: string)
- **Depends on:** Step 1, Step 2

For each candidate past its retention window, determine relevance:

1. Read the candidate file content (truncate to first 2000 chars if large)
2. Compare against active context: COP names + descriptions, open task titles, #top3 priorities
3. Verdict: `relevant` (connects to active work) or `not_relevant` (no connection found)
4. Output: boolean + one-sentence reason

**Decision matrix:**

| Past window? | Relevant? | Action |
|-------------|-----------|--------|
| No | -- | Keep (not a candidate) |
| Yes | Yes | Keep; flag for promotion to canonical home if content is duplicated elsewhere |
| Yes | No | Archive to `[PATHS.ARCHIVE]/` with surface-appropriate path |
| Yes | Error | Keep; log "relevance-check-failed" in digest (fail safe) |

Cache verdicts per file content hash for this session — skip re-evaluation if hash matches a prior verdict.

See [relevance-check.md](./relevance-check.md) for the full relevance prompt specification.

### Step 4: COP Situation Log Fold
- **Type:** [ai] + [deterministic]
- **Inputs:** COP files with situation log entries >14d
- **Outputs:** updated COP files, sibling History.md files
- **Depends on:** Step 2

Delegate COP situation log compaction to cop-fold skill. For each COP with entries older than 14 days:
- Invoke `cop-fold` to keep last 14d of entries in-COP, fold older entries to `COP - {Name} - History.md`

### Step 5: Execute Archive Moves
- **Type:** [deterministic]
- **Inputs:** `evaluated[]` (filtered to not_relevant), `mode`
- **Outputs:** moved files in `[PATHS.ARCHIVE]/`, digest entries
- **Depends on:** Step 3, Step 4

For each file marked `not_relevant`:
- If `mode == dry-run`: log proposed move, skip
- If `mode == interactive`: prompt [USER_NAME] for confirmation per file
- If `mode == apply`: execute move

Archive destinations by surface:

| Surface | Archive Path |
|---------|-------------|
| Task Outputs | `[PATHS.ARCHIVE]/Archived_Agent_Task_Outputs/` |
| Daily Notes | `[PATHS.ARCHIVE]/Daily_Notes/{YYYY-MM}/` |

### Step 6: Write Digest
- **Type:** [deterministic]
- **Inputs:** all actions taken (moves, skips, promotions, errors)
- **Outputs:** `[PATHS.LOG]/Dream Logs/{date}-prune.md`
- **Depends on:** Step 5

Write digest to `$VAULT/[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-prune.md`:

```yaml
- step_id: vault-prune
  verdict: applied  # applied | dry-run | interactive
  files_moved: {N}
  files_skipped: {M}
  files_kept_relevant: {K}
  reason: "{N} stale + irrelevant archived, {K} stale + relevant kept"
  duration_seconds: {elapsed}
  surfaces:
    session_scratch: {moved}/{total_candidates}
    task_outputs: {moved}/{total_candidates}
    daily_notes: {moved}/{total_candidates}
    cop_situation_log: "{entries_folded} entries folded across {cop_count} COPs"
```

Below the YAML block, list every file moved with its age, relevance verdict, and reason.

If no candidates were found, emit digest with `files_moved: 0` — still create the file for audit trail.

### Step 7: Session Log
- **Type:** [deterministic]
- **Inputs:** action summary
- **Outputs:** session-scratch entry
- **Depends on:** Step 6

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Completed /vault-prune ({mode}) | {N} archived, {M} kept (relevant), {K} COP entries folded → [PATHS.LOG]/Dream Logs/{date}-prune.md
```

## Guardrails

- **Archive, never delete.** All file moves go to `[PATHS.ARCHIVE]/`. Nothing is permanently removed.
- **Never touch active COPs or Inbox Tasks.md.** These are the relevance source of truth, not archive subjects.
- **Memory Bank is out of scope.** Memory Bank retention is handled by `memory-curate`, not this skill.
- **Promote before archiving.** If a stale file contains signal not yet captured in its canonical home (COP, Memory Bank), flag it for promotion — do not archive signal that hasn't been preserved upstream.
- **One canonical home per fact.** If the same decision appears in session scratch, a daily note, and a COP, scratch and daily-note copies archive — the COP is the canonical home.
- **Digest is non-negotiable.** Every run — even zero-candidate runs — emits a digest file for audit trail.
- **Respect existing archive patterns.** Use the same destination paths that `memory-compact` and `inbox-triage` already use (see Archive Destinations table).
- **Cache relevance verdicts.** Hash file content and cache verdicts for the session to avoid redundant LLM calls.

## References

- [vault-path-resolution convention](./../_conventions/vault-path-resolution.md)
- [cop-context-loading convention](./../_conventions/cop-context-loading.md) — Protocol A for loading active COPs
- [session-logging convention](./../_conventions/session-logging.md)
- [relevance-check.md](./relevance-check.md) — relevance prompt specification
- Related: `cop-fold` — COP situation-log compaction (invoked by Step 4)
- Related: `memory-curate` — Memory Bank retention (separate scope)
- Related: `memory-compact` — session-scratch archive-and-reset (upstream of vault-prune)
