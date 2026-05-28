# /memory-compact

Run memory compaction independently without the full weekly review workflow.

## When to Use

- Mid-week when session scratch is getting long
- Before a long break or vacation
- After intensive multi-day work sessions
- When [USER_NAME] says "compact memory" or "save observations"

## INPUT

1. **Session Scratch:** `[PATHS.LOG]/Session Scratch/session-scratch.md` (all observations)
2. **Memory Bank:** `[PATHS.COMMAND_CENTER]/[AGENT_NAME] Memory Bank.md` (for dedup + `last_compacted` date)
3. **COP Situation Logs:** All COPs in `[PATHS.AREAS]/` and `[PATHS.PROJECTS]/` — Situation Log entries since `last_compacted` date in Memory Bank frontmatter

## PROCESS

### 1. Parse Session Scratch

Extract observations by type:
- `FRICTION` — Multi-step tasks that could be simpler
- `PATTERN` — Repeated requests across sessions
- `GAP` — Capability limitations or workarounds
- `IDEA` — New skill, command, or MCP suggestions
- `PREFERENCE` — User preference learned
- `ACTION` — Task completed, file created/modified
- `DECISION` — Decision made by user or agent

### 2. Extract Context from COP Situation Logs

Read each COP in `[PATHS.AREAS]/` and `[PATHS.PROJECTS]/`. Collect Situation Log entries dated after the `last_compacted` date from Memory Bank frontmatter. These entries capture project decisions, blockers, people interactions, and technical choices that occurred since the last compact run.

If `last_compacted` is `YYYY-MM-DD` (unset), read the last 7 days of entries as a bootstrap window.

### 3. Deduplicate

*These rules are applied in Step 4 — only to USER-STYLE and AGENT-META observations before writing to Memory Bank.*

- Skip exact duplicates
- Update counts for similar entries
- Add net new items with date

### 4. Classify and Route Each Observation

For each observation extracted from **session-scratch**, classify and route (COP Situation Log entries from Step 2 serve as the cross-reference corpus for gap detection only — they are not independently routed):

| Class | Criteria | Destination |
|-------|----------|-------------|
| **PROJECT-SPECIFIC** | References a specific in-flight project/area slug or COP name | Skip Memory Bank. If observation not present in any COP Situation Log: flag as "COP Refresh capture gap" in compact summary |
| **PERSON-SPECIFIC** | References a specific person matching a name/email in `[PATHS.RESOURCES]/People/` | Propose update to `[PATHS.RESOURCES]/People/{name}.md` in compact summary — do NOT auto-apply |
| **USER-STYLE** | User preference, communication style, or workflow pattern (not project-tied) | Write to Memory Bank → Contextual Memory (User Preferences or Workflow Patterns) |
| **AGENT-META** | Friction with tools, capability gap, idea, or recommendation | Write to Memory Bank → Self-Improvement Log (Friction Points or Feature Gaps) |
| **UNCLASSIFIABLE** | Does not fit cleanly into any class | Surface in compact summary for user review — do NOT default to Memory Bank |

Apply deduplication (Step 3 rules) only to USER-STYLE and AGENT-META observations before writing to Memory Bank.

### 5. Layered Compaction

After routing new observations into Memory Bank sections, check each variable-growth section for size:

- **Threshold:** If a section has ≥ 20 entries, compact the oldest 10 into a single rollup entry.
- **Rollup format:** `[{start-date} – {end-date}] Summary of {N} items: {synthesis}`
- **Sections subject to compaction:** User Preferences, Technical Decisions, Workflow Patterns, Friction Points Observed, Feature Gap Ideas
- **Sections exempt from compaction:** Pending Recommendations, Implemented Improvements (these are actionable queues, not logs)
- **Config knobs (read from Memory Bank frontmatter if present, else use defaults):**
  - `compact_threshold` (default: 20 entries)
  - `compact_batch` (default: oldest 10)

### 6. Archive Then Reset Session Scratch

1. **Archive:** Write the full current contents of `[PATHS.LOG]/Session Scratch/session-scratch.md` (observations section — everything after `<!-- Observations below this line -->`) to `[PATHS.ARCHIVE]/Session_Scratch/{YYYY-MM-DD}.md`, where the date is today's date (the compact run date). Preserve all content exactly. If a file for today already exists (re-run scenario), append to it with a `---` separator.
2. **Reset:** Overwrite session-scratch with the empty template:

```markdown
---
type: session_scratch
description: "Real-time observations from [AGENT_NAME] sessions. Processed during weekly compaction."
---

# Session Scratch

> [AGENT_NAME] appends observations here during sessions. Processed weekly into Memory Bank.

---

<!-- Observations below this line -->
```

### 7. Update last_compacted

Update the `last_compacted` field in `[PATHS.COMMAND_CENTER]/[AGENT_NAME] Memory Bank.md` frontmatter to today's date (ISO format: `YYYY-MM-DD`).

## OUTPUT

1. **Updated Memory Bank** — new USER-STYLE and AGENT-META observations appended; oversized sections compacted
2. **Archived Session Scratch** — full observations written to `[PATHS.ARCHIVE]/Session_Scratch/{YYYY-MM-DD}.md`
3. **Reset Session Scratch** — restored to empty template
4. **Updated `last_compacted`** — Memory Bank frontmatter date updated to today
5. **Compact Summary** — routing breakdown, COP gap flags, people-note proposals, unclassifiables

## Summary Format

```
**Memory Compaction Complete**

📥 **Sources Read:**
- [X] observations from session scratch
- [Y] COP Situation Log entries since {last_compacted}

🔀 **Routing Results:**
- USER-STYLE → Memory Bank Contextual: [X]
- AGENT-META → Memory Bank Self-Improvement: [Y]
- PROJECT-SPECIFIC skipped (COP gap flags: [Z])
- PERSON-SPECIFIC proposed: [N]
- UNCLASSIFIABLE — needs review: [M]

📦 **Layered Compaction:**
- [Section name] compacted: oldest [N] → 1 rollup entry
(or "No sections exceeded threshold")

🗄️ **Archived:** [PATHS.ARCHIVE]/Session_Scratch/{date}.md
✅ last_compacted updated to {date}
```

{If COP gap flags > 0:}
> ⚠️ **COP Refresh capture gaps:** The following observations were project-specific but not found in any COP Situation Log:
> - [observation summary]

{If people proposals > 0:}
> 📋 **People note proposals:**
> - [{person}] — {proposed update summary}

{If unclassifiables > 0:}
> ❓ **Needs your review (unclassifiable):**
> - [observation text]

## Orchestrator Integration

- **Archive-on-pass guarantee:** Every invocation archives session-scratch observations to `[PATHS.ARCHIVE]/Session_Scratch/{YYYY-MM-DD}.md` and resets the scratch file (Step 6). This is not optional — the archive-then-reset is atomic per run.
- `/dream` orchestrator invokes `/memory-compact` as Step 1 before `vault-prune` runs its 7d retention window on archived scratch files.
- Safe to invoke multiple times per day — re-runs append to the existing archive file for that date with a `---` separator.

## Notes

- This is Phase 1 only from the weekly review
- Does NOT create weekly review note
- Use when you want to preserve observations without full review
- Routing architecture and rationale: [ADR-002 — Memory Routing Architecture](../../docs/architecture/ADR-002-memory-routing.md)

## Pulse Role

See [pulse-pipeline convention](./../skills/_conventions/pulse-pipeline.md).
