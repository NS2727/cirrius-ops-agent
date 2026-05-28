---
name: pre-read
description: >
  Generate a branded Pre-Read HTML page for an upcoming meeting by surveying
  all relevant engagement context across ClickUp, Google Drive, Google Calendar,
  and the Obsidian vault COP. Synthesizes open items, decisions, risks, readiness
  status, and action items into an interactive tabbed page with live note-taking,
  auto-save, and Word export. Use when the user says "create a pre-read", "generate
  pre-read", "pre-read for tomorrow's meeting", "draft a pre-read", or references
  preparing materials for an upcoming client meeting. Interactive — the user reviews
  synthesized content before HTML generation.
triggers: ["pre-read", "create a pre-read", "generate pre-read", "meeting prep", "draft a pre-read", "client meeting prep"]
---

# Pre-Read Generator

Generate a branded pre-read HTML page for an upcoming meeting by surveying all relevant engagement context. The output is a standalone interactive page with 6 tabs: Purpose, Decisions Needed, Pre-Kickoff Readiness, Risks, Action Items, and Parking Lot.

> **Complementary skills:** `meeting-insights` produces client-facing HTML from meeting transcripts; `pre-read` produces client-facing HTML from pre-meeting research. Both follow the `_conventions/html-report-pipeline.md` contract.

## Constants

| Key | Value |
|-----|-------|
| Calendar ID | `{{user.primary_calendar}}` |
| Timezone | `{{user.timezone}}` (default: `America/Chicago`) |
| Output Dir | `{{paths.output_dir}}` |
| Naming | `[Customer] + Cirrius - [Meeting] - yyyy.mm.dd (DOWNLOAD + OPEN IN BROWSER).html` |
| Build Script | `scripts/build_pre_read.py` |
| Template | `assets/pre-read-template.html` |
| Content Schema | `references/content-schema.md` |
| Section Guide | `references/section-guide.md` |

## Prerequisites

- **Google Calendar MCP**: Connected via claude.ai settings
- **ClickUp MCP**: Connected via claude.ai settings
- **Google Drive MCP**: Connected via claude.ai settings
- **Harvest API credentials** (optional): via 1Password `op read "op://Cirrius Agent Services/Harvest/api_token"` (falls back to `HARVEST_API_TOKEN` / `HARVEST_ACCOUNT_ID` env vars — see `setup/SETUP.md`)
- **Engagement config**: A `{slug}.json` file in `20_Projects/Engagements/` with required fields populated (see `_conventions/engagements/README.md`)

## Cross-Skill References

| Reference | Path | Purpose |
|-----------|------|---------|
| Engagement Config | `{vault_root}/20_Projects/Engagements/{slug}.json` | Per-engagement branding, ClickUp IDs, Drive folders |
| Engagement Schema | `_conventions/engagements/_TEMPLATE.json` | Canonical field reference |
| Pages Publisher | `pages-publisher` skill (invoke by name) | Publish HTML to GitHub Pages for browser viewing |

---

## Workflow

### Step 0: Resolve Engagement Config

Resolve engagement per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution). Extract: `drive`, `slack`, `clickup`, `cop_name`, branding colors/logo. Store as `engagement` for all subsequent steps.

---

### Step 1: Identify the Meeting

**If args provided:** Parse meeting name and date from the args.

**If no args:** List upcoming calendar events for the next 2 business days:
```
gcal_list_events(
  calendarId: "{{user.primary_calendar}}",
  timeMin: today 00:00,
  timeMax: today+2 days 23:59,
  timeZone: "{{user.timezone}}",
  condenseEventDetails: false
)
```
- Filter to meetings with external attendees or project keywords
- Present list to the user: "Which meeting do you want a pre-read for?"
- Once selected, extract: event title, start time, meeting link, attendees, recurring event ID

**Find previous occurrence:** If the event is recurring, find the most recent past occurrence to establish the "since last meeting" timeframe.

### Step 2: Resolve Project Context

Read the engagement config loaded in Step 0. From the engagement config, resolve:
- **COP path:** `{vault_root}/{engagement.cop_name}` or `30_Areas/Area - {Name}/COP - {Name}.md`
- **Vault meeting folder:** For storing the pre-read reference

From the engagement config, also resolve:
- **Drive folder ID:** `engagement.drive.folder_id` or `engagement.drive.artifacts_folder_id`
- **ClickUp list/space IDs:** `engagement.clickup.pm_list_id`, `engagement.clickup.raidd_list_id`

If no engagement config was loaded in Step 0, ask the user which project this meeting belongs to.

### Step 3: Survey Data Sources

Gather context from all four systems. Run these in parallel where possible.

**3a. Obsidian Vault COP**
Read the resolved COP file. Extract:
- `## Conclusions & Recommendations` — current status and top recommendation
- `## Tasks > ### Active` — all open tasks (user's and delegated), noting overdue items
- `## RFIs` — all open RFIs
- `## Decision Points` — upcoming or unresolved decisions
- `## Running Estimate > ### Facts` — recent facts (last 5-7 entries)
- `## Running Estimate > ### Assumptions` — current assumptions
- `## Situation Log` — last 2 dated entries

**3b. ClickUp**
Query the project's PM list and RAIDD log from engagement config:
```
clickup_filter_tasks(list_ids: [engagement.clickup.pm_list_id])
clickup_filter_tasks(list_ids: [engagement.clickup.raidd_list_id])
```
Extract:
- Open tasks with assignees, due dates, priority (especially overdue)
- RAIDD items — especially risks with their statuses (CAPTURED, ANALYZING, MONITORING, etc.)
- Recently completed tasks (since previous meeting occurrence) for "since last time" context

**3c. Google Drive**
Search the project's Drive folder:
```
search_drive_files(query: "{project name} pre-read", user_google_email: "{{user.email}}")
search_drive_files(query: "Meeting Insights {project keyword}", user_google_email: "{{user.email}}")
```
Extract:
- Previous pre-read (for continuity — what was promised last time?)
- Recent meeting insights docs (for decisions/action items since last meeting)

**3d. Google Calendar**
Already gathered in Step 1. Additionally:
- Format attendee list for the attendees field
- Format time + meeting link for header metadata

**3e. Harvest Budget (if `engagement.harvest.project_id` is known)**

Run the budget fetch script. Use `--fallback` to prevent API failures from crashing the pre-read:

```bash
# Single project:
python3 {skill_dir}/scripts/fetch_harvest_budget.py \
  --project-id {harvest_project_id} \
  --date {today} \
  --fallback \
  --output /tmp/harvest_budget.json

# Multi-project engagement (e.g., config and integration projects):
python3 {skill_dir}/scripts/fetch_harvest_budget.py \
  --project-ids {comma_separated_ids} \
  --date {today} \
  --fallback \
  --output /tmp/harvest_budget.json
```

Read `/tmp/harvest_budget.json` and map to the `budget` field in the content JSON:
- If `fallback: true` is present, render a "Budget data unavailable" placeholder instead of the budget strip.
- For **managed services**: include `hours_logged`, `hours_remaining`, `budget_hours`, `pct_remaining`, `engagement_end`, `weeks_remaining`. Invoice data (`all_time_invoiced`, `total_outstanding`, `outstanding_invoices`) is auto-populated from the Harvest API.
- For **delivery projects**: include `hours_logged` (as `hours_consumed`), `budget_hours`, `pct_consumed`, `engagement_end`, `weeks_remaining`, `all_time_invoiced`.
- For **multi-project output**: use the `combined` totals for the budget strip and list individual projects in a detail section if needed.

Map the legacy schema fields for backward compatibility:
- `outstanding_invoice_amount` → format `total_outstanding` as `"$X,XXX"`
- `outstanding_invoice_number` → use first outstanding invoice's `number`
- `outstanding_invoice_date` → use first outstanding invoice's `date` (human-readable)

If `harvest_project_id` is not known from the engagement config, ask the user or skip the `budget` field (the build script renders the page without it).

**Harvest project ID lookup:** Find in the Harvest project URL — `https://id.getharvest.com/projects/{ID}`. For recurring engagements, note the ID in the engagement config after first use.

**3f. Client Branding**

Read client brand colors and logo from the engagement config:
- `engagement.primary_color` — hex value for the header gradient and primary UI elements
- `engagement.secondary_color` — hex accent for tab underlines and card borders
- `engagement.logo_path` — path to the logo file

Populate `meta.branding` in the content JSON:
```json
"branding": {
  "primary_color": "#003858",
  "secondary_color": "#0090c8",
  "logo_path": "path/to/client-logo.png"
}
```

If no engagement config exists for this client yet, omit `meta.branding` — the page renders with Cirrius default navy #1a365d / gold #e2a612.

### Step 4: Synthesize Content (Interactive)

Read `references/section-guide.md` for synthesis guidance. Note engagement type — synthesis differs for managed services vs. delivery projects (see section-guide.md).

Transform raw data into content for all 6 tabs:

**Tab 1 — Purpose:**
- `primary_outcome`: Bold one-liner framing the call
- `body_html`: 1-2 paragraphs of context (pre-rendered HTML). Do NOT embed budget data inline — it is rendered automatically from the `budget` field.
- `progress_since`: Heading + bullet items showing what happened since last meeting
- `executive_attention`: 2-3 items with badge assignments that require leadership attention
- `budget` (top-level field, not inside `purpose`): Populated from Step 3e Harvest data. Renders as a metrics strip after `body_html`. Omit if no Harvest data.

**Tab 2 — Decisions Needed (2-5 items):**
- Each with number, title, badge (status), body HTML, action/decision needed, owner
- For MS: focus on workstream priorities, deployment go/no-go, contract/commercial items
- For delivery: focus on scope decisions, milestone approvals, staffing/timeline decisions

**Tab 3 — Workstreams (3 tables):**
- Split into Cirrius-owned, [client_name]-owned, and joint sections
- Each section gets an overall badge and individual row-level badges
- 4-column tables: Item | Status | Owner | Due
- For MS: sourced from ClickUp MS list with Next Action field context
- For delivery: sourced from project plan tasks and milestone status

**Tab 4 — Risks (from RAIDD log):**
- Each with description, RAIDD status badge, mitigation, owner, target date
- 3-6 risks maximum; executive-altitude only — no operational noise

**Tab 5 — Action Items (4-8 items):**
- Pre-populated from decisions, readiness items, and COP delegated tasks
- Each with text, owner, due, done boolean

**Tab 6 — Parking Lot:** Starts empty (no pre-populated content).

**Present the synthesized content to the user in chat:**
```
Here's the draft pre-read content for [Meeting Name] on [Date]:

**1. Purpose**
Primary Outcome: [one-liner]
[body paragraph]
Progress Since [date]: [bullet items]
Executive Attention: [badged items]

**2. Decisions Needed**
2.1 [Title] [Badge] — [context] — Owner: [name]
2.2 [Title] [Badge] — [context] — Owner: [name]

**3. Pre-Kickoff Readiness**
Cirrius-Owned [badge]: [table summary]
Client-Owned [badge]: [table summary]
Joint [badge]: [table summary]

**4. Risks**
- [Risk] — [Status] — Owner: [name] — Target: [date]

**5. Action Items**
- [ ] [Action] — [Owner] — [Due]

Want me to adjust anything before generating the HTML page?
```

Wait for user approval or edits. Incorporate any changes.

### Step 4.5: Optional voice-edit (offer before HTML build)

Before generating the HTML, offer [USER_NAME] a voice-edit pass on the prose fields (Purpose body, Decisions Needed narratives, Executive Attention items, Risks descriptions):

> Run voice-edit on the synthesized content before generating the page? (humanize + proofread, audience tag: `CLIENT-DOC`)

If yes, invoke the `voice-edit` skill with the prose content and `CLIENT-DOC` as the audience tag. Use the returned edited content for the build step.

If no, proceed with the original content. **This step is offer-only — never run voice-edit automatically.**

### Step 5: Generate HTML

Once the user approves the content:

1. Write the content JSON to a temp file per `references/content-schema.md`
2. Run the build script:
```bash
python3 {skill_dir}/scripts/build_pre_read.py /tmp/pre-read-content.json "{{paths.output_dir}}/{filename}.html"
```
3. Confirm the file was created successfully

**Naming convention:** `[Customer] + Cirrius - [Meeting] - yyyy.mm.dd (DOWNLOAD + OPEN IN BROWSER).html`
- Example: `Acme + Cirrius - SteerCo Pre Read - 2026.04.01 (DOWNLOAD + OPEN IN BROWSER).html`

### Step 5.5: Publish to GitHub Pages

Invoke the **pages-publisher** skill to publish the HTML for direct browser viewing:

```bash
python3 {pages_publisher_dir}/scripts/publish_to_pages.py \
    --html-file "{output_path}" \
    --engagement-key "{engagement_slug}" \
    --output-name "{customer} + Cirrius - {meeting_title} Pre Read - {yyyy.mm.dd}" \
    --display-name "{display_name}" \
    --item-label "{meeting_title}"
```

Parse the JSON output. If `success: true`, store the `url` for use in Step 7 (ClickUp comment) and Step 8 (session log). If it fails, log the error and continue — Drive upload in Step 6 is the primary delivery method.

### Step 6: Upload to Google Drive

Upload the HTML to the project's Drive folder (from `engagement.drive.folder_id` or `engagement.drive.artifacts_folder_id`):
```
create_drive_file(
  user_google_email: "{{user.email}}",
  file_name: "{filename}.html",
  fileUrl: "file://{output_path}",
  folder_id: "{engagement.drive.folder_id}",
  mime_type: "text/html"
)
```

If a previous pre-read exists in the same folder, delete it before uploading the new version.

Return the shareable link.

### Step 7: Link to ClickUp Meeting Task

Find the matching meeting task in ClickUp:
```
clickup_search(keywords: "{meeting name} {date}")
```
Or filter by the Meetings list if known (`engagement.clickup.meetings_list_id`).

Attach the Drive link as a comment on the meeting task:
```
clickup_create_task_comment(
  task_id: "{meeting_task_id}",
  comment_text: "Pre-Read uploaded: {drive_link}\nView in browser: {pages_url}"
)
```

If no matching meeting task exists, note it and skip (the meeting may not have been synced yet via `/meeting-setup`).

### Step 7B: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Pre-Read - {YYYY-MM-DD}.md`
- **Artifact URL:** Drive link from `create_drive_file` response

### Step 8: Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) Generated pre-read: {filename} | {meeting name}, {date}, uploaded to Drive, linked to ClickUp task {task_id}, pages: {pages_url}
```

---

## Error Handling

- **No COP found:** Ask the user which project COP to use
- **No ClickUp list match:** Fall back to keyword search across workspace
- **No previous pre-read:** Skip continuity references; note this is the first pre-read for this meeting series
- **Build script fails:** Report the error; offer to regenerate after fix
- **No meeting task in ClickUp:** Skip Step 7; note in session log

## References

- **`references/content-schema.md`** — JSON contract for the build script
- **`references/section-guide.md`** — Synthesis guidance per section
- **`assets/pre-read-template.html`** — Branded HTML template with placeholder tokens
- **`_conventions/engagements/_TEMPLATE.json`** — Engagement config schema
- **`_conventions/html-report-pipeline.md`** — Shared HTML report pipeline contract
