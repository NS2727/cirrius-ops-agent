---
name: gap-analysis
description: >
  Daily (or on-demand) review of an engagement's gap/SOW tracker spreadsheet
  against the day's signal. Reads a gap/SOW Google Sheet into a cached snapshot,
  refreshes from the live sheet ONLY when its Drive modifiedTime advances, diffs the
  day's signal (RAIDD log + ClickUp, day's calls + session-scratch, call transcripts
  + Slack, FOI workbook + Project COP) against the gap rows, and proposes edits to the
  GAP column classified CLOSE / REVISE / ADD / FLAG, each with a quoted source span and
  a confidence. Writes a dated DRAFT brief; NEVER writes to the sheet (Nick applies
  approved edits himself). Project-agnostic and config-driven
  (references/gap-trackers.md); seeded on the Keystone "Bob's GAP/SOW Items" sheet.
  Read-only on every source. Pairs with source-grounding (every proposed edit must
  trace to a real span), clickup-reconcile, and the cirrius-end-of-day-weekday routine
  that invokes it daily.
  Use when Nick says "gap review", "review the gap analysis", "gap diff", "what changed
  on the SOW", "update the gap analysis", "gap/SOW reconcile", "what's still a gap".
  Triggers: "gap review", "gap analysis", "gap diff", "review the gap", "what changed
  on the sow", "gap reconcile", "update the gap analysis".
---

# Gap Analysis - daily SOW/gap review with an apply gate

A gap/SOW tracker is a living scope artifact: each row is a project line item with a
GAP Items column listing what discovery surfaced that is not yet contracted or fully
designed. As decisions land, gaps close, change, or are born. This skill keeps that
column honest by reading it against the day's signal and proposing edits, but it never
touches the sheet: it produces a dated draft and **Nick applies the approved edits.**

Same pattern as `source-grounding` and `clickup-reconcile`: a deterministic backbone
(parse + retrieve) feeds the human-judgment layer (classify + decide), and nothing
state-modifying happens without Nick's explicit action. The sheet often belongs to a
colleague, so a write here is treated exactly like a deploy.

## Classification vocabulary

For each gap row (or new signal item), the proposed action is one of:

| Action | When | Output |
|---|---|---|
| **CLOSE** | A decision resolved the gap | Strike/resolve the bullet; add a dated "RESOLVED" line + cite |
| **REVISE** | Gap still open but facts moved | Edit/add a bullet with the new fact + cite |
| **ADD** | New gap / scope question with no row | Propose a new bullet (or a new "Not in SOW" row) + cite |
| **FLAG** | Signal *contradicts a previously logged decision* (reversal) | Do NOT edit; surface for human confirm + both cites |
| **NO-ACTION** | Candidate only shares words; no real bearing | Drop it (worksheet noise) |
| **COULD-NOT-CONFIRM** | A topic you'd expect to move but found no signal | List it so the absence is deliberate, not an oversight |

Confidence on every CLOSE/REVISE/ADD/FLAG: **High** (decision explicitly logged) /
**Med** (strongly implied, or an inferred ticket/RFI mapping) / **Low** (single weak
signal). Inferred id mappings cap at Med. Low defaults to "show, do not pre-apply."

## Config

Per-engagement trackers live in `references/gap-trackers.md` (read it at the start of
every run): sheet `fileId`, authoritative tab, scope filter, snapshot + output paths,
and the signal sources to scan. Default key is `keystone-bobs`. If the requested
tracker is not in the registry, resolve the sheet from Drive and offer to add it.

## Flow

**1. Resolve config.** Arg is a tracker key (default `keystone-bobs`). Pull its row
from `references/gap-trackers.md`: `fileId`, authoritative tab, scope, snapshot path,
output dir, signal sources.

**2. Freshness check (only re-pull when the sheet changed).** Get the live
`modifiedTime` (Bash path, works unattended):
```bash
gws drive files get --params '{"fileId":"<id>","fields":"modifiedTime,name"}'
```
(or `get_file_metadata(fileId)` via the Drive connector when attended). Then:
```bash
python3 scripts/snapshot_gap.py check --snapshot <snap.json> --modified-time <liveISO>
```
Exit 3 / `FRESH` -> reuse the cached snapshot, skip to step 3. Exit 0 / `STALE`
(or no snapshot yet) -> export the sheet to a local `.xlsx` and rebuild. `gws`
sandboxes `--output` to the working dir, so give a path UNDER cwd; `get_drive_file_content`
returns tab 1 only, so never use it for a multi-tab sheet:
```bash
gws drive files export \
  --params '{"fileId":"<id>","mimeType":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}' \
  --output <relpath-under-cwd>.xlsx
python3 scripts/snapshot_gap.py build --xlsx <relpath>.xlsx --out <snap.json> \
    --tab last --modified-time <liveISO> --config <key>
```

**3. Gather the day's signal.** From the configured sources, and prefer signal that is
already gathered to keep the daily run cheap:
- today's `cop-refresh-{TODAY}.md` aggregate + the EOD day-reconstruction (calendar +
  session-scratch) when invoked from the EOD routine;
- the Project COP situation-log entries dated today;
- RAIDD log (ClickUp) + Keystone tasks updated today (`clickup_filter_tasks`);
- new call transcripts / Slack only if the lighter sources are thin or Nick asks.
For a **first / catch-up run**, widen the window back to the sheet's last
`modifiedTime`. Write each item to `signal.json` as `{id?, text, date, source, ids?}`,
keeping `text` close to verbatim and `source` as the citation handle.

**4. Match (retrieval).**
```bash
python3 scripts/match_signal.py --snapshot <snap.json> --signal signal.json --out <wsdir>
```
Read `<wsdir>/gap_worksheet.md`: per row, the candidate signal items (scored); and the
unmatched signal as ADD candidates. Retrieval over-offers on purpose.

**5. Classify (your judgment - the script cannot do this).** For each candidate, rule
CLOSE / REVISE / ADD / FLAG / NO-ACTION per the table above. Only act when a span
actually bears on the row; quote that span + its source handle; set confidence. A
contradiction of a logged decision is a **FLAG**, never a silent edit. Park anything
unconfirmable under COULD-NOT-CONFIRM.

**6. Hygiene scan.** Flag, separately from scope: stale ticket IDs (an ECHO-/RFI- id in
the sheet with no live task), self-flagged duplicates, stray/truncated cells, and
multi-tab drift (older tabs that should be archived so no one edits a stale copy).

**7. Write the dated draft brief** to the configured output dir using the template in
`references/gap-trackers.md`. Sections: CLOSE, FLAG-confirm-first, REVISE, ADD, hygiene,
could-not-confirm, summary-for-Nick. Frontmatter `status: draft`. **DRAFT ONLY - never
write the Google Sheet.** Reference rows by line-item NAME (sheet row numbers are
offset). If nothing touched a gap row, write a one-line "no gap movement" file.

**8. Log + recap.** Append a loop-ledger line to `~/Documents/50 Log/loop-ledger.md`:
`DATE TIME | gap-analysis | <engagement> | proposed: N (close/revise/add/flag) | accepted: pending | note`.
When invoked from the EOD routine, return a single "Keystone gap review: N edits
proposed" line + the file link for the recap email; emit nothing if there was no
movement.

## Guardrails
- **Draft only.** NEVER writes to the Google Sheet (or any sheet). Nick applies edits.
  Treat a sheet write like a deploy: a prior OK never carries forward.
- **Read-only on every source.** No ClickUp writes, no Salesforce, no deploys.
- **Cite every proposed edit:** quoted span + source handle + High/Med/Low. No quote,
  no edit. Burden of proof is on support; shared words are not a match.
- **Reversals FLAG, never auto-edit.** If signal contradicts a logged decision, surface
  both with quotes and let a human confirm before the row changes.
- **Honest absence.** Do not claim movement on a topic with no signal; list it under
  could-not-confirm so the gap stays visibly open.
- **Inferred id/RFI mappings** are flagged and capped at Med confidence.
- **Business language; no em or en dashes** in any generated bullet or brief.
- Run `loop-fitness-test` only if Nick is unsure a loop is warranted; this passes
  (recurring, verifiable ground truth, high cost of stale scope reaching a client).

## Files
- `scripts/snapshot_gap.py` - parse a gap/SOW tracker xlsx into a cached snapshot;
  `check` mode answers "is my cache stale vs the live modifiedTime?" so the routine
  only re-pulls when the sheet actually changed.
- `scripts/match_signal.py` - map the day's signal items onto gap rows (retrieval
  only) and emit the verifier worksheet the agent classifies from.
- `references/gap-trackers.md` - per-engagement config registry, classification
  rubric, `signal.json` schema, and the draft-brief template.
