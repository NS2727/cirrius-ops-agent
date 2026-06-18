# Gap tracker registry + rubric + templates

Read this at the start of every `gap-analysis` run.

## 1. Tracker registry

One row per tracked gap/SOW sheet. Paths are absolute; create the output dir if absent.

| key | engagement | scope | sheet fileId | authoritative tab | snapshot path | output dir |
|---|---|---|---|---|---|---|
| `keystone-bobs` | Keystone (WES/Bob's) | Bob's only | `1WAWb8u0B9He2kp9tTACfLH1q6u_rEzrbit-NhlnKAqs` | last (Tab 3, latest revision) | `~/Engagements/Keystone/reference/gap_snapshot_bobs.json` | `~/Engagements/Keystone/briefs/04 - Gap Reviews/` |

Notes per tracker:
- **keystone-bobs**: sheet owned by Bobby Basden (`bobby.basden@cirriussolutions.com`).
  Three tabs are chronological revisions (same 2,503 config hrs); **Tab 3 is
  authoritative** - always `--tab last`. Output brief name:
  `Keystone_GapReview_{YYYY-MM-DD}_DRAFT.md`. Signal sources: RAIDD log (ClickUp list
  `901711560440`) + Keystone tasks; the day's `cop-refresh` aggregate + EOD day
  reconstruction; Keystone Project COP situation log; new transcripts + `#internal-wes-bobs`
  Slack; FOI workbook (`1nuDGgLlXgL5ufsgVR95Giok1Hv0fYLh-N2Rlv4xGZHE`). A WES
  counterpart is not yet tracked - add a `keystone-wes` row here if one appears.

To add a tracker: confirm the sheet `fileId` + authoritative tab + scope with Nick,
add a row, and seed the snapshot with a first `build`.

## 2. Exporting a native Google Sheet to xlsx (for `snapshot_gap.py build`)

`snapshot_gap.py` needs a LOCAL `.xlsx` because a native Sheet's tab 2+ is invisible to
`get_drive_file_content` (tab 1 only). Export first:
- Drive connector: download the file with
  `exportMimeType = application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`,
  decode the returned base64 to `<local>.xlsx`.
- The script auto-selects the authoritative tab with `--tab last` (or pass a name/index).

## 3. signal.json schema

A flat list the agent assembles from the day's sources. `text` near-verbatim; `source`
is the citation handle shown in the worksheet and the brief.
```json
[
  {
    "id": "ECHO-9703",
    "text": "Data Enablement migration shifting to Cirrius-owned via change order; client released the SF admin hire.",
    "date": "2026-06-17",
    "source": "COP 6/17 situation log",
    "ids": ["ECHO-9703"]
  }
]
```
`id`/`date`/`ids` are optional. `ids` (explicit RFI-/ECHO-/DEV- handles) boost matching
to a row whose gap text already names that id.

## 4. Classification rubric (the judgment `match_signal.py` cannot do)

A worksheet candidate is only an edit if a span **actually bears on the row**. Sharing
words is not enough. Decide per candidate:

- **CLOSE** - a decision resolved the gap. Quote the deciding span. Rewrite the bullet
  to a dated `RESOLVED <date>: ...` line (keep the history readable). High confidence
  needs an explicitly logged decision.
- **REVISE** - the gap is still open but a fact changed (a count locked, an owner moved,
  a sub-decision landed). Edit or add one bullet; keep the open part of the gap intact.
- **ADD** - a new gap or scope question with no home row. Add a bullet to the closest
  row, or propose a new row under the "Not in Current SOW" section. New net scope
  (e.g., multi-language) usually warrants its own row.
- **FLAG (confirm first)** - the signal **contradicts a previously logged decision**
  (e.g., "checkbox, no custom object" on the sheet vs a custom object now built). Never
  silently flip it. Surface both quotes and ask a human to confirm the reversal.
- **NO-ACTION** - worksheet matched on shared vocabulary but the signal does not bear on
  this row. Drop it.
- **COULD-NOT-CONFIRM** - a topic you would expect to have moved (or that the sheet
  flags as open) but no signal in the window supports a change. List it; do not edit.
  This is how the skill stays honest about what it did not see.

Confidence: **High** = decision explicitly logged with a date/owner. **Med** = strongly
implied, or the row<->ticket mapping is inferred. **Low** = one weak signal; show but do
not pre-apply. Inferred id mappings never exceed Med.

Pair with `source-grounding` when a brief is going anywhere client-facing: every
proposed edit is a claim that must trace to a quoted span.

## 5. Draft brief template

```markdown
---
engagement: <name>
artifact: Daily Gap/SOW Review
scope: <scope>
source_sheet: "<title>" (<fileId>, owner <owner>)
authoritative_tab: <tab>
run_date: <YYYY-MM-DD>
run_type: daily | first pass / catch-up
output_model: DRAFT ONLY - nothing written to the live sheet; Nick applies approved edits
status: draft
---

# <Engagement> Gap Review - <date> (DRAFT)

**What this is.** A read of the gap sheet against the day's signal, proposing GAP-column
edits. Nothing written to the sheet. Apply approved edits against <authoritative tab>;
reference rows by line-item NAME (sheet row numbers are offset).

**Signal scanned:** <sources>. **Confidence key:** High / Med / Low.

## A. CLOSE / mark resolved
1. **<Line item>** - *<conf>.* <what landed>. Strike: `<old bullet>`. Add: `RESOLVED <date>: <new>`. *Cite: <handle>.*

## B. FLAG - confirm before editing (possible reversal)
N. **<Line item>** - *<conf>.* Sheet says `<logged decision>`; signal shows `<contradicting fact>`. Confirm, then `<proposed change>`. *Cite: <both handles>.*

## C. REVISE (gap open, facts moved)
N. **<Line item>** - *<conf>.* Add: `<bullet>`. *Cite: <handle>.*

## D. ADD (new gaps / scope questions, no row yet)
N. **<topic>** (<id>) -> add under **<row>** / new "Not in SOW" row. *<conf>. Cite: <handle>.*

## E. Sheet hygiene (data integrity, not scope)
- <stale id / dup / stray cell / tab drift>

## F. Could not confirm (no edit - listed so the absence is deliberate)
- <topic> - no signal in window; bullet stands.

## G. Summary for Nick
- Apply now (High): <list>. Confirm first: <flags>. Hygiene: <list>. Net scope drift: <wider/narrower + hours note>.
```

## 6. Loop-ledger line

```
<YYYY-MM-DD HH:MM> | gap-analysis | <engagement> | proposed: N (c/r/a/f) | accepted: pending | <one-line note>
```
Update `accepted:` when Nick reports back what he applied, so the monthly loop-health
rollup can track acceptance rate (a low rate means the proposals or the match threshold
need tuning).
