---
name: daily-note
description: |
  Daily Note generator for [USER_NAME]'s Obsidian vault. [AGENT_NAME] writes the agent-populated sections of today's Daily Note — Critical Today, Alerts & Friction, Area & Project Status, and [AGENT_NAME]'s Note — then prompts for vault updates.
  Use when: (1) [USER_NAME] says "daily note", "start my day", "write today's note",
  (2) Runs automatically on weekday mornings (Mon–Fri at 5 AM).
triggers: ["/daily-note", "daily note", "start my day", "write today's note"]
inputs: []
outputs: ["50_Log/Daily Notes/{DATE} - Daily Note.md"]
---

# /daily-note — Daily Note

Populate today's Daily Note with agent-synthesized context. Reads vault state, identifies critical items and patterns, renders the Daily Note using the template, then prompts for updates to keep vault current.

## Execution

### 1. Query Vault State
- Locate yesterday's COP Refresh aggregate at `00_INBOX/[AGENT_NAME] Task Outputs/cop-refresh-{YESTERDAY}.md`
  - If the file exists, `schema_version` ≤ 1, and `completed_at` is within 36 hours: **use it as the primary source** for `{{AREA_PROJECT_STATUS_TABLE}}`, `{{ALERTS_FRICTION}}`, and Critical Today decision points
  - If the file is missing, older than 36h, or has `status: failed`: **fall back to direct COP scan** of `30_Areas/` and `20_Projects/` and log `GAP` to session-scratch: `[YYYY-MM-DD HH:MM] GAP ([AGENT_NAME]) aggregate-missing fallback — rescanned COPs directly`
  - If `schema_version > 1`: log `GAP` to session-scratch and proceed with defensive read of known v1 fields
- Read `00_INBOX/Inbox Tasks.md` (open tasks, due today/overdue)
- Read `00_INBOX/Inbox Tasks.md` (user context only)
- Read `50_Log/Session Scratch/session-scratch.md` (patterns from yesterday)
- Read `50_Log/Daily Notes/YYYY-MM-DD - Daily Note.md` (today if exists)

### 2. Analyze & Identify

**{{CRITICAL_TODAY}} — Critical Today:**
- Filter tasks: due = TODAY OR overdue
- Extract decision points from COPs (Decision Points section)
- Find blocked items

**{{AREA_PROJECT_STATUS_TABLE}} — Area & Project Status:**
- Each Area COP: status field + reasoning
- Each Project COP: status field + reasoning
- Map changes since last daily note

**Your #top3:**
- Find tasks tagged `#top3` with due = TODAY
- Show progress (if in_progress, % complete estimate)

**{{ALERTS_FRICTION}} — Alerts & Friction:**
- Scan session-scratch for FRICTION, PATTERN, GAP entries from past 2 days
- Count overdue tasks by area/project
- Identify consistently slipping patterns

**{{AGENT_NOTE}} — [AGENT_NAME]'s Note:**
- Callout a pattern or recommend focus area based on vault state

**{{TIME}} / {{ONE_LINER_CONTEXT}}:**
- {{TIME}}: current time when rendering
- {{ONE_LINER_CONTEXT}}: one-sentence summary of the day's focus based on calendar + critical items

### 3. Render Daily Note

**Target:** `50_Log/Daily Notes/YYYY-MM-DD - Daily Note.md` using `plugin/skills/daily-note/template.md` as scaffold.
If the template is not found, stop and tell the user: "Daily note template not found at plugin/skills/daily-note/template.md — check plugin installation."

- If the Daily Note does **not** exist: create it from template, replacing all `{{...}}` agent placeholders with synthesized content.
- If the Daily Note **already exists**: refresh only the agent-populated placeholder sections (`{{AGENT_NOTE}}`, `{{CRITICAL_TODAY}}`, `{{ALERTS_FRICTION}}`, `{{AREA_PROJECT_STATUS_TABLE}}`, `{{TIME}}`, `{{ONE_LINER_CONTEXT}}`), preserving user-added content in `## Notes / Log` and any manual edits elsewhere.

**Output:** Clean markdown to stdout + saved Daily Note file.

### 4. Prompt for Vault Updates

After the Daily Note displays, [AGENT_NAME] prompts:
```
Update Vault?

Any new tasks, priority changes, or COP updates?
Type naturally, e.g.:
  "new: Design doc for Base Agent, due Friday"
  "update RAISE: yellow, waiting on Torchbearer calls"
  "Transcriptions MCP → Q3"

Or type `skip` to finish.
```

### 5. Parse [USER_NAME]'s Input

If [USER_NAME] provides input (not `skip`):

**Pattern matching:**
- `new: {task name}, due {date}` → Add task to Inbox Tasks.md
- `update {COP name}: {status} - {reason}` → Update COP directly
- `{task name} → {priority/status}` → Update task tag/status
- `defer/push {task} to {period}` → Move task due date

**Processing:**
- Apply each action directly (COP updates, task additions)
- Log update request to session-scratch with [INPUT] tag
- Summarize what was captured

**Output:** List of actions queued, or "No updates recorded."

### 6. Log Session

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Daily note generated | {count} critical items, {count} overdue
[YYYY-MM-DD HH:MM] INPUT ([USER_NAME]) {summary of updates captured or "skip"}
```

---

## Pulse Role

See [pulse-pipeline convention](./../_conventions/pulse-pipeline.md).

## Notes

- If COPs are stale (not updated in 7+ days), flag in daily note: "COP not updated since X — may not reflect actual state"
- If no critical items: daily note is still valuable for status check and vault health signal
- If [USER_NAME]'s input is ambiguous, ask clarifying question (e.g., "Unclear: does 'yellow' mean blocked or deprioritized?")
- Never update COPs directly; always queue as [AGENT_NAME] task to preserve audit trail
