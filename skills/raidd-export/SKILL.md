---
name: raidd-export
description: |
  Export a ClickUp RAIDD Log (Risks, Assumptions, Issues, Dependencies, Decisions) to a formatted Excel (.xlsx) file and upload to the engagement's Artifacts folder in Google Drive.
  Use when: (1) [USER_NAME] says "export RAIDD", "RAIDD export", "generate RAIDD log",
  (2) [USER_NAME] needs a RAIDD report for a client or stakeholder review,
  (3) [USER_NAME] asks for risks, assumptions, issues, or decisions exported to Excel.
triggers: ["export raidd", "raidd log", "raidd report", "raidd export", "risks and decisions", "generate raidd"]
---

# RAIDD Log Export

Export a ClickUp RAIDD Log to a formatted Excel spreadsheet and upload it to the engagement's Google Drive folder. Produces a clean, color-coded workbook that Gemini for Workspace can reference.

**Triggers:** "export the RAIDD log", "RAIDD export", "export RAIDD to Excel", "RAIDD log to Drive", "RAIDD snapshot"

**Usage:** `/raidd-export {engagement slug}` — e.g., `/raidd-export project-velocity`

---

## Prerequisites

- **openpyxl**: `pip3 install -r setup/requirements.txt`
- **ClickUp MCP**: Connected via claude.ai settings
- **Google Drive MCP**: Configured per `setup/mcp-setup.md`
- **Engagement config**: `{vault_root}/20_Projects/Engagements/{slug}.json` must exist for the target engagement (see `.claude/skills/_conventions/engagements/README.md`)

### macOS Quarantine Note

Excel files created by Python may be quarantined by macOS Gatekeeper. The build script automatically runs `xattr -d com.apple.quarantine` on the output file. If you still see a security warning when opening the file, run manually:

```bash
xattr -d com.apple.quarantine "/path/to/RAIDD Log - {Engagement} - {date}.xlsx"
```

---

## Workflow

### Step 1: Resolve Engagement

Parse the engagement slug from user args (e.g., "project-velocity"). If no slug provided, ask the user.

Resolve engagement per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution). Extract: `clickup.raidd_list_id`, `clickup.custom_fields`, `drive.artifacts_folder_id`.

### Step 2: Fetch RAIDD Data

Use `clickup_search` with `filters.location.subcategories: ["<raidd_list_id>"]` and `filters.asset_types: ["task"]` to get all tasks in the RAIDD list. Paginate using `cursor` if results indicate more pages.

For **each task** returned, call `clickup_get_task(task_id, detail_level: "detailed")` to get the full custom field data. The search results provide task IDs but not custom field values.

Extract fields for each task:

| Field | Source | Extraction |
|-------|--------|------------|
| custom_id | `task.custom_id` | Direct (e.g., "PROJ-1095") |
| title | `task.name` | Direct |
| status | `task.status.status` | Direct |
| url | `task.url` | Direct |
| owners | `task.assignees[].username` | Join with ", " |
| raidd_type | Custom field from `clickup.custom_fields.raidd_type` | Dropdown → match `value` index to `type_config.options[].name` |
| severity | Custom field from `clickup.custom_fields.severity` | Dropdown → same pattern |
| source_type | Custom field from `clickup.custom_fields.source_type` | Dropdown → same pattern |
| source_name | Custom field from `clickup.custom_fields.source_name` | Short text → `value` directly |
| date_raised | Custom field from `clickup.custom_fields.date_raised` | Date → convert Unix ms to YYYY-MM-DD |
| mitigation_plan | Custom field from `clickup.custom_fields.mitigation_plan` | Text → `value` directly |
| client_visible | Custom field from `clickup.custom_fields.client_visible` | Checkbox → `value` true="Yes", false/null="No" |

**Dropdown extraction detail:** Dropdown custom fields store `value` as the option **index** (integer). Look up `type_config.options` on the field object — the option at that index has a `.name` property with the label.

**Fallback:** If `clickup_get_task` response is truncated (>50k tokens), use `detail_level: "summary"` and accept that some custom fields may be missing. Flag these rows in the output.

### Step 3: Build Content JSON

Write to `/tmp/raidd_export_content.json`:

```json
{
  "engagement": "Project Velocity",
  "export_date": "2026-04-02",
  "items": [
    {
      "custom_id": "PROJ-1234",
      "raidd_type": "Risk",
      "title": "Some risk description",
      "status": "monitoring",
      "owners": "Jane Smith, John Doe",
      "date_raised": "2026-03-15",
      "severity": "High",
      "source_type": "Call / Meeting",
      "source_name": "SteerCo",
      "mitigation_plan": "Escalate to executive sponsor",
      "client_visible": "Yes",
      "url": "https://app.clickup.com/t/example"
    }
  ]
}
```

### Step 4: Run Build Script

```bash
SKILL_DIR="$(git rev-parse --show-toplevel)/plugin/skills/raidd-export"
python3 "$SKILL_DIR/scripts/build_raidd_export.py" \
  /tmp/raidd_export_content.json \
  "{{paths.output_dir}}/RAIDD Log - {Engagement} - {YYYY-MM-DD}.xlsx"
```

Replace `{Engagement}` and `{YYYY-MM-DD}` with actual values.

### Step 5: Confirm Output

Report to user:
- File path and size
- Total row count
- Breakdown by RAIDD type (e.g., "5 Risks, 3 Issues, 2 Assumptions, 1 Dependency")
- Any extraction warnings (truncated tasks, missing fields)

### Step 6: Delete Previous Export in Drive

Search the artifacts folder for a previous export:
```
search_drive_files(query: "name contains 'RAIDD Log - {Engagement}'", folder_id: "<artifacts_folder_id>")
```

If found, trash it:
```
update_drive_file(file_id: "<previous_file_id>", trashed: true)
```

This ensures only the latest snapshot lives in the folder.

### Step 7: Upload to Drive

Upload to the engagement's **Artifacts folder** (not the top-level engagement folder):

```
create_drive_file(
  file_name: "RAIDD Log - {Engagement} - {YYYY-MM-DD}.xlsx",
  fileUrl: "file://{{paths.output_dir}}/RAIDD Log - {Engagement} - {YYYY-MM-DD}.xlsx",
  folder_id: "<artifacts_folder_id>",
  mime_type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
```

Then get the shareable link:
```
get_drive_shareable_link(file_id: "<new_file_id>")
```

### Step 8: Report Completion

Display:
- Drive link
- Row count and RAIDD type breakdown
- Note: "Gemini for Workspace can now reference this file"

### Step 9: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - RAIDD Export - {YYYY-MM-DD}.md`
- **Artifact URL:** Drive link from `create_drive_file` response

### Step 10: Log

Log per [session-logging convention](./../_conventions/session-logging.md).
```
[YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) RAIDD Log exported — {Engagement} | {N} items, uploaded to Drive: {drive_link}
```

---

## Scheduling

This skill can be configured to run weekly (e.g., Tuesdays ahead of SteerCo) via scheduled task. To enable:

1. Copy `setup/scheduled-tasks/raidd-export-weekly/SKILL.md` to `~/.claude/scheduled-tasks/raidd-export-weekly/SKILL.md`
2. Update the engagement slug in the prompt

To add exports for additional engagements, create new scheduled tasks with adjusted cron expressions to match your SteerCo cadence.
