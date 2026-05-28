# /deep-dream

Monthly deep vault maintenance orchestrator. Runs memory-curate → daily note rollup → deep COP situation-log fold in sequence, each step appending a structured YAML entry to a digest file. Handles the deeper, less-frequent maintenance that `/dream` (weekly) doesn't cover.

**Scheduled:** `0 22 1-7 * 0` (first Sunday of month, 10 PM)

## Digest

Each step appends a structured YAML entry to `[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-deep-dream.md`. The digest is created fresh per run (not appended across months).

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

### Step 1: Memory Curate
- **Type:** [ai] + [deterministic]
- **Inputs:** `[PATHS.COMMAND_CENTER]/[AGENT_NAME] Memory Bank.md`, `[PATHS.RESOURCES]/People/`, `[PATHS.PROJECTS]/COP - *.md`, `[PATHS.AREAS]/*/COP - *.md`, `Inbox Tasks.md`
- **Outputs:** pruned Memory Bank, `[PATHS.ARCHIVE]/Memory_Bank/{YYYY-MM}.md`, digest entry
- **Depends on:** none

Invoke `memory-curate --apply`.

Runs all four phases (mis-home audit, decay audit with relevance check, theme rollup, archive) in auto-confirm mode. Tightened defaults: 2-month pending decay, 4-month implemented decay. Entries referencing active COPs/tasks are kept regardless of age.

After completion, append digest entry:
```yaml
- step_id: memory-curate
  verdict: applied
  entries_moved: {N}
  entries_rolled_up: {M}
  entries_kept_relevant: {K}
  reason: "Phase 1: {N1} mis-homed, Phase 2: {N2} decayed, Phase 3: {N3} rolled up, {K} kept (relevant to active work)"
  duration_seconds: {elapsed}
```

### Step 2: Daily Note Rollup
- **Type:** [ai] + [deterministic]
- **Inputs:** `[PATHS.LOG]/Daily Notes/*.md` (files >14 days old)
- **Outputs:** `[PATHS.LOG]/Daily Notes/{YYYY}-W{WW} - Weekly Summary.md` (per ISO week), `[PATHS.ARCHIVE]/Daily_Notes/{YYYY-MM}/` (archived raw files), digest entry
- **Depends on:** none

Process daily notes older than 14 days:

1. **[deterministic]** Glob `$VAULT/[PATHS.LOG]/Daily Notes/YYYY-MM-DD - Daily Note.md`, filter to files with date >14 days ago
2. **[deterministic]** Group filtered files by ISO week number (`{YYYY}-W{WW}`)
3. **[ai]** For each week group, synthesize a weekly summary: key decisions, blockers resolved, accomplishments, recurring themes. Write to `$VAULT/[PATHS.LOG]/Daily Notes/{YYYY}-W{WW} - Weekly Summary.md`
4. **[deterministic]** Move raw daily note files to `$VAULT/[PATHS.ARCHIVE]/Daily_Notes/{YYYY-MM}/`

Weekly summary format:
```markdown
---
type: weekly_summary
week: "YYYY-W{WW}"
dates: "YYYY-MM-DD to YYYY-MM-DD"
source_count: {N}
---

# Weekly Summary — {YYYY}-W{WW}

## Key Decisions
- {decision 1}
- {decision 2}

## Accomplished
- {accomplishment 1}

## Blockers & Resolutions
- {blocker → resolution}

## Recurring Themes
- {theme}
```

If a weekly summary file already exists (re-run), skip that week group (idempotent).

After completion, append digest entry:
```yaml
- step_id: daily-note-rollup
  verdict: applied
  weeks_summarized: {N}
  files_archived: {M}
  files_skipped: {K}
  reason: "{N} weeks summarized from {M} daily notes, {K} already processed"
  duration_seconds: {elapsed}
```

### Step 3: Deep COP Situation-Log Fold
- **Type:** [ai] + [deterministic]
- **Inputs:** `[PATHS.PROJECTS]/COP - *.md`, `[PATHS.AREAS]/*/COP - *.md`
- **Outputs:** updated COP files, sibling `COP - {Name} - History.md` files, digest entry
- **Depends on:** none

Invoke `cop-fold --depth 90`.

cop-fold will:
1. Fold entries older than 90 days from COP into History (standard fold with deeper window)
2. Consolidate History compaction blocks older than 90 days into quarterly summary blocks (Step 4b)

This is a deeper compaction than the standard 14-day fold that `/dream` triggers via `vault-prune`.

After completion, append digest entry:
```yaml
- step_id: deep-cop-fold
  verdict: applied
  cops_processed: {N}
  entries_folded: {M}
  quarterly_summaries_created: {K}
  reason: "{M} entries folded across {N} COPs, {K} quarterly summaries created"
  duration_seconds: {elapsed}
```

### Step 4: Write Deep Dream Digest
- **Type:** [deterministic]
- **Inputs:** all digest entries from Steps 1-3
- **Outputs:** `[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-deep-dream.md`
- **Depends on:** Steps 1, 2, 3

Write the completed digest to `$VAULT/[PATHS.LOG]/Dream Logs/{YYYY-MM-DD}-deep-dream.md`:

```markdown
---
type: agent_output
task: /deep-dream
date: "YYYY-MM-DD"
status: success  # success | partial (if any step errored)
---

# Monthly Deep Dream — YYYY-MM-DD

{YAML block with all step entries}

## Summary

- **Memory Curate:** {one-line summary}
- **Daily Note Rollup:** {one-line summary}
- **Deep COP Fold:** {one-line summary}
```

### Step 5: Session Log
- **Type:** [deterministic]
- **Inputs:** digest summary
- **Outputs:** session-scratch entry
- **Depends on:** Step 4

Log per [session-logging convention](./../skills/_conventions/session-logging.md):

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) /deep-dream complete — memory-curate ({N} archived), daily-rollup ({M} weeks), deep-cop-fold ({K} entries) → [PATHS.LOG]/Dream Logs/{date}-deep-dream.md
```

## Notes

- `/deep-dream` handles deeper, less-frequent maintenance. `/dream` handles weekly operations.
- Memory Bank retention is exclusively in `/deep-dream` (via `memory-curate --apply`), not in `/dream`.
- Daily note rollup promotes signal (weekly summaries) before archiving raw material — the "promote before archiving" principle.
- Deep COP fold at 90d is in addition to the standard 14d fold that happens weekly via `/dream` → `vault-prune` → `cop-fold`.
- For manual invocation: `/deep-dream` or "run monthly maintenance" or "deep dream".

## Pulse Role

/deep-dream orchestrates pulse skills (memory-curate) but is not itself a pulse skill — it does not produce or consume the aggregate signal package. See [pulse-pipeline convention](./../skills/_conventions/pulse-pipeline.md).
