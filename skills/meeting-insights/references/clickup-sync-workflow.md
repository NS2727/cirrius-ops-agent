# RAIDD and Action Item Sync to ClickUp (Steps 12–14)

> **Skip condition:** Skip Steps 12–14 entirely for recurring internal standups. Any RAIDD item or action item surfaced in a standup that isn't already tracked belongs to the referenced engagement — route it to that engagement's ClickUp lists in a separate targeted pass, not as a standup output.

## 12. RAIDD Log cross-check and sync

### 12a. Resolve RAIDD list and custom fields

1. Read `engagement.clickup.raidd_list_id` from the engagement config. If empty, skip RAIDD sync silently.
2. Read `engagement.clickup.raidd_custom_fields`. If empty or missing field IDs, call `clickup_get_custom_fields` on the resolved RAIDD list. The user should update their engagement config with the resolved IDs so future runs skip the lookup.

### 12b. Build the full RAIDD candidate list

Start with all items in the `raidd` array from `/tmp/meeting_insights_content.json`. Then scan the `decisions` array: any locked decision not already represented as a `Decision`-type entry in the `raidd` array must be added to the candidate list.

### 12c. Cross-check each RAIDD candidate

For each item in the candidate list:

1. Search the RAIDD Log list: `clickup_search` with keywords extracted from the item description, filtered to the RAIDD list.
2. **Semantic match:** If an existing task covers the same risk/issue/assumption/decision/dependency for the same context, consider it a match.
3. If matched: note the existing task name and ID. No action needed — **except** if the match is stale: propose updating its status.
4. **Never skip a Decision-type item** because it is "already covered" in the meeting note decisions section.
5. If no match: add to the "proposed creates" batch with these fields:
   - **Name:** Descriptive title derived from `desc`
   - **Task type:** `RAIDD Record`
   - **List:** `engagement.clickup.raidd_list_id`
   - **Status:** `captured`
   - **Custom fields:** RAIDD Type, Source Type (`Call/Meeting`), Source Name, Date Raised. Decision-type items also need Decision Date, Decision Drivers, Decision Status.
   - **Assignee:** resolved via `clickup_resolve_assignees` from `owner`
   - **Description:** Full context + link to Meeting Insights DOCX in Drive

## 13. Action item cross-check and sync

### 13a. Resolve PM task list

Read `engagement.clickup.pm_list_id` from the engagement config. If empty, skip action item sync silently.

### 13b. Cross-check each action item

For each item in the `action_items` array:

1. Resolve assignee via `clickup_resolve_assignees`.
2. Search the PM list: `clickup_search` with keywords, filtered to the PM list.
3. **Semantic match:** Same assignee AND overlapping subject matter = match.
4. If matched: note existing task. No action needed.
5. If no match: add to "proposed creates" batch.

## 14. Batch confirm and execute ClickUp creates

Present all proposed creates in a single summary for user approval:

```
**ClickUp Sync — {engagement name} · {meeting date}**

**RAIDD Records** (> {RAIDD list name}):
1. [{type}] {title} — {owner} (captured)

**Action Items** (> {PM list name}):
2. {title} — {assignee} (due {date})

**Already matched (no action needed):**
- [{type}] "{existing title}" <- matches RAIDD item "{new title}"

Create items 1–N? (or specify numbers to skip)
```

**Do not create anything until user explicitly confirms.**

On confirmation:
1. Create RAIDD records with `clickup_create_task` including task type and custom fields
2. Create action item tasks with `clickup_create_task` including assignee and due date
3. Report created task IDs and links
4. Log to session scratch
