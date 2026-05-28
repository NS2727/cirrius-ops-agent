---
name: meeting-setup
description: |
  Sync today's Google Calendar events to ClickUp meeting tasks and Obsidian meeting notes.
  Ensures every scheduled meeting has a corresponding ClickUp task and vault note before the day starts.
  Use when: (1) [USER_NAME] says "meeting setup", "set up my meetings", "sync calendar",
  (2) [USER_NAME] wants to prepare meeting tasks for today,
  (3) At the start of a workday to organize [USER_NAME]'s meeting schedule.
triggers: ["meeting setup", "set up meetings", "sync calendar", "prepare meetings", "today's meetings setup"]
---

# Meeting Setup

Sync today's Google Calendar events into ClickUp meeting tasks and Obsidian meeting notes.

## Configuration

This skill resolves per-engagement settings from engagement config files. See `_conventions/engagements/README.md` for schema details.

### User Configuration

These values must be set per-consultant. Replace placeholders before first use.

| Setting | Placeholder | Description |
|---------|------------|-------------|
| Primary Calendar | `{{user.primary_calendar}}` | Your Google Calendar email (e.g., `you@cirriussolutions.com`) |
| ClickUp User ID | `{{user.clickup_user_id}}` | Your ClickUp numeric user ID |
| Agent Name | `{{agent.name}}` | Your agent name (default: `helm`) |
| Default ClickUp List | `{{engagement.clickup.list_id}}` | ClickUp list for meeting tasks (from engagement config) |
| Default Timezone | `{{user.timezone}}` | IANA timezone (default: `America/Chicago`) |

### Secondary Calendars

Colleague calendars to scan for events where you are expected to attend but were not explicitly added as an invitee (common for 1:1s created by the other party). Queried with `query: "{{user.first_name}}"` to limit results.

| Colleague | Calendar ID |
|-----------|------------|
| *(add colleagues here)* | `{{user.secondary_calendar}}` |

> **To extend:** If a colleague regularly creates meetings you attend without explicitly inviting you, add their calendar ID here.

### Custom Field Configuration

Custom field UUIDs are resolved from the engagement config (`{{engagement.clickup.custom_fields.*}}`). The following fields are required:

| Field | Config Key | Description |
|-------|-----------|-------------|
| Calendar Event ID | `custom_fields.calendar_event_id` | Stores `{gcal_eventId}\|{start_dateTime_ISO}` for de-duplication |
| External Link | `custom_fields.external_link` | Conference/meeting link |
| Status Detail | `custom_fields.status_detail` | Task status detail dropdown |
| Status Detail → Ready | `custom_fields.status_detail_ready` | Option UUID for "Ready" status |
| Status Detail → Dismissed | `custom_fields.status_detail_dismissed` | Option UUID for "Dismissed" status |
| Account | `custom_fields.account` | Account/engagement dropdown |

### Account CF Option Indices

Account option indices are per-engagement. Each engagement config includes an `account_option_index` field that maps to the correct dropdown option in ClickUp.

Resolve the correct index from the engagement config match in Step 6. If no engagement match (e.g., internal team meeting with no client keyword), use the default internal option index. If no match at all, omit the Account CF.

## Workflow

### 1. Resolve Vault Path

Resolve vault root per [vault-path-resolution convention](./../_conventions/vault-path-resolution.md). Set `$VAULT`.

### 2. Load Engagement Configs

Load all engagement configs per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution) — batch-load `$VAULT/20_Projects/Engagements/*.json`. Extract: ClickUp list IDs, custom field UUIDs, account option indices, keywords for engagement routing. See [engagements/README.md](./../_conventions/engagements/README.md) for schema.

### 3. Scan Google Calendar

Use a **two-pass approach** to keep individual responses small and avoid stalling on large event lists.

#### Pass 1 — Fast scan (primary calendar)

```
mcp__google-workspace__get_events(
  user_google_email: "{{user.primary_calendar}}",
  calendar_id: "{{user.primary_calendar}}",
  time_min: "{today}T00:00:00-05:00",
  time_max: "{today}T23:59:59-05:00",
  max_results: 250,
  detailed: false
)
```

Store the source calendar ID with each event for use in Pass 2.

#### 3b — Secondary calendar scan

For each calendar in the **Secondary Calendars** table, query with `query: "{{user.first_name}}"` to surface events you attend but were not explicitly invited to (e.g., 1:1s created by the other party):

```
mcp__google-workspace__get_events(
  user_google_email: "{{user.primary_calendar}}",
  calendar_id: "{secondary_calendar_id}",
  time_min: "{today}T00:00:00-05:00",
  time_max: "{today}T23:59:59-05:00",
  max_results: 50,
  query: "{{user.first_name}}",
  detailed: false
)
```

Store the source calendar ID with each event. **Deduplicate** by event ID — if an event from a secondary calendar already appears in the primary results, discard the secondary copy.

#### Pass 2 — Detail fetch (qualifying events only)

After Step 4 filtering (see below), for each surviving event fetch full details:

```
mcp__google-workspace__get_events(
  user_google_email: "{{user.primary_calendar}}",
  calendar_id: "{source_calendar_id}",
  event_id: "{event_id}",
  detailed: true
)
```

Use the stored source calendar ID from Pass 1 / 3b. This returns attendee list and response statuses needed for the declined filter and participant description.

> **Why two passes:** `detailed: true` on 16+ events returns a response large enough to waste tokens and exceed context limits. Fetching details only for qualifying events (typically 3–8 per day) keeps each response small and the total token load manageable.

### 4. Filter Events

Apply skip rules to the **Pass 1 results** (no attendee info yet):

1. **All-day event** — has `start.date` instead of `start.dateTime` → **skip**
2. **Focus/deep work** — title contains "Focus Time" or "Deep Work" (case-insensitive) → **skip**
3. **Too long** — duration > 180 minutes → **skip**
4. **Cancelled** — event `status` is `cancelled` → **flag for Step 8** (carry forward, do not discard yet)

Remaining events → **fetch Pass 2 details** (Step 3, Pass 2 above).

Then apply the attendee-dependent rule:

5. **Declined** — your `responseStatus` is `declined` in the detailed result → **skip**

Track skip counts by reason. Events passing all rules → qualifying events list.

### 5. Deduplicate Against Existing ClickUp Tasks

**Build unique key** for each qualifying event:

```
calendar_event_key = "{gcal_eventId}|{start_dateTime_ISO}"
```

Example: `abc123def|2026-03-26T09:00:00-05:00`

> **Separator is pipe `|`**, not underscore. Google Calendar event IDs can contain underscores, so splitting on `_` is ambiguous. Pipe never appears in event IDs or ISO timestamps.

**Batch-fetch existing meeting tasks** (do this ONCE, cache for all events):

> **CRITICAL — Do NOT filter by date in the tool call.** Passing `due_date_from` / `due_date_to` as date strings produces unreliable results — the ClickUp MCP may interpret them as zero-width ranges or ignore them, returning zero tasks and defeating de-duplication entirely. Fetch all non-closed tasks from the list and filter locally instead.
>
> **Do NOT filter by status names either.** Hardcoded status lists miss tasks with unexpected statuses. The `include_closed` parameter defaults to `false`, so omitting `statuses` returns all non-closed tasks — which is exactly what we need.

```
clickup_filter_tasks(
  list_ids: ["{{engagement.clickup.list_id}}"]
)
```

Paginate per [pagination convention](./../_conventions/pagination.md) Pattern A (page-number). Call with `page: 0`, increment until empty `tasks` array. Collect ALL pages before proceeding.

> **If `clickup_filter_tasks` returns an error (auth failure, rate limit, network error, or any non-success response), STOP the entire run.** Do NOT proceed with an empty cache — that guarantees duplicates. Report the error in the summary and exit. The next scheduled run will retry.

**Local date filter:** From the returned tasks, keep only those whose `due_date` (or `start_date`) falls on today's date. Compare dates only (ignore time component). This is your **task cache** for de-duplication.

**Zero-result safety check:** If the filtered cache is empty AND this is NOT the first run of the day (i.e., current time is after 6:00 AM), log a warning: `"⚠️ De-dup query returned 0 tasks for today — verify ClickUp list {{engagement.clickup.list_id}} is accessible."` Proceed with creation but flag the summary.

**For each cached task**, extract:
1. The Calendar Event ID custom field (`{{engagement.clickup.custom_fields.calendar_event_id}}`)
2. The task name (for fallback matching)

**Match logic (two-tier):**

**Tier 1 — Calendar Event ID match (preferred):**
- Split stored value on `|` → `{storedEventId}` and `{storedStartTime}`
- If the stored value contains `_` instead of `|` (legacy format from prior runs), split on the first `_` followed by a 4-digit year pattern (e.g., `_2026-`)
- **MATCH** if: `storedEventId == gcal_eventId` AND start times are within ±5 minutes

**Tier 2 — Name fallback (tasks without Calendar Event ID OR any task in the list):**
- If no Tier 1 match found, check if any cached task name starts with `{Event Title} -` (case-insensitive)
- **MATCH** if name matches (regardless of whether Calendar Event ID is set)
- This catches tasks from prior runs, manually created tasks, and tasks where the custom field wasn't populated

**Route each event:**
- Match found (either tier) → **UPDATE** (Step 6)
- No match → **CREATE** (Step 6, with pre-create gate)
- Cancelled event with match → **DISMISS** (Step 8)
- Cancelled event without match → skip silently

### 6. Create or Update ClickUp Meeting Tasks

> **IMPORTANT: Create tasks sequentially, not in parallel.** ClickUp write operations may return 500 while still succeeding server-side. Sequential creation allows a verify-before-retry check that prevents duplicates. See Error Handling for the full 500-retry protocol.

#### Create (no existing task)

> **Pre-create gate (MANDATORY):** Before EVERY create, do a final duplicate check:
> ```
> clickup_search(
>   keywords: "{Event Title}",
>   filters: {
>     asset_types: ["task"],
>     location: { subcategories: ["{{engagement.clickup.list_id}}"] }
>   }
> )
> ```
> Scan results for a task whose name **exactly equals** `{Event Title} - {MM/DD/YYYY}` (case-insensitive). If an exact name match is found, treat it as an existing task and switch to the **Update** path.

**MANDATORY: Resolve all field values before calling create_task.** Work through this list in order and record each value. Do not call `clickup_create_task` until every item is resolved.

| # | Field | How to resolve | Resolved value |
|---|-------|---------------|----------------|
| 1 | `task_type` | Always `"Meeting"` | `"Meeting"` |
| 2 | `name` | `"{Event Title} - {MM/DD/YYYY}"` | |
| 3 | `status` | Always `"scheduled"` | `"scheduled"` |
| 4 | `start_date` | Event `start.dateTime` → `YYYY-MM-DD HH:MM` | |
| 5 | `due_date` | Event `end.dateTime` → `YYYY-MM-DD HH:MM` | |
| 6 | `time_estimate` | `(end − start) in minutes × 60000` (ms) | |
| 7 | `assignees` | **Resolve list but do NOT pass to create_task** — `create_task` silently ignores all assignees except the creator. Build the full list here: you (`{{user.clickup_user_id}}`) + `clickup_resolve_assignees` for each other `@cirriussolutions.com` attendee; skip unresolvable individuals. Store this list; it is used in the post-creation Assign Attendees step. | |
| 8 | Status Detail CF | Always `"{{engagement.clickup.custom_fields.status_detail_ready}}"` (Ready) | fixed |
| 9 | Account CF | Engagement config match → `{{engagement.clickup.account_option_index}}`; internal/no-match → default internal index; no engagement match at all → omit | |
| 10 | Calendar Event ID CF | `"{gcal_eventId}\|{start_dateTime_ISO}"` | |
| 11 | External Link CF | `conferenceData` / `hangoutLink` / URL in description; empty string if none | |
| 12 | `internal` or `external` tag | `external` if ANY attendee is outside `@cirriussolutions.com`; `internal` if ALL are inside | |
| 13 | Description | Built from template below | |

```
clickup_create_task(
  list_id: "{{engagement.clickup.list_id}}",
  task_type: "Meeting",
  name: "{#2}",
  status: "scheduled",
  // Do NOT pass assignees here — create_task silently drops all IDs except the creator.
  // Assignees are set post-creation via update_task (see "Assign Attendees" step below).
  start_date: "{#4}",
  due_date: "{#5}",
  time_estimate: {#6},
  custom_fields: [
    { id: "{{engagement.clickup.custom_fields.status_detail}}", value: "{{engagement.clickup.custom_fields.status_detail_ready}}" },
    { id: "{{engagement.clickup.custom_fields.account}}", value: {#9} },
    { id: "{{engagement.clickup.custom_fields.calendar_event_id}}", value: "{#10}" },
    { id: "{{engagement.clickup.custom_fields.external_link}}", value: "{#11}" }
  ],
  markdown_description: "{#13}"
)
```

**After creation**, add tags (append only — never remove existing tags):

```
clickup_add_tag_to_task(task_id, tag_name: "meeting")
clickup_add_tag_to_task(task_id, tag_name: "{#12}")   // "internal" or "external"
```

**Post-create verification** — re-fetch the task and confirm these fields are set:
- `task_type` = Meeting
- `status` = scheduled
- Status Detail CF = Ready
- Account CF = set (not blank)
- `time_estimate` > 0
- At least one tag present

If any field is missing, correct it with `clickup_update_task` or `clickup_add_tag_to_task` before moving to the next event.

**Assign Attendees (post-create, REQUIRED)** — `create_task` silently ignores all assignees except the creator. Set attendees via `update_task` after creation using a cumulative-batch fallback:

1. Build the full assignee list from field #7: you (`{{user.clickup_user_id}}`) + all resolved `@cirriussolutions.com` attendee IDs.
2. Call `update_task(task_id, assignees: [full_list])`.
   - **IMPORTANT:** `update_task` REPLACES all assignees — always include your ID in every call.
3. If the call returns "All assignees must have access to this task":
   - Remove the last user from the list (not you — never remove yourself).
   - Retry with the shortened list.
   - Repeat until the call succeeds or only you remain.
4. Track any users who could not be assigned (access error). Include them in the post-create comment.

Post comment:
```
clickup_create_task_comment(task_id, comment_text: "✅ Meeting task created from Google Calendar sync.{if unassigned users: '\n⚠️ Could not assign (no list access): {names}'}")
```

#### Update (existing task found)

Compare current event data against the existing task. Update only changed fields:

```
clickup_update_task(
  task_id: "{matched_task_id}",
  name: "{Event Title} - {MM/DD/YYYY}",        // if changed
  start_date: "{event start}",                   // if changed
  due_date: "{event end}",                       // if changed
  time_estimate: "{duration in milliseconds}",    // if changed — minutes × 60000
  markdown_description: "{rebuilt description}",  // always refresh
  custom_fields: [
    { id: "{{engagement.clickup.custom_fields.calendar_event_id}}", value: "{calendar_event_key}" },
    { id: "{{engagement.clickup.custom_fields.external_link}}", value: "{conference_link}" },
    { id: "{{engagement.clickup.custom_fields.account}}", value: {account_option_index} }
  ]
)
```

> **Always set Calendar Event ID on update.** Tasks matched by name (Tier 2) need the Calendar Event ID backfilled so future runs can use the stronger Tier 1 match. Setting it on already-populated tasks is a harmless no-op. Same applies to the Account CF — always include it on updates so it gets backfilled on older tasks.

- **Do NOT modify assignees** on existing tasks.
- Check tags: if `external` or `internal` is missing based on current attendees, add it. Never remove tags.
- Post comment summarizing changes, or `"✅ Meeting reviewed — already up-to-date."` if nothing changed.

#### Description Template

```
{Calendar event description — preserve full content as-is}

---
**Participants**

**Internal:**
- {Name} ({email}) — for each @cirriussolutions.com attendee

**External:**
- {Name} ({email}) — for each non-cirriussolutions attendee

{If recurringEventId is present: "📅 Recurring series"}
```

If the calendar event has no description, omit that section and start with the separator.

### 7. Create Obsidian Meeting Notes

For each qualifying, non-cancelled event:

**Read the template** at `plugin/skills/meeting-setup/template.md`.
If the file is not found, stop and tell the user: "Meeting template not found at plugin/skills/meeting-setup/template.md — check plugin installation."

**Build filename:** `Meeting - YYYY-MM-DD - {Event Title}.md`

**Route to the correct folder** using `references/engagement-map.md`:

1. Read `references/engagement-map.md`. Match event title (case-insensitive) against keywords in order. Use the **first match** to determine both the `area:` tag and the destination folder.
2. If no keyword matches but the meeting is all @cirriussolutions.com attendees (internal team meeting) → route to the default internal meeting folder (configured in engagement-map.md).
3. If no keyword matches AND the meeting has external attendees → **do not write the note**. Surface the meeting title and ask which folder to use.

**Check for collisions:**
1. If file already exists at `{destination folder}/{filename}` → **skip** (log as "already exists")
2. If two qualifying events produce the same filename (same title, same day) → append start time to the second: `Meeting - YYYY-MM-DD - {Event Title} (HH-MM).md`

**Populate the template:**

```yaml
---
type: meeting
date: "{YYYY-MM-DD}"
area: "{from engagement-map lookup}"
calendar_event_id: "{gcal_eventId}"
tags: ["#kind/meeting"]
_ai:
  created_by: {{agent.name}}
---
# Meeting - {YYYY-MM-DD} - {Event Title}

**Attendees:** {comma-separated attendee names from calendar event}

**Purpose:** {calendar event description — full content, preserved as-is}

---
## Meeting Insights

### Key Takeaways
-

### Decisions
-

### Action Items
- [ ]

### RAIDD
-

### Open Questions
-

📎 [Meeting Insights DOCX](link) · [Meeting Notes & Transcript](link)
```

**Write** the file to `{destination folder}/{filename}`.

#### 7b. Create "Meeting Insights" COP task

After writing each meeting note, create a task in the relevant COP for the consultant to produce meeting insights.

1. Read `references/engagement-map.md`. Use the same keyword match from Step 7 to resolve the target COP.
2. If a COP match is found, read the COP file and locate the active tasks section.
3. **Check for duplicates:** Grep the COP for "Create & send Meeting Insights" combined with a keyword from the meeting name. If a matching task already exists for this date, skip.
4. Append: `- [ ] **{{user.display_name}}** — Create & send Meeting Insights for {Event Title} #role/engagement_manager 📅 {YYYY-MM-DD}`
5. If no COP keyword matches (internal/unrouted meeting), skip silently — not all meetings need formal insights.

### 8. Handle Cancelled Events

For cancelled events that have a matching ClickUp task:

**First, check if already dismissed.** Read the matched task's Status Detail custom field (`{{engagement.clickup.custom_fields.status_detail}}`). If the value is already `{{engagement.clickup.custom_fields.status_detail_dismissed}}` (Dismissed), skip — do not update or post another comment.

**If not yet dismissed:**
```
clickup_update_task(
  task_id: "{matched_task_id}",
  custom_fields: [
    { id: "{{engagement.clickup.custom_fields.status_detail}}", value: "{{engagement.clickup.custom_fields.status_detail_dismissed}}" }
  ]
)

clickup_create_task_comment(task_id, comment_text: "⏹️ Meeting cancelled — task marked as dismissed.")
```

If no matching task exists for a cancelled event, skip silently.

Do **not** create Obsidian meeting notes for cancelled events.

### 9. Report Summary

```
**Meeting Setup Complete**

- Events scanned: {X} | Skipped: {Y} ({reasons})
- ClickUp tasks created: {A} | Updated: {B} | Dismissed: {C}
- Obsidian notes created: {D} | Skipped (exist): {E}
```

### 10. Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) Meeting setup: scanned {X} events, created {A} tasks, updated {B}, dismissed {C}, created {D} notes
```

## Error Handling

- If a single event fails to create/update, log the error and continue with remaining events. Do not halt the entire run.
- If Google Calendar returns no events, report "No events found for today" and exit cleanly.
- **500-error retry guard (CRITICAL):** ClickUp MCP write operations (create, update, delete) may return HTTP 500 while still processing the request server-side. Before retrying ANY failed write:
  1. Re-query `clickup_filter_tasks` for the target list (no date filter — same query as Step 5) to refresh the task cache.
  2. Check whether the task was actually created/updated despite the error.
  3. Only retry if the task genuinely does not exist or was not modified.
  4. **Never retry creates in parallel.** Create tasks sequentially (one at a time) so that a 500-then-recheck cycle can catch phantom successes before the next attempt.
  5. If the first create attempt returns 500 and the re-check confirms the task exists, treat it as a success — add tags and comments as normal.
  6. Maximum 1 retry per event after confirming the task does not exist. If the retry also returns 500 and re-check still shows no task, skip that event and note it in the summary.

## Gotchas

- **NEVER pass date filters or status filters to `clickup_filter_tasks` for de-dup.** Date strings (`due_date_from`/`due_date_to`) produce unreliable results — zero-width ranges that return nothing, silently defeating de-duplication. Hardcoded status lists miss tasks with unexpected statuses. Query by `list_ids` only (`include_closed` defaults to `false`) and filter dates locally. This was the #1 cause of duplicate meeting tasks.
- **Calendar Event ID separator is `|` (pipe).** Legacy tasks may use `_` (underscore). When parsing, try `|` first; if absent, fall back to splitting on the first `_` before a 4-digit year. New writes must always use `|`.
- **Recurring events:** Each occurrence gets its own task. The Calendar Event ID includes the start time to ensure uniqueness.
- **Tag case:** Tags in ClickUp are lowercase — use `meeting`, `internal`, `external` (not capitalized).
- **Assignees (two-step):** `create_task` silently ignores all `assignees` values except the creator — do NOT pass assignees to `create_task`. Instead: (1) resolve the full assignee list during field resolution (Step 6 field #7), (2) after creation, call `update_task(task_id, assignees: [your_id, ...others])` to set them. `update_task` REPLACES all assignees — always include your own ID (`{{user.clickup_user_id}}`) in every call. If an "All assignees must have access" error occurs (e.g., a new hire not yet provisioned), use cumulative-batch fallback: remove users from the end of the list (never yourself) and retry until the call succeeds, logging any dropped users in the task comment. NEVER modify assignees on existing tasks (Update path). NEVER assign external (non-cirriussolutions.com) attendees.
- **Description field:** Always use `markdown_description`, never `description`. The `description` field is plain text and will not render markdown. The `markdown_description` field renders bold, headers, lists, and links in the ClickUp UI.
- **Conference link:** Extract from `conferenceData` or `hangoutLink` on the event. If neither exists, check the description for URLs containing meet.google.com, zoom.us, or teams.microsoft.com. If no link found, leave External Link empty.
- **Phantom 500s:** The ClickUp MCP connector can return HTTP 500 on write operations (create, update, delete) while the operation actually succeeds server-side. Never assume a 500 means "nothing happened." Always re-query the list before retrying.
- **Two-pass calendar fetch:** Pass 1 uses `detailed: false` (fast, small). Pass 2 uses `event_id` + `detailed: true` for qualifying events only. Never use `detailed: true` on the bulk scan — it returns enough data to waste tokens on days with 10+ events.
- **Secondary calendar dedup:** Always deduplicate secondary calendar results against primary by event ID before proceeding. An event on a colleague's calendar that you were also explicitly invited to will appear in both — keep the primary copy (which has your responseStatus).
