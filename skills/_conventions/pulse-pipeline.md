# Pulse Pipeline Convention

Defines the four "pulse" skills, their pipeline positions, what each OWNS, and what each DOES NOT DO. Single source of truth for handoff contracts between pulses.

---

## Purpose

Prevents capability duplication and redundant vault reads. Each pulse has an explicit role in a staged ETL → synthesis → tail pipeline. When extending a pulse or adding a new one, check this document first.

---

## Pipeline

```
PER-MEETING (reactive)
  Meeting Insights ← triggered when transcript appears
    READS: transcript, engagement config
    WRITES: DOCX, HTML, ClickUp tasks/RAIDD, Slack post, vault meeting note

NIGHTLY (routine)
  COP Refresh ← ETL / upstream
    READS: email, calendar, diffs, commits, session-scratch (single pre-scan)
    WRITES: per-COP edits + aggregate signal package (versioned)

WEEKDAY MORNING (routine)
  Daily Note ← downstream synthesis
    READS: aggregate signal package from previous night
    WRITES: daily note file
    FALLBACK: direct COP scan if aggregate is missing / stale (>36h) / failed

WEEKLY (routine)
  Memory Compact ← weekly tail
    READS: session-scratch, Memory Bank, recent daily notes
    WRITES: compacted Memory Bank + session-scratch lifecycle
```

---

## Responsibilities Table

| Pulse | OWNS | DOES NOT |
|-------|------|----------|
| Meeting Insights | Per-meeting external artifacts (DOCX, HTML, ClickUp, Slack, vault meeting note) | Touch COPs directly |
| COP Refresh | All COP-state alignment + aggregate signal contract | Generate today's plan; touch Memory Bank |
| Daily Note | Today's operating picture + user input capture | Re-read COPs from scratch; scan email/calendar; identify long-term patterns |
| Memory Compact | Persistent cross-session learning + session-scratch lifecycle + Memory Bank size | Touch today's plan; touch COPs |

---

## Aggregate Signal Package Schema

The versioned handoff artifact produced by COP Refresh and consumed by Daily Note.

**Path:** `00 INBOX/[AGENT_NAME] Task Outputs/cop-refresh-{YYYY-MM-DD}.md`

**Schema:** See [cop-manager/SKILL.md § Reference: Aggregate Signal Package Schema](./../cop-manager/SKILL.md#reference-aggregate-signal-package-schema) for the full field contract and versioning rules.

**Consumer protocol:**
1. Check `schema_version` — warn with `GAP` log entry if version exceeds known
2. Check `status`:
   - `success` or `stamp_only` → consume normally (`stamp_only` means no new signal; current COP state is still valid)
   - `failed` → treat as absent; trigger fallback
   - `skipped` → unexpected at aggregate level; log `GAP` and trigger fallback
3. Check `completed_at` — treat files older than 36h as stale; trigger fallback

---

## Skill Integration

Each pulse SKILL.md (and the memory-compact command) references this convention with a `## Pulse Role` section:

```markdown
## Pulse Role

See [pulse-pipeline convention](./../_conventions/pulse-pipeline.md).
```

For `plugin/commands/` files (e.g., memory-compact.md), use the adjusted relative path:

```markdown
## Pulse Role

See [pulse-pipeline convention](./../skills/_conventions/pulse-pipeline.md).
```

---

## Guardrails

- Daily Note MUST NOT scan `30_Areas/` or `20_Projects/` when a valid aggregate is available — direct COP reads are the fallback, not the default
- COP Refresh MUST NOT generate today's operational plan — that is Daily Note's job
- Meeting Insights MUST NOT update COPs directly — it writes a vault meeting note; COP Refresh picks up the signal on the next nightly run
- Memory Compact MUST NOT touch daily notes or COPs — its scope is session-scratch lifecycle and Memory Bank size
- Do not add email/calendar scanning to Daily Note — COP Refresh owns that pre-scan
