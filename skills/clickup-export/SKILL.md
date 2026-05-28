---
name: clickup-export
description: |
  Export action items, requirements, and user stories from ClickUp to a multi-tab Excel workbook uploaded to the engagement's Artifacts folder in Google Drive.
  Use when: (1) [USER_NAME] says "export ClickUp", "ClickUp export", "export requirements",
  (2) [USER_NAME] needs an Excel snapshot of ClickUp for a client or stakeholder,
  (3) [USER_NAME] wants to export user stories or action items from a ClickUp space to Excel.
triggers: ["clickup export", "export clickup", "export requirements", "export user stories", "export action items", "clickup to excel"]
---

# ClickUp Export

Export action items (PM list), requirements, and user stories (Project Plan list) from ClickUp into a single formatted multi-tab Excel workbook. Uploads to the engagement's Artifacts folder in Google Drive for Gemini for Workspace reference.

**Triggers:** "export ClickUp", "export action items", "export requirements", "export project plan", "ClickUp snapshot"

**Usage:** `/clickup-export {engagement slug}` — e.g., `/clickup-export project-velocity`

---

## Prerequisites

- **openpyxl**: `pip3 install -r setup/requirements.txt`
- **ClickUp MCP**: Connected via claude.ai settings
- **Google Drive MCP**: Configured per `setup/mcp-setup.md`
- **Engagement config**: `{vault_root}/20_Projects/Engagements/{slug}.json` must exist for the target engagement (see `.claude/skills/_conventions/engagements/README.md`)

### macOS Quarantine Note

Excel files created by Python may be quarantined by macOS Gatekeeper. The build script automatically runs `xattr -d com.apple.quarantine` on the output file. If you still see a security warning when opening the file, run manually:

```bash
xattr -d com.apple.quarantine "/path/to/ClickUp Export - {Engagement} - {date}.xlsx"
```

---

## Workflow

### Step 1: Resolve Engagement

Parse the engagement slug from user args. Resolve engagement per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution). Extract: `clickup.list_id`, `clickup.project_plan_list_id`, `clickup.custom_fields`, `drive.artifacts_folder_id`.

### Step 2: Fetch Action Items

Use `clickup_search` with `filters.location.subcategories: ["<list_id>"]` and `filters.asset_types: ["task"]`. Paginate per [pagination convention](./../_conventions/pagination.md) Pattern B (cursor-based).

For each task, call `clickup_get_task(task_id, detail_level: "detailed")` to get full custom field values.

**Extract for each action item:**

| Field | Source | Notes |
|-------|--------|-------|
| custom_id | `task.custom_id` | e.g., "PROJ-10244" |
| title | `task.name` | Direct |
| status | `task.status.status` | Direct |
| status_detail | Custom field from `clickup.custom_fields.status_detail` | Dropdown → index lookup |
| assignees | `task.assignees[].username` | Join with ", " |
| due_date | `task.due_date` | Unix ms → YYYY-MM-DD |
| priority | Custom field from `clickup.custom_fields.priority` | Dropdown → index lookup |
| source_type | Custom field from `clickup.custom_fields.source_type` | Dropdown → index lookup |
| source_name | Custom field from `clickup.custom_fields.source_name` | Short text |
| date_raised | Custom field from `clickup.custom_fields.date_raised` | Date → YYYY-MM-DD |
| governance_level | Custom field from `clickup.custom_fields.governance_level` | Dropdown → index lookup |
| blocks_go_live | Custom field from `clickup.custom_fields.blocks_go_live` | Dropdown → index lookup |
| next_action | Custom field from `clickup.custom_fields.next_action` | Short text |
| revisit_date | Custom field from `clickup.custom_fields.revisit_date` | Date → YYYY-MM-DD |
| client_visible | Custom field from `clickup.custom_fields.client_visible` | Checkbox → "Yes"/"No" |
| url | `task.url` | Direct |

### Step 3: Fetch Project Plan Items

Use `clickup_search` with `filters.location.subcategories: ["<project_plan_list_id>"]` and `filters.asset_types: ["task"]`. Paginate per [pagination convention](./../_conventions/pagination.md) Pattern B (cursor-based).

For each task, call `clickup_get_task(task_id, detail_level: "detailed")`.

Split results by `task.taskType` (case-insensitive):
- `"Requirement"` → requirements array
- `"User Story"` → user_stories array
- Any other type → skip (or log as warning)

**Extract for each requirement:**

| Field | Source | Notes |
|-------|--------|-------|
| custom_id | `task.custom_id` | Direct |
| title | `task.name` | Direct |
| status | `task.status.status` | Direct |
| status_detail | Custom field from `clickup.custom_fields.status_detail` | Dropdown |
| owner | Custom field from `clickup.custom_fields.owner` | Users → username |
| priority | Custom field from `clickup.custom_fields.priority` | Dropdown |
| business_area | Custom field from `clickup.custom_fields.business_area` | Dropdown |
| salesforce_cloud | Custom field from `clickup.custom_fields.salesforce_cloud` | Dropdown |
| phase | Custom field from `clickup.custom_fields.phase` | Dropdown (Phase 1/2/3) |
| sprint | Custom field from `clickup.custom_fields.sprint` | Dropdown |
| blocks_go_live | Custom field from `clickup.custom_fields.blocks_go_live` | Dropdown |
| goal | Custom field from `clickup.custom_fields.goal` | Long text |
| acceptance_criteria | Custom field from `clickup.custom_fields.acceptance_criteria` | Long text |
| client_visible | Custom field from `clickup.custom_fields.client_visible` | Checkbox |
| url | `task.url` | Direct |

**Extract for each user story** (same list, different taskType):

| Field | Source | Notes |
|-------|--------|-------|
| custom_id | `task.custom_id` | Direct |
| title | `task.name` | Direct |
| status | `task.status.status` | Direct |
| status_detail | Custom field from `clickup.custom_fields.status_detail` | Dropdown |
| owner | Custom field from `clickup.custom_fields.owner` | Users → username |
| persona | Custom field from `clickup.custom_fields.persona_text` (freetext first); fall back to `clickup.custom_fields.persona_dropdown` | Text / Dropdown |
| goal | Custom field from `clickup.custom_fields.goal` | Long text ("I need / want") |
| so_that | Custom field from `clickup.custom_fields.so_that` | Long text |
| acceptance_criteria | Custom field from `clickup.custom_fields.acceptance_criteria` | Long text |
| priority | Custom field from `clickup.custom_fields.priority` | Dropdown |
| business_area | Custom field from `clickup.custom_fields.business_area` | Dropdown |
| sprint | Custom field from `clickup.custom_fields.sprint` | Dropdown |
| blocks_go_live | Custom field from `clickup.custom_fields.blocks_go_live` | Dropdown |
| client_visible | Custom field from `clickup.custom_fields.client_visible` | Checkbox |
| url | `task.url` | Direct |

**Field extraction rules (same as RAIDD export):**
- **Dropdown:** `value` is an integer index → look up `type_config.options[index].name`
- **Short text / text:** `value` directly
- **Date:** Unix ms → `YYYY-MM-DD`
- **Users (single):** `value[0].username` or `value.username`
- **Checkbox:** `true` → "Yes", `false`/null → "No"

### Step 4: Build Content JSON

Write to `/tmp/clickup_export_content.json`:

```json
{
  "engagement": "Project Velocity",
  "export_date": "2026-04-02",
  "action_items": [
    {
      "custom_id": "PROJ-10244",
      "title": "Assess integration risk",
      "status": "backlog",
      "status_detail": "Needs Assigned",
      "assignees": "Jane Smith",
      "due_date": "2026-04-15",
      "priority": "2",
      "source_type": "Call / Meeting",
      "source_name": "SteerCo",
      "date_raised": "2026-04-01",
      "governance_level": "Project Team",
      "blocks_go_live": "Unsure",
      "next_action": "Contact vendor for API docs",
      "revisit_date": "2026-04-10",
      "client_visible": "Yes",
      "url": "https://app.clickup.com/t/example"
    }
  ],
  "requirements": [],
  "user_stories": []
}
```

### Step 5: Run Build Script

```bash
SKILL_DIR="$(git rev-parse --show-toplevel)/plugin/skills/clickup-export"
python3 "$SKILL_DIR/scripts/build_clickup_export.py" \
  /tmp/clickup_export_content.json \
  "{{paths.output_dir}}/ClickUp Export - {Engagement} - {YYYY-MM-DD}.xlsx"
```

Replace `{Engagement}` and `{YYYY-MM-DD}` with actual values.

### Step 6: Confirm Output

Report to user:
- File path and size
- Row counts per tab: "42 Action Items, 23 Requirements, 0 User Stories"
- Any extraction warnings (truncated tasks, missing fields)

### Step 7: Delete Previous Export in Drive

Search the artifacts folder for a previous export:
```
search_drive_files(query: "name contains 'ClickUp Export - {Engagement}'", folder_id: "<artifacts_folder_id>")
```

If found, trash it:
```
update_drive_file(file_id: "<previous_file_id>", trashed: true)
```

### Step 8: Upload to Drive

```
create_drive_file(
  file_name: "ClickUp Export - {Engagement} - {YYYY-MM-DD}.xlsx",
  fileUrl: "file://{{paths.output_dir}}/ClickUp Export - {Engagement} - {YYYY-MM-DD}.xlsx",
  folder_id: "<artifacts_folder_id>",
  mime_type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
```

Then get the shareable link:
```
get_drive_shareable_link(file_id: "<new_file_id>")
```

### Step 9: Report Completion

Display:
- Drive link
- Row counts per tab
- Note: "Gemini for Workspace can now reference this file"

### Step 10: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - ClickUp Export - {YYYY-MM-DD}.md`
- **Artifact URL:** Drive link from `create_drive_file` response

### Step 11: Log

Log per [session-logging convention](./../_conventions/session-logging.md).
```
[YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) ClickUp exported — {Engagement} | {N} action items, {N} requirements, {N} user stories, uploaded to Drive: {drive_link}
```

---

## Scheduling

This skill can be configured to run daily via scheduled task. To enable:

1. Copy `setup/scheduled-tasks/clickup-export-daily/SKILL.md` to `~/.claude/scheduled-tasks/clickup-export-daily/SKILL.md`
2. Update the engagement slug in the prompt

To add exports for additional engagements, create new scheduled tasks following the same pattern with the relevant engagement slug.

---

## Notes

- **User Stories tab is always included** even when empty — headers only, zero data rows. This primes Gemini to understand the schema before stories exist.
- **Tab colors** distinguish sheet types visually in Excel/Sheets: Action Items = blue, Requirements = green, User Stories = purple.
- **Excluded task types:** PM Record tasks with taskType other than "Requirement" or "User Story" in the Project Plan list are skipped silently. Log a warning count if any are skipped.
- **Fallback for truncated tasks:** If `clickup_get_task` response is truncated, use `detail_level: "summary"` and flag affected rows with "(incomplete)" in the status_detail column.
