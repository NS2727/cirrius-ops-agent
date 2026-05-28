---
name: cop-fold
description: |
  COP situation-log compactor: folds situation log entries older than a configurable depth (default 14 days) into a sibling History file. Supports quarterly consolidation of already-folded History entries at deeper depths.
  Invoked by vault-prune during /dream runs and by /deep-dream for quarterly consolidation. Not user-facing.
inputs:
  - "20_Projects/COP - *.md (project COPs with situation logs)"
  - "30_Areas/*/COP - *.md (area COPs with situation logs)"
  - "COP - {Name} - History.md (existing history files, for --depth >14d consolidation)"
outputs:
  - "COP - {Name} - History.md (sibling history file per COP, in same directory)"
internal: true
---

Compact COP situation logs by folding entries older than a configurable depth into a sibling history file. Keeps COPs readable while preserving full history. At deeper depths (e.g., 90d via /deep-dream), also consolidates already-folded History entries into quarterly summary blocks.

**Reads:** `20_Projects/COP - *.md`, `30_Areas/*/COP - *.md` (situation log sections only), `COP - {Name} - History.md` (existing history files, when `--depth` > 14d)
**Writes:** COP files (trimmed situation log + one-line summary per folded block), `COP - {Name} - History.md` (sibling in same directory)
**Archive paths:** None (history files live alongside their COPs, not in `70_Archive/`)
**Idempotent:** Already-folded entries (referenced by summary lines in-COP) are not re-processed. Already-consolidated quarterly blocks are skipped. Running twice is a no-op.

## Execution

### Step 0: Receive Parameters
- **Type:** [deterministic]
- **Inputs:** COP file list from caller (or glob if standalone), `--depth` flag
- **Outputs:** `target_cops[]` (file paths), `depth_days` (integer, default 14)
- **Depends on:** none

Parse invocation:
- `--depth {N}` → fold entries older than N days (default: 14)
- If invoked by vault-prune (standard /dream): depth = 14
- If invoked by /deep-dream: depth = 90 (also triggers History consolidation, see Step 4b)

If invoked by vault-prune, receive the COP file list from the caller. Otherwise, glob:
- `$VAULT/20_Projects/COP - *.md`
- `$VAULT/30_Areas/*/COP - *.md`

Skip any files in `70_Archive/`.

### Step 1: Parse Situation Log Entries
- **Type:** [deterministic]
- **Inputs:** `target_cops[]`
- **Outputs:** `entries_by_cop{}` (COP path -> list of {date, heading, body})
- **Depends on:** Step 0

For each COP file:
1. Locate the `## Situation Log` section
2. Parse `### YYYY-MM-DD` dated heading blocks — each block runs from its heading to the next `### ` heading or the next `## ` section heading (whichever comes first)
3. Classify each entry:
   - **Recent:** date is within the last `depth_days` days (keep in-COP)
   - **Foldable:** date is older than `depth_days` days (candidate for folding)
4. If no foldable entries exist for this COP, skip it entirely (idempotent)

### Step 2: Check for Already-Folded Entries
- **Type:** [deterministic]
- **Inputs:** `entries_by_cop{}`, existing summary lines in COP situation log
- **Outputs:** `foldable_entries_by_cop{}` (filtered to only unprocessed entries)
- **Depends on:** Step 1

For each COP with foldable entries:
1. Scan the situation log for existing summary lines matching the pattern: `- *Folded {YYYY-MM-DD} — ...* (see History)`
2. Exclude any foldable entry whose date already appears in a summary line
3. If all foldable entries are already summarized, skip this COP (no-op)

### Step 3: Summarize Folded Entries
- **Type:** [ai]
- **Inputs:** foldable entry text per COP
- **Outputs:** `summaries_by_cop{}` (COP path -> list of {date, one_line_summary})
- **Depends on:** Step 2

For each COP with unprocessed foldable entries, generate a one-line summary per dated block:
- Capture the key decisions, status changes, or actions from the entry
- Format: one sentence, no more than 120 characters
- Preserve the original date association

### Step 4: Write History File
- **Type:** [deterministic]
- **Inputs:** foldable entries (full text), COP file paths
- **Outputs:** `COP - {Name} - History.md` files
- **Depends on:** Step 2

For each COP with foldable entries:
1. Derive history file path: same directory as COP, name = `COP - {Name} - History.md`
   - If COP is `COP - Cirrius Solutions.md`, history is `COP - Cirrius Solutions - History.md`
2. Build the compaction block:
   ```markdown
   --- compaction {YYYY-MM-DD} ---

   ### {newest-folded-date}
   {original entry body}

   ### {next-oldest-folded-date}
   {original entry body}
   ```
   Entries within a compaction block are ordered newest first.
3. If the history file already exists, **prepend** the new compaction block (newest compaction run at top)
4. If the history file does not exist, create it with a header:
   ```markdown
   # COP Situation Log History — {COP Name}

   Full text of situation log entries folded from the active COP.

   --- compaction {YYYY-MM-DD} ---

   {entries}
   ```

### Step 4b: Consolidate History (depth > 14d only)
- **Type:** [ai]
- **Inputs:** `COP - {Name} - History.md` files, `depth_days`
- **Outputs:** updated History files with quarterly summary blocks
- **Depends on:** Step 4

**Skip this step if `depth_days` <= 14.**

For each History file with compaction blocks older than `depth_days`:
1. Identify compaction blocks with all entries older than `depth_days` (e.g., >90d when invoked by /deep-dream)
2. Group those blocks by calendar quarter (Q1 = Jan-Mar, Q2 = Apr-Jun, Q3 = Jul-Sep, Q4 = Oct-Dec)
3. For each quarter group, synthesize a quarterly summary:
   ```markdown
   --- quarterly summary {YYYY}-Q{N} ---

   **Period:** {start-date} to {end-date}
   **Entries consolidated:** {count}

   {3-5 sentence summary of key decisions, status changes, and outcomes from the quarter}
   ```
4. Replace the individual compaction blocks with the quarterly summary block
5. Skip quarters that already have a `--- quarterly summary` block (idempotent)

### Step 5: Update COP Situation Log
- **Type:** [deterministic]
- **Inputs:** `summaries_by_cop{}`, original COP content
- **Outputs:** updated COP files
- **Depends on:** Step 3, Step 4

For each processed COP:
1. Remove the full text of folded entries from the situation log section
2. Insert summary lines at the bottom of the situation log (below all recent entries, above any next `## ` section):
   ```markdown
   - *Folded {YYYY-MM-DD} — {one-line summary}* (see History)
   ```
   Summary lines are ordered newest first (matching the entry ordering convention).
3. Do NOT modify any other section of the COP file

### Step 6: Session Log
- **Type:** [deterministic]
- **Inputs:** action summary (COPs processed, entries folded)
- **Outputs:** session-scratch entry
- **Depends on:** Step 5

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Completed cop-fold | {N} entries folded across {M} COPs → History files
```

## Guardrails

- **Never delete situation log entries.** Full text always preserved in the History file before removal from the COP.
- **Never modify non-situation-log sections.** Only the `## Situation Log` section is touched; frontmatter, C&R, tasks, etc. remain untouched.
- **Respect the depth window.** Entries within `depth_days` of today are always kept in-COP regardless of length. Default: 14 days.
- **History file lives alongside COP.** Not in `70_Archive/` — it's a sibling reference file, not an archive artifact.
- **Idempotent.** Summary lines include the folded date; entries already summarized are skipped. Quarterly summary blocks are not re-consolidated.
- **No standalone triggers.** This is an internal utility skill invoked by vault-prune and /deep-dream, not directly by users.

## References

- [session-logging convention](./../_conventions/session-logging.md)
- [cop-context-loading convention](./../_conventions/cop-context-loading.md) — Protocol A for COP discovery
- [vault-path-resolution convention](./../_conventions/vault-path-resolution.md)
- Related: `vault-prune` — invokes cop-fold at Step 4 for COP situation log compaction
- Related: `cop-manager` — writes situation log entries that cop-fold later compacts
