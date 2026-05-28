---
name: cop-manager
description: |
  Create, update, assess, and brief on Common Operating Pictures (COPs) for Areas and Projects.
  The COP is the single authoritative artifact for shared situational awareness between [USER_NAME] and [AGENT_NAME].

  Use when: (1) [USER_NAME] says "create cop", "new cop", "common operating picture",
  (2) [USER_NAME] asks for a status brief: "cop brief", "how are things looking", "status across projects",
  (3) [USER_NAME] wants to update a COP section: "update cop", "add to cop",
  (4) [USER_NAME] wants a deep assessment: "assess cop", "cop assess", "evaluate [area/project]",
  (5) [USER_NAME] wants to work an RFI: "work rfi", "cop rfi", "resolve this question",
  (6) Creating new projects or areas (routes through cop-create),
  (7) [USER_NAME] says "new project", "create project", "start project", "project for", "track this as a project",
  (8) [USER_NAME] asks "project status", "status report", "what's overdue", "upcoming deadlines", "project health", "how are my projects".

  Triggers: "cop", "create cop", "cop brief", "cop assess", "cop rfi", "update cop",
  "common operating picture", "status brief", "assess [area/project]",
  "new project", "create project", "start project", "project for", "track this as a project",
  "project status", "status report", "what's overdue", "upcoming deadlines", "project health", "how are my projects"
---

# COP Manager

Manage Common Operating Pictures for all Areas and Projects. The COP is adapted from U.S. Army doctrine (FM 6-0, FM 5-0, ADP 5-0) — combining the Common Operating Picture and Running Estimate concepts into a single artifact for human-AI collaboration.

## Key Principles

1. **Lead with the answer.** Conclusions & Recommendations first, supporting data second.
2. **Facts vs. Assumptions.** Never assert uncertain information as truth.
3. **Permissions matter.** [AGENT_NAME] can write operational data directly; strategic changes require [USER_NAME]'s approval.
4. **One COP per domain.** Every Area and every Project gets exactly one COP.
5. **Continuously updated.** A stale COP is worse than no COP.

## Automated Refresh

COPs are refreshed **nightly** via a Claude Routine that runs `/cop-refresh`. The routine:
- Reads all COPs, session-scratch, completed tasks, and daily notes
- For dev-linked projects, reads live codebases via a **repo map**
- Updates all direct-write COP sections (C&R, metrics, tasks, facts, assumptions, constraints, dependencies, situation log)
- Regenerates the **COP Status Dashboard** at `10_Command Center/Dashboards/COP Status Dashboard.md`
- Outputs a scaled brief (compact daily, full "Week Ahead" on Mondays)

Interactive `/cop-update`, `/cop-assess`, `/cop-brief`, and `/cop-refresh` workflows still apply for on-demand work during sessions. The nightly refresh ensures COPs never go stale between interactive sessions.

## Reference Files

- `references/permissions.md` — Full permissions matrix (direct write vs. propose)
- `references/section-guide.md` — Section-by-section writing guidance, examples, RFI ID convention

## File Locations

| Type | Location | Naming |
|------|----------|--------|
| Area COPs | `30_Areas/Area - {Name}/COP - {Name}.md` | `COP - Cirrius.md` |
| Project COPs | `20_Projects/COP - {Project Name}.md` | `COP - AI Agent Lab.md` |
| Area template | `plugin/skills/cop-manager/templates/cop-area.md` | — |
| Project template | `plugin/skills/cop-manager/templates/cop-project.md` | — |

## Area/Role Reference

<!-- CUSTOMIZE: Update this table with your Areas from Vault Index -->
| Area ID | Area Name | Folder | Primary Role |
|---------|-----------|--------|-------------|
| work | [Your Company] | Area - [Company] | [your_role] |
| personal | Personal Growth | Area - Growth | — |
<!-- Add more areas as needed -->

---

## Workflow: `/cop-create`

Create a new COP from template.

### 1. Gather Inputs

Ask [USER_NAME] for:
- **Name:** Short descriptive name (e.g., "AI Agent Lab", "Cirrius", "[Your Project]")
- **Domain:** `area` or `project`
- **Parent Area:** (if project) Which area does this belong to?
- **Primary Role:** [USER_NAME]'s role context (from Mission Document roles)
- **Priority:** (if project) high, medium, or low
- **Due Date:** (if project) Target completion date

### 2. Select Template

- If `domain: project` → read `plugin/skills/cop-manager/templates/cop-project.md`
- If `domain: area` → read `plugin/skills/cop-manager/templates/cop-area.md`

### 3. Build COP Content

**Interactive — prompt [USER_NAME] for:**

- **Mission:** One sentence. Who is doing what, by when (if project), and why.
- **End State** (project) or **Desired Steady State** (area): Concrete observable conditions.
- **Critical Tasks** (project) or **Current Priorities** (area): The 3-5 most important things.

**Also prompt [USER_NAME] for (Area COPs only):**

- **Rhythms & Habits:** Weekly/monthly/yearly cadences for this area
- **Key People:** People associated with this area (name, role, context)

**[AGENT_NAME] fills:**

- Conclusions & Recommendations: Initial assessment based on provided information (appears first in file, before Mission)
- Frontmatter (all fields)
- Running Estimate: Populate from any information [USER_NAME] provides or that exists in the vault
- Resources & Links: Any relevant vault files or external links discovered during creation
- Situation Log: Initial entry documenting COP creation

### 4. Write COP File

- **Area:** Write to `30_Areas/Area - {Name}/COP - {Short Name}.md`
- **Project:** Write to `20_Projects/COP - {Short Name}.md`

### 5. Update Vault Index

Read `10_Command Center/Vault Index.md` and update:
- **Areas table:** Add/update row with COP file reference
- **Active Projects table:** Add/update row with COP file reference

### 6. Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: [COP file path]
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Updated: 10_Command Center/Vault Index.md - added COP entry
```

---

## Workflow: `/cop-update`

Update a specific section of an existing COP.

### 1. Identify Target COP

- If [USER_NAME] specifies a name, find the matching COP file
- If context implies a COP (e.g., working on a Cirrius task → COP - Cirrius), use that
- If ambiguous, ask [USER_NAME]

### 2. Check Permissions

Read `references/permissions.md`. Determine the section being updated:

**Direct Write — proceed immediately:**
- Conclusions & Recommendations
- Situation Log
- Tasks (mark complete, add routine tasks)
- RFIs (add findings, update status)
- Key Metrics (when data is available)
- Running Estimate — Facts (add/update verified information with evidence)
- Running Estimate — Assumptions (mark confirmed/invalidated with evidence; add new with rationale)
- Running Estimate — Constraints (update based on evidence; note when relaxed or new)
- Dependencies (update cross-COP links based on project evolution)
- Rhythms & Habits (area COPs — update cadences)
- Key People (area COPs — add/update people)
- Resources & Links (add references, remove dead links)

**Propose — do NOT write directly:**
- Mission
- End State / Desired Steady State
- Critical Tasks / Current Priorities
- Decision Points

For "propose" sections: add a `PROPOSED:` entry to the Situation Log describing the change and rationale. Then notify [USER_NAME] in the conversation: "I've proposed a change to [section] in [COP]. See the Situation Log for details."

### 3. Apply Update

- Write the new content to the target section
- Update frontmatter: `last_updated` and `updated_by`

### 4. Add Situation Log Entry

```
### YYYY-MM-DD
- Updated [section name]: [brief description of change] — *[AGENT_NAME_LOWER]*
```

Or for proposals:

```
### YYYY-MM-DD
- PROPOSED: [section name] — [description of change and rationale] — *[AGENT_NAME_LOWER]*
```

### 5. Log to Session Scratch

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Updated: [COP file path] - [section] [change description]
```

---

## Workflow: `/cop-brief`

Generate a compact status brief across all active COPs.

### 1. Scan COP Files

- Glob `30_Areas/*/COP - *.md` and `20_Projects/COP - *.md`
- Skip any files in `70_Archive/`
- For each file: extract YAML frontmatter (status, domain, priority, due, review_cycle, last_updated)
- Then read the `## Conclusions & Recommendations` section (stop at next `##` heading)
- Count open RFIs (rows in RFIs table where status is `open` or `in-progress`)
- Find next Decision Point (earliest date >= today)

### 2. Filter (Optional)

If [USER_NAME] specifies filters:
- By area: only COPs matching that area
- By domain: only `area` or `project` COPs
- By priority: only high/medium/low

### 3. Generate Brief

Format:

```
## COP Brief — YYYY-MM-DD

### Areas
- **Cirrius** [status-color] — [top recommendation]. Next decision: [date] ([description]). [N] open RFIs.
- **[BUSINESS_ENTITY_1]** [status-color] — [top recommendation]. [N] open RFIs.

### Projects
- **AI Agent Lab** [status-color] — [top recommendation]. Due [date]. Next decision: [date]. [N] open RFIs.
- **Cirrius Ops Agent 2026** [status-color] — [top recommendation]. [N] open RFIs.

### Alerts
- [Any Decision Points with date <= today that haven't been resolved]
- [Any red-status COPs]
- [Any COPs where last_updated + review_cycle < today (overdue review)]
- [Any COPs with {{needs-input}} placeholders still present]
```

**Status color rules:**
- **green:** On track, no blockers, metrics trending positive
- **amber:** At risk, attention needed, approaching deadlines, missing data
- **red:** Blocked, overdue, significant risk, requires immediate action

### 4. Log to Session Scratch

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Generated COP brief across [N] active COPs
```

---

## Workflow: `/cop-assess`

Deep assessment of a single COP.

### 1. Load Full COP

Read the entire COP file for the specified Area or Project.

### 2. Evaluate Progress

**For Project COPs:**
- Check each End State condition — is it met, progressing, or stalled?
- Check each Critical Task — status and target date vs. today
- Check Decision Points — any within 7 days?

**For Area COPs:**
- Check each Desired Steady State condition — is it being maintained?
- Check Key Metrics — trending up, down, or stable?
- Check Current Priorities — progress since last assessment?

### 3. Validate Assumptions

For each Assumption in the Running Estimate:
- Has new information confirmed or invalidated it?
- Has the risk profile changed?
- If invalidated, PROPOSE the update per permissions model

### 4. Review RFIs

- Any open RFIs assigned to [AGENT_NAME] that can be worked?
- Any open RFIs that are blocking decisions?
- Offer to work [AGENT_NAME]-assigned RFIs

### 5. Check Dependencies

- Load frontmatter of linked COPs
- Has any dependency COP changed status since last assessment?

### 6. Generate Updated Conclusions & Recommendations

Write updated C&R section with:
- Status color (green/amber/red)
- 2-3 sentence synthesis
- Actionable recommendation

### 7. Update COP

- Write updated C&R (direct write — permitted)
- Add Situation Log entry documenting the assessment

### 8. Log to Session Scratch

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Assessed COP: [name] — status: [color]
```

---

## Workflow: `/cop-rfi`

Work an open RFI assigned to [AGENT_NAME].

### 1. Select RFI

- If [USER_NAME] specifies an RFI ID, use that
- If "next", pick the highest-priority open RFI assigned to [AGENT_NAME]
- Load the RFI details from the COP

### 2. Execute Research

Use the Method field to guide research:
- Web search, vault search, ClickUp queries, etc.
- Document findings as you go

### 3. Update RFI

- Set status to `resolved`
- Fill in Resolution field with findings
- If resolution changes a Fact or Assumption, PROPOSE the update per permissions model

### 4. Update COP

- Write updated RFI table entry
- Add Situation Log entry:
  ```
  ### YYYY-MM-DD
  - Resolved RFI-XXX-NNN: [question] — [summary of resolution] — *[AGENT_NAME_LOWER]*
  ```

### 5. Log to Session Scratch

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Resolved RFI: [RFI-ID] in [COP name] — [brief summary]
```

---

## Workflow: `/cop-refresh`

Nightly or on-demand refresh of all open COPs using yesterday's signal. Fan-out via `Explore` subagents; lead agent writes all COP edits and the aggregate summary.

### 1. Discover Open COPs

- Glob `30_Areas/*/COP - *.md` and `20_Projects/COP - *.md`
- Skip files in `70_Archive/`
- For each file: read frontmatter only — extract `status`, `last_nightly_refresh`, `last_nightly_status`
- If `$ARGUMENTS` names a single COP, narrow list to that COP only
- Build a working list of target COPs

### 2. Shared Pre-Scan (fetch once, reuse across all COPs)

Collect once before any per-COP work:

#### Google Workspace credential resolution (REQUIRED before any gws call)

```bash
CREDS=$(cirrius-google list 2>/dev/null | python3 -c "import sys,json; accts=json.load(sys.stdin)['accounts']; print(next(a for a in accts if a.get('is_default'))['credentials_path'])") 2>/dev/null
[ -f "$CREDS" ] || { echo "GAP: cirrius-google default account credentials missing — log gws blindspot and continue"; }
```

All gws calls below must prefix: `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws <command>`

| Source | Scope |
|--------|-------|
| Email | Yesterday's calendar day (`after:YYYY/MM/DD before:YYYY/MM/DD`). Use prior calendar day — 0:05 run window means "yesterday" is the correct signal window. |
| Calendar | Today's events + tomorrow's events (`GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws calendar +agenda --calendar primary`) |
| Vault file changes | Last 24h — git log or file mod times on vault root |
| Dev repo commits | Last 24h — for dev-linked project COPs only |
| Session-scratch | Last 7 days — `50_Log/Session Scratch/session-scratch.md` |

### 3. Build Dispatch File

Write `00 INBOX/[AGENT_NAME] Task Outputs/cop-dispatch-{YYYY-MM-DD}.md`:

```markdown
---
type: agent_output
task: "/cop-refresh dispatch"
date: "YYYY-MM-DD"
cop_count: N
---

| COP | File Path | Keywords | Signal Detected |
|-----|-----------|----------|-----------------|
| {name} | {path} | {keywords} | yes / no |
```

This is the audit trail. Write it before fan-out begins.

### 4. Fan-Out Per-COP `Explore` Subagents (batches of 3-4)

**Batch size: 3-4 COPs per batch.** Do NOT fan out all COPs at once — larger batches cause timeouts. Run batch 1, wait for all to complete, then run batch 2, etc.

**Subagent type: `Explore`** — read-only, tuned for signal synthesis. Do NOT use `general-purpose` (unnecessary write authority; overshoots scope).

**Per-COP subagent prompt template:**

```
You are a read-only signal analyst. Do NOT write any files.

COP: [COP_NAME]
COP File: [COP_FILE_PATH]

TASK:
1. Read the COP file at [COP_FILE_PATH] — extract: Mission, Conclusions & Recommendations (current), open Tasks, open RFIs, key Metrics, current Assumptions.
2. From the shared pre-scan context provided below, filter for signal relevant to [COP_NAME] using these keywords: [COP_KEYWORDS].
3. Return a structured ~400-word packet with ONLY these sections:

## Situation Deltas
[3-5 bullet points: what changed, what's new, what's resolved since last refresh]

## Proposed Situation Log Entry
### YYYY-MM-DD
- [concise entry lines per section-guide format] — *[agent_name]*

## Tasks
[New tasks to add / tasks to mark complete — or "no changes"]

## RFIs
[RFI updates with resolution summaries — or "no changes"]

## Alerts
[🔴 forcing functions / 🟡 watch items — or "none"]

## Proposals
[Any changes to Mission/End State/Critical Tasks/Decision Points that require [USER_NAME] approval — log as PROPOSED: with rationale — or "none"]

## Metrics
[Metric updates with evidence — or "no changes"]

## Citations
[Source: email subject / calendar event title / session-scratch date / commit message]

## Outcome
stamp_only   ← if NO signal in window for this COP
signal_found ← if any signal detected

SHARED PRE-SCAN CONTEXT:
{paste shared pre-scan summary here}
```

### 5. Lead Synthesizes Packets → COP Edits

After all subagent packets are received, the lead agent writes all COP file changes. Subagents are read-only — only the lead writes.

**For each COP where `Outcome: signal_found`:**

1. **Situation Log** — write the subagent's `## Proposed Situation Log Entry` into the COP's Situation Log (newest entry first, under a `### YYYY-MM-DD` heading). Do NOT append to existing entry; add a new dated block.

2. **Conclusions & Recommendations — REWRITE (not append):**
   - Synthesize subagent packet + current COP state
   - **Replace the entire C&R callout block** with current net state — do NOT accumulate historical text
   - Update `Last assessed: YYYY-MM-DD by [agent_name]` to today
   - Rewrite the Recommendation paragraph to reflect today's net state
   - Update the Overall health/status pill (`green` / `amber` / `red`) if it changed
   - This is a **direct-write** section — no approval needed

3. **Tasks, RFIs, Metrics, Running Estimate, Dependencies** — apply subagent's changes where signal warrants; skip sections with "no changes"

4. **Proposals** — for any `PROPOSED:` items in the packet, add them to the Situation Log with `PROPOSED:` prefix and queue for aggregate summary

5. **Frontmatter stamp:**
   ```yaml
   last_nightly_refresh: "YYYY-MM-DDTHH:MM:SS"
   last_nightly_status: success
   last_updated: "YYYY-MM-DD"
   updated_by: [agent_name]
   ```

**For each COP where `Outcome: stamp_only`:**

- Update frontmatter only:
  ```yaml
  last_nightly_refresh: "YYYY-MM-DDTHH:MM:SS"
  last_nightly_status: stamp_only
  last_updated: "YYYY-MM-DD"
  updated_by: [agent_name]
  ```
- Do NOT add a Situation Log entry
- Do NOT update C&R

### 6. Write Aggregate Summary + Log

Phase 6 is the **terminal phase**. The discipline below exists because a hung post-write step risks overwriting the canonical aggregate with a failure stub (see [#194](https://github.com/CirriusSolutions/cirrius-ops-agent/issues/194)). Follow the order strictly and exit immediately when done.

**Aggregate file:** `00 INBOX/[AGENT_NAME] Task Outputs/cop-refresh-{YYYY-MM-DD}.md`

#### 6a. Write the aggregate (first action of phase 6 — do not delay)

Render the full aggregate body in memory, then write it in a single atomic operation:

1. Write the rendered content to a temp sibling: `00 INBOX/[AGENT_NAME] Task Outputs/.cop-refresh-{YYYY-MM-DD}.md.tmp`
2. Rename the temp file to the canonical path. (`mv` / `os.rename` on the same filesystem is atomic — a SIGTERM during the rename leaves either the old file or the new file, never a half-write.)

Do this **before** any other phase-6 work. If anything later in this phase hangs or is killed, the canonical aggregate is already on disk and survives.

Template:
```markdown
---
schema_version: 1
type: agent_output
task: "/cop-refresh — {interactive run | nightly}"
status: success  # | stamp_only | skipped | failed
completed_at: "YYYY-MM-DDTHH:MM:SS"
source: interactive  # | scheduled
---

## Alerts
### Cross-COP
- 🔴 / 🟡 cross-cutting items

### Per-COP
- 🔴 / 🟡 per-COP forcing functions

## Proposals Awaiting [USER_NAME]'s Review
- [COP name]: PROPOSED: [section] — [change and rationale]

## Per-COP Status Table
| COP | Status | Last Updated | Refresh Status | Notes |
|-----|--------|-------------|----------------|-------|
| {name} | 🟢/🟡/🔴 | YYYY-MM-DD | success / stamp_only | |

## Run Metadata
- **Triggered by:** scheduled (0:05) / interactive
- **Started:** YYYY-MM-DDTHH:MM:SS
- **Completed:** YYYY-MM-DDTHH:MM:SS
- **Duration:** ~N minutes
- **Pattern:** Explore subagents, batches of 3-4
- **Replaces:** {cop-refresh-YYYY-MM-DD.md stub} (if recovering from failed run)
```

**On Monday runs or when `$ARGUMENTS` is `week-ahead`**, add a `## Week Ahead` section after `## Per-COP Status Table`:
```markdown
## Week Ahead
- [Key decisions, deadlines, rhythms due this week across all COPs]
```

#### 6b. Append the session-scratch entry

Append a single line to `50_Log/Session Scratch/session-scratch.md`:
```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) cop-refresh complete — [N] updated, [M] stamp_only, [K] failed
```

#### 6c. STOP

After 6a + 6b, the run is complete. Exit the agent loop immediately.

**Do NOT, after writing the aggregate:**
- Re-read any COP file to "verify" the write succeeded
- Re-scan the dispatch file or the Task Outputs directory
- Generate a summary report, status post, or natural-language recap of the run
- Prompt the user for feedback, confirmation, or next-action selection (especially destructive when `source: scheduled` — there is no user attached to the session and the prompt will block until the wall-clock timer kills the run, which then triggers the failure-stub overwrite path)
- Trigger any downstream skill or post-write hook (Slack post, daily-note kick, etc.) — those are scheduled separately
- Wait on any subagent that wasn't already awaited in phase 4

If the user is interactively present and asks a follow-up question, that becomes a new turn — not part of phase 6.

---

### Failure Handling

| Scenario | Behavior |
|----------|----------|
| Run times out | A failure stub is written at `cop-refresh-{date}.md` with `status: failed` |
| Interactive recovery run | Agent detects stub, overwrites with full run, sets `status: success` and `source: interactive` in frontmatter; adds `Replaces:` line to Run Metadata |
| Single COP fails in batch | Log `last_nightly_status: failed` for that COP only; continue remaining COPs; surface in aggregate Alerts |

### `last_nightly_status` Values

| Value | Meaning |
|-------|---------|
| `success` | Signal found; COP fully updated (Situation Log + C&R + sections) |
| `stamp_only` | No signal in window; frontmatter stamped only |
| `skipped` | COP explicitly excluded (e.g., archived, `review_cycle: manual`) |
| `failed` | Subagent errored or timed out for this COP |

---

## Reference: Aggregate Signal Package Schema

**File path:** `00 INBOX/[AGENT_NAME] Task Outputs/cop-refresh-{YYYY-MM-DD}.md`

**Current version:** `schema_version: 1`

### Frontmatter fields (v1)

| Field | Type | Required | Values |
|-------|------|----------|--------|
| `schema_version` | integer | yes | `1` |
| `type` | string | yes | `agent_output` |
| `task` | string | yes | `"/cop-refresh — interactive run"` or `"/cop-refresh — nightly"` |
| `status` | string | yes | `success` \| `stamp_only` \| `skipped` \| `failed` |
| `completed_at` | ISO-8601 string | yes | `"YYYY-MM-DDTHH:MM:SS"` |
| `source` | string | yes | `interactive` \| `scheduled` |

### Versioning rules

- **Backward-compatible additions** (new optional body section) → no version bump, no consumer change required
- **Required-field rename, removal, or semantic change** → bump `schema_version`; document the change here
- **Consumers** must warn (log `GAP` to session-scratch) if they encounter `schema_version > <known>` and fall back to a defensive read of known fields

## Pulse Role

See [pulse-pipeline convention](./../_conventions/pulse-pipeline.md).

## Related Skills

- `cop-fold` — canonical situation-log compactor for entries >14d. Keeps recent entries in-COP, folds older entries to sibling `COP - {Name} - History.md`.
