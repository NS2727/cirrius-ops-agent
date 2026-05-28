---
name: memory-curate
description: |
  Periodic Memory Bank audit: mis-home detection, decay scoring, theme rollup, and archive.
  [AGENT_NAME] reviews memory entries for staleness, consolidates redundant themes, prunes decayed entries, and writes an archive snapshot.
  Use when: (1) [USER_NAME] says "curate memory", "audit memory bank", "prune memory",
  (2) Periodic audit to keep [AGENT_NAME]'s Memory Bank healthy and accurate,
  (3) Invoked by /deep-dream orchestrator monthly with --apply.
triggers: ["/memory-curate", "curate memory", "audit memory bank", "prune memory bank"]
inputs:
  - "10_Command Center/[AGENT_NAME] Memory Bank.md"
  - "40_Resources/People/ (index)"
  - "20_Projects/ and 30_Areas/ (COP slug list)"
outputs:
  - "10_Command Center/[AGENT_NAME] Memory Bank.md (pruned)"
  - "70_Archive/Memory_Bank/{YYYY-MM}.md"
  - "Session output (dry-run report only)"
---

Operates ON the Memory Bank itself — not on incoming signal. Four phases: mis-home audit, decay audit, theme rollup, archive. Mode determines confirmation behavior.

**Reads:** `10_Command Center/[AGENT_NAME] Memory Bank.md`, `40_Resources/People/*.md`, `20_Projects/COP - *.md`, `30_Areas/*/COP - *.md`, `Inbox Tasks.md`
**Writes:** `10_Command Center/[AGENT_NAME] Memory Bank.md` (pruned), `70_Archive/Memory_Bank/{YYYY-MM}.md`
**Archive paths:** `70_Archive/Memory_Bank/{YYYY-MM}.md`
**Idempotent:** Entries already archived (present in `70_Archive/Memory_Bank/`) are not re-evaluated. Running twice is a no-op.

## Execution

### Step 0: Detect Mode
- **Type:** [deterministic]
- **Inputs:** CLI flags, invocation context, `CIRRIUS_NON_INTERACTIVE` env var
- **Outputs:** `mode` variable (`apply` | `dry-run` | `interactive`)
- **Depends on:** none

Parse invocation:
- `--apply` → apply mode: run all four phases, auto-confirm all proposed actions (default when invoked by /deep-dream orchestrator)
- `--dry-run` → report-only mode: run `audit.py --mode all`, format report, present to user, STOP (no mutations)
- `--interactive` → per-entry confirmation for all phases (existing behavior)
- No flag → default to `--interactive`

### Step 1: Read Inputs
- **Type:** [deterministic]
- **Inputs:** `$VAULT/10_Command Center/[AGENT_NAME] Memory Bank.md`, `40_Resources/People/`, `20_Projects/`, `30_Areas/`
- **Outputs:** `sections{}`, `people_index[]`, `project_slugs[]`, `config_knobs{}`, `active_context{}` (for relevance check)
- **Depends on:** Step 0

1. Read `10_Command Center/[AGENT_NAME] Memory Bank.md` (full content)
2. Extract config knobs from frontmatter:
   - `decay_pending_months` (default 2)
   - `decay_implemented_months` (default 4)
3. Glob `40_Resources/People/*.md` → build `people_index` (list of filenames without extension = person names)
4. Glob `20_Projects/COP - *.md` + `30_Areas/*/COP - *.md` → extract slug list (filename without "COP - " prefix and ".md" suffix)
5. Load active context for relevance check (Step 2b):
   - Read `Inbox Tasks.md` → open inbox task titles
   - Extract COP names + descriptions from active COPs

### Step 2: Run audit.py
- **Type:** [deterministic]
- **Inputs:** `sections{}`, `people_index[]`, `project_slugs[]`, `config_knobs{}`
- **Outputs:** `mishomed[]`, `decay[]`, `clusters[]`
- **Depends on:** Step 1

```bash
python3 plugin/skills/memory-curate/scripts/audit.py \
  --mb-path <path> \
  --people-index '<json>' \
  --project-slugs '<json>' \
  --decay-pending-months N \
  --decay-implemented-months M \
  --min-cluster-size 5
```

Parse JSON output: `mishomed`, `decay`, `clusters` arrays.

### Step 2b: Relevance Check on Decay Candidates
- **Type:** [ai]
- **Inputs:** `decay[]` (from Step 2), `active_context{}` (from Step 1)
- **Outputs:** `filtered_decay[]` (decay candidates minus those relevant to active work)
- **Depends on:** Step 1, Step 2

For each decay candidate from Step 2:
1. Check if the entry text references any active COP slug, open task title, or inbox task title
2. If the entry connects to active work → remove from decay candidates (keep the entry)
3. If no connection found → retain as decay candidate for Phase 2

This prevents archiving entries that are still load-bearing for active projects, even if they've passed the date-based decay window. The check is semantic — not a string match — considering the meaning of the entry against the active work context.

### Phase 1: Mis-Home Audit
- **Type:** [ai] + [deterministic]
- **Inputs:** `mishomed[]` (from Step 2)
- **Outputs:** confirmed mis-home moves, archive entries
- **Depends on:** Step 2

Present each `MishomeCandidate` one at a time:

```
[ENTRY]: {entry text}
[SECTION]: {section name}
[ISSUE]: {reason}
[PROPOSED DESTINATION]: {suggested_dest}
```

- **--interactive**: Prompt `Confirm move? [yes / skip / edit destination]` per entry
- **--apply**: Auto-confirm all proposals (yes to all)
- **--dry-run**: Report only, no mutations

Actions:
- **yes**: copy entry to destination file (or create destination if needed), add to archive block, remove from MB
- **skip**: leave entry unchanged
- **edit**: prompt for custom destination, then treat as "yes" (interactive mode only)

### Phase 2: Decay Audit
- **Type:** [ai] + [deterministic]
- **Inputs:** `filtered_decay[]` (from Step 2b, post-relevance-check)
- **Outputs:** confirmed archive actions, archive entries
- **Depends on:** Step 2b

Present each decay candidate after relevance filtering:

- `Pending Recommendations` candidates:
  - **--interactive**: Present with choices `[keep / archive / convert to COP task]`
  - **--apply**: Auto-archive all
- All other decay candidates:
  - **--interactive**: Present with choices `[archive / skip]`
  - **--apply**: Auto-archive all
- **--dry-run**: Report only, no mutations

On archive: add to archive block, remove from MB.

### Phase 3: Theme Rollup
- **Type:** [ai]
- **Inputs:** `clusters[]` (from Step 2)
- **Outputs:** rolled-up entries replacing clusters, archive entries
- **Depends on:** Step 2

Present each `ThemeCluster`:

```
[THEME]: {theme_keywords}
[ENTRIES — {N} total]:
  - ({section}) {entry}
  - ...
[PROPOSED ROLLUP]: {suggested_summary}
```

- **--interactive**: Prompt `Confirm rollup? [yes / skip / edit summary]` per cluster
- **--apply**: Auto-confirm all rollups (yes to all)
- **--dry-run**: Report only, no mutations

Actions:
- **yes**: replace all cluster entries in MB with single rollup entry, add originals to archive block
- **skip**: leave entries unchanged
- **edit**: prompt for custom summary, then treat as "yes" (interactive mode only)

### Phase 4: Archive
- **Type:** [deterministic]
- **Inputs:** confirmed actions from Phases 1–3
- **Outputs:** `70_Archive/Memory_Bank/{YYYY-MM}.md`, updated MB frontmatter
- **Depends on:** Phase 1, Phase 2, Phase 3

1. Collect all confirmed actions from Phases 1–3 into archive block
2. Write to `70_Archive/Memory_Bank/{YYYY-MM}.md` where `{YYYY-MM}` is current month
3. If file for this month already exists: append with `---` separator
4. Update `last_curated: YYYY-MM-DD` in MB frontmatter (add field if absent)
5. Skipped entirely in `--dry-run` mode (report presented to user instead)

### Step 3: Session Log
- **Type:** [deterministic]
- **Inputs:** action summary
- **Outputs:** session-scratch entry
- **Depends on:** Phase 4

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Completed /memory-curate ({mode}) | Phase 1: {N} moved, Phase 2: {N} archived, Phase 3: {N} rolled up → 70_Archive/Memory_Bank/{YYYY-MM}.md
```

## Guardrails

- NEVER delete entries outright — all removals go to `70_Archive/Memory_Bank/{YYYY-MM}.md`
- NEVER modify COP files directly — Phase 1 proposals for COP destinations require user confirmation, not applied inline
- NEVER run Phase 3 rollup without user confirmation per cluster in `--interactive` mode
- If `people_index` is empty and entry looks person-specific → flag as ambiguous, do NOT auto-classify
- `audit.py` is a read-only helper — all writes are performed by Claude after confirmation (or auto-confirmation in `--apply` mode)
- Relevance check (Step 2b) protects active-work entries from date-based decay — entries referencing active COPs, open tasks, or inbox tasks are kept regardless of age

## References

- [session-logging convention](./../_conventions/session-logging.md)
- [cop-context-loading convention](./../_conventions/cop-context-loading.md) — Protocol A for loading active COPs
- [Memory Bank structure](../../vault-template/10_Command_Center/Agent Memory Bank.md)
- Related: `/memory-compact` — brings signal IN; `/memory-curate` operates ON existing MB
- Related: `vault-prune` — vault-wide retention across operational surfaces (separate scope from Memory Bank)
- Related: `/deep-dream` — monthly orchestrator that invokes `/memory-curate --apply`
