---
name: weekly-status-report
description: |
  Generate a weekly engagement status report as a branded HTML dashboard
  for any active engagement. Surveys Harvest (budget/hours), ClickUp (tasks,
  RAIDD, requirements, milestones), Google Drive (artifacts), and the vault
  COP (narrative context). Uploads HTML to Drive and drafts a client email.
  Use when: (1) User says "weekly status report", "status report for [engagement]",
  "Friday report", "generate status report for GDI/Thrasher/etc.",
  (2) Triggered by optional Friday morning scheduled task,
  (3) User asks for a client update dashboard or status report.
triggers: ["weekly status report", "status report", "friday report", "engagement status", "client update dashboard", "generate status report"]
---

# Weekly Status Report

Generates a branded self-contained HTML dashboard for any active engagement. Single `.html` file: inline CSS, base64 logo, SVG charts — no external dependencies. Opens from email attachment or Drive link without a server. Each engagement has its own config file with Harvest IDs, ClickUp structure, Drive folders, branding, and email recipients.

> **Complementary skills:** `meeting-insights` produces client-facing HTML from meeting transcripts; `weekly-status-report` produces client-facing HTML from weekly operational data. Both follow the `_conventions/html-report-pipeline.md` contract.

## Engagement Configs

Each engagement is defined in the consultant's vault at `20_Projects/Engagements/{slug}.json` per the `_conventions/engagements/` schema. For weekly-status-report-specific fields (Harvest IDs, ClickUp structure, branding, email recipients), use the engagement config template at `references/engagements/TEMPLATE.md` as a supplemental reference.

> To add a new engagement, create a `{slug}.json` file in your vault's `20_Projects/Engagements/` directory following the `_conventions/engagements/_TEMPLATE.json` schema. The slug matches your project COP slug (e.g., `project-velocity.json` ↔ `COP - Project Velocity.md`).

## References

| File | Purpose |
|------|---------|
| `references/engagements/TEMPLATE.md` | Supplemental engagement config guide (field-by-field docs) |
| `references/content-mapping.md` | Content JSON schema (section types, fields, HTML extensions) |
| `references/email-template.md` | Generic email body template with {placeholders} |
| `references/operational-notes.md` | Key rules, error handling, new engagement setup |
| `scripts/harvest_budget.py` | Harvest API aggregator (accepts --projects and --output args) |
| `scripts/build_weekly_status_html.py` | HTML builder (accepts content JSON, produces self-contained .html dashboard) |
| `pages-publisher` skill | Publish HTML to GitHub Pages for browser viewing (invoke by skill name) |

## Prerequisites

- **Harvest API credentials**: Loaded via 1Password `op` CLI (falls back to `HARVEST_API_TOKEN` / `HARVEST_ACCOUNT_ID` env vars). See `setup/SETUP.md`.
- **ClickUp MCP**: Connected via claude.ai settings
- **Google Drive MCP**: Connected via claude.ai settings
- **Gmail MCP**: Connected via claude.ai settings
- **Engagement config**: A `{slug}.json` file in `20_Projects/Engagements/` with all required fields populated
- **Client logo**: Downloaded and saved to `assets/` directory in the skill folder (or a path specified in the engagement config)

## Workflow

### Step 0: Identify Engagement and Load Config

If the user specifies the engagement (e.g., "status report for GDI"), resolve the slug. If not, ask:

> Which engagement should I generate the status report for?

Resolve engagement per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution).

**Validate the following required fields exist before proceeding:**
- [ ] Display Name and Engagement Type
- [ ] At least one Harvest project ID
- [ ] At least one ClickUp folder ID
- [ ] RAIDD Log list ID
- [ ] Weekly Status Reports Drive folder ID
- [ ] Branding: Primary Color, Secondary Color, Logo path
- [ ] COP vault path
- [ ] Email: TO field is not "TBD"

If any required field is missing or TBD, report what's missing and ask the user how to proceed. Do not silently continue with incomplete config.

**Verify the logo file exists locally** at the path specified in the config. If missing, download it from the engagement's "Branding & Logos" Drive folder before proceeding.

---

### Phase 1: COLLECT

#### Step 1a: Harvest Budget Data

```bash
SKILL_DIR="$(find ~/.claude -path '*/skills/weekly-status-report' -type d | head -1)"
python3 "$SKILL_DIR/scripts/harvest_budget.py" \
    --week-of "$(date +%Y-%m-%d)" \
    --projects "{comma_separated_harvest_ids_from_config}" \
    --output "/tmp/{slug}_harvest_data.json"
```

Read the output JSON. If the script fails, report the error and ask the user if they want to proceed without budget data. If proceeding, set all budget values to "N/A" in the dashboard.

#### Step 1b: ClickUp Task Metrics

Read the engagement config for ClickUp folder IDs, list IDs, and tags. Execute these queries sequentially. **If any query returns 0 results, record 0 — never skip the metric.**

**Always query (all engagements):**
1. **Overdue tasks** — `clickup_filter_tasks` with folder IDs from config, `due_date_to: {yesterday}`, exclude closed. Count.
2. **Active defects** — filter by defect/testing list ID from config, exclude closed. Count. If no defect list in config, record 0.
3. **RAIDD items** — filter by RAIDD Log list ID from config. Note each item's name and status (escalating/monitoring/mitigating/captured/analyzing/resolved). **Infer type** from the name: "risk" keywords → Risk, "decision" or "confirmed/approved" → Decision, "dependency" or "required/needs/access" → Dependency, "assumption" or "will/expects/assumes" → Assumption, otherwise → Issue. Exclude `resolved` items from the slide (include in count only).
4. **Work in progress** — filter by engagement folder IDs, `statuses: ["in progress"]`. Count.
5. **Change Log** — filter by Change Log list ID from config. Count. If no list in config, record 0.
6. **Completed this week** — filter by engagement folder IDs, `include_closed: true`, `date_done_from: {monday}`, `date_done_to: {friday}`. List task names and assignees for activity slide.

**Implementation engagements only** (config has a Project Plan list with requirements tag):
7. **Requirements** — filter by Project Plan list ID, tag from config. Count by status.
8. **User stories** — subtasks of requirements. Use `clickup_get_task` per requirement to get subtask counts.
9. **Milestones** — filter Project Plan list for tasks with name starting with milestone prefix from config. Note name, date, status.
10. **Project phases** — filter Project Plan list by phase tags from config. Note phase name, status, dates.

**Pagination:** If any query returns exactly 100 tasks (the page limit), paginate: run the same query with `page: 1`, then `page: 2`, etc., until the returned count is less than 100. Combine all pages.

**Metric values:**
- Query succeeds, 0 results → display `"0"`. Zero is meaningful (e.g., 0 overdue = good news).
- Query fails after retry → display `"N/A"`. Never show 0 when the real answer is unknown.

**If a query fails:** retry once. If still failing, log the failure, set that metric to "N/A", and continue with remaining queries.

#### Step 1c: Vault COP

Read the engagement's COP file from the path in the config.

**If the COP file doesn't exist:** Skip this step. Note "COP not available" and proceed. The narrative will be thinner but the report will still generate.

Extract: C&R section, Facts (entries from this week by date prefix), Assumptions, Constraints, open RFIs, Situation Log (this week's entries), Critical Tasks, Decision Points (upcoming 14 days).

#### Step 1d: Meeting Notes

Glob for `Meeting - {this-week-dates}*` in the engagement's Meetings folder from config.

**If no meeting notes exist for the week:** Skip. This is normal — not every week has meetings for every engagement.

#### Step 1e: Google Drive Survey

Use `list_drive_items` on the engagement's Weekly Status Reports Drive folder to check for artifacts. Optional — this is supplementary context for the narrative. If the call fails, skip.

---

### Phase 2: SYNTHESIZE

Build the content JSON for `build_weekly_status_html.py`. Write to `/tmp/{slug}_status_content.json`.

#### Top-level JSON structure (required)

Read the engagement config and include in the JSON:

```json
{
  "engagement_type": "implementation",
  "branding": {
    "primary_color": "#133484",
    "secondary_color": "#f2a43a",
    "logo_path": "assets/project-northforce-logo.png"
  },
  "slides": [ ... ]
}
```

- `engagement_type`: `"implementation"` or `"managed_services"` — resolved from the Engagement Type field in the config using this rule:
  - **Managed Services path** → Engagement Type contains "Managed Services" (case-insensitive). Set `"managed_services"`.
  - **Implementation path** → anything else: "Salesforce Implementation", "Project Delivery", "Implementation", or any future type not explicitly listed as managed services. Set `"implementation"`.
  - **When in doubt, default to `"implementation"`** — it is the more feature-rich path and will not omit data that belongs in a managed services report.
- `logo_path` is relative to the skill directory (the build script resolves it). Use the exact values from the engagement config.

#### Slide Assembly

Select slides based on engagement type resolved above. See `references/content-mapping.md` for the full field specs per slide type.

| Slide Type | Implementation | Managed Services |
|------------|---------------|-----------------|
| `title` | Always | Always |
| `dashboard` | Always | Always |
| `client_actions` | Yes — if any open client actions exist | Yes — if any open client actions exist |
| `decisions` | Yes — if any decisions made/needed exist | Yes — if any decisions made/needed exist |
| `coming_up` | Yes — if any events in next 30 days | Yes — if any events in next 30 days |
| `kpi_charts` | Yes — if data available | Yes — if data available |
| `gantt` | Yes — phases + milestones | Yes — monthly periods from config |
| `requirements` | Yes — if config has requirements tag | Skip |
| `workstream_progress` | Yes — if config has workstreams | Skip |
| `raidd` | Always | Always |
| `activity` | Always | Always |
| `resources` | Yes — if config has resources | Skip |
| `closing` | Always | Always |

#### Content Mapping

Follow `references/content-mapping.md` exactly for all field specs. Key notes:

- **Dashboard cards**: Always 6 cards. Card 6 differs by type (DAYS TO KICKOFF vs HOURS REMAINING).
- **Closing slide**: Use `{{user.display_name}}`, `"Engagement Manager"` (or user's role), and `{{user.email}}` — not hardcoded values.
- **Section dividers**: Optional, only when 8+ slides. See content-mapping.md.

#### Present for Approval

Display the full content table to the user (slide-by-slide with content preview). **STOP and wait for confirmation before building.**

#### Optional voice-edit (offer before build)

Before building the HTML dashboard, offer [USER_NAME] a voice-edit pass on the prose fields (slide narratives, summaries, RAIDD descriptions, closing remarks):

> Run voice-edit on the synthesized content before building the dashboard? (humanize + proofread, audience tag: `CLIENT-DOC`)

If yes, invoke the `voice-edit` skill with the prose content and `CLIENT-DOC` as the audience tag. Use the returned edited content for Phase 3.

If no, proceed with the original content. **This step is offer-only — never run voice-edit automatically.**

---

### Phase 3: BUILD

```bash
SKILL_DIR="$(find ~/.claude -path '*/skills/weekly-status-report' -type d | head -1)"
python3 "$SKILL_DIR/scripts/build_weekly_status_html.py" \
    /tmp/{slug}_status_content.json \
    '{{paths.output_dir}}/{Client} + Cirrius - Weekly Status Report - {YYYY.MM.DD}.html'
```

If the build script fails, read the error output. Common issues:
- Missing logo file → download from Drive and retry
- Invalid JSON → check the content file at `/tmp/{slug}_status_content.json`
- Missing output directory → the script creates it automatically

---

### Phase 3.5: PUBLISH TO PAGES

Publish the HTML dashboard for direct browser access. Invoke the `pages-publisher` skill:

```bash
PUBLISHER="$(find ~/.claude -path '*/skills/pages-publisher' -type d | head -1)"
python3 "$PUBLISHER/scripts/publish_to_pages.py" \
    --html-file '{output_html_path}' \
    --engagement-key '{engagement_slug}' \
    --output-name '{Client} + Cirrius - Weekly Status Report - {YYYY.MM.DD}' \
    --display-name '{display_name}' \
    --item-label 'Weekly Status Report'
```

Parse the JSON output. If `success: true`, store the `url` for inclusion in the email draft (Phase 5). If it fails, log the error and continue — Drive upload in Phase 4 is the primary delivery method.

---

### Phase 4: EXPORT & UPLOAD

1. Upload the HTML file to the engagement's **Weekly Status Reports** Drive folder (ID from config) via `create_drive_file` with `mime_type: text/html`
2. Get a shareable link via `get_drive_shareable_link`
3. If upload fails, note in the email and share the local file path

---

### Phase 5: EMAIL

1. Read `references/email-template.md` for the generic body template
2. Read the engagement config for TO, CC, and Subject line
3. **If TO is "TBD":** Skip the email phase entirely. Report to user: "Email recipients not configured for {engagement}. Skipping email draft."
4. Populate highlights (top 2-3 positive items from narrative) and attention items (escalating/mitigating RAIDD items + overdue tasks)
5. Create Gmail draft via `draft_gmail_message` with `body_format: "html"` and the HTML file attached — **`body_format: "html"` is mandatory, no exceptions**
6. **Present draft to user — do NOT send automatically**

---

### Phase 5B: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Weekly Status Report - {YYYY-MM-DD}.md`
- **Artifact URL:** Drive link from `create_drive_file` response

---

### Phase 6: LOG

1. Log per [session-logging convention](./../_conventions/session-logging.md).
   ```
   [YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) Generated {display_name} Weekly Status Report | {drive_link}, pages: {pages_url}
   ```
2. Update the engagement's COP situation log with a dated entry

---

## Scheduled Trigger (Optional)

This skill can be triggered on a recurring Friday morning schedule. This is consultant-configurable — not enabled by default. To set up:

1. Create a scheduled task in `~/.claude/scheduled-tasks/` with a cron expression like `0 7 * * 5` (Fridays at 7 AM)
2. Set the prompt to invoke this skill for your desired engagement(s)

## Key Rules

1. **Engagement config is the single source of truth** for all IDs, branding, and routing. Never hardcode engagement-specific values.
2. **Validate config before collecting data.** Missing fields = stop and report, not silent failure.
3. **Approval gate in Phase 2 is mandatory.** Never build the deck without the user reviewing the content.
4. **Email is never auto-sent.** Always create as draft.
5. **All metrics display their value, including 0.** Never omit a section because the count is zero — the absence of issues is worth reporting.
6. **Graceful degradation.** If a data source fails (COP missing, ClickUp query fails, no meeting notes), continue with available data. Note what's missing.
7. **Adapt slide selection to engagement type.** Not all engagements have requirements, phases, or milestones. Use what the config provides.
8. **Client-facing tone.** Use the engagement's Display Name in all content. Sentence case. No emoji.
9. **Each run creates a new file.** Never edit previous weeks' reports.
10. **Brand with the client's colors and logo**, not Cirrius branding. Colors come from the logo, extracted with a color picker.
11. **Output goes to the "Weekly Status Reports" Drive subfolder** specified in the engagement config.
12. **Budget bars turn red when over 100%.** This is handled automatically by the build script.
13. **Output is a single self-contained HTML file.** No external CSS, JS, or image references — everything is inlined. Recipients open it in any browser from email or Drive.
14. **Email drafts are always HTML.** Use `body_format: "html"` on every `draft_gmail_message` call — never plain text.
15. **Harvest credentials required.** Loaded via 1Password (`op://Cirrius Agent Services/Harvest/{field}`) with env var fallback. If the script exits with `ERROR: Harvest credentials not found via 1Password or environment`, check that `op` is installed and the vault item exists, or that env vars are set. See `setup/SETUP.md`.

## Error Handling

| Error | Action |
|-------|--------|
| Unknown engagement slug | List available engagements and ask user to choose |
| Config validation fails | Report missing fields; do not proceed until resolved |
| Logo file missing | Download from Branding & Logos Drive folder; update local assets |
| Harvest script fails | Report error; offer to proceed without budget data (show "N/A") |
| ClickUp query fails | Retry once; if still failing, set that metric to "N/A" and continue |
| COP file missing | Skip COP data; note in narrative that COP context is unavailable |
| No meeting notes this week | Skip; this is normal |
| Email TO is "TBD" | Skip email phase entirely; report to user |
| HTML build fails | Read Python error; check content JSON at /tmp/{slug}_status_content.json |
| Drive upload fails | Share local file path with user; note in email |
| Gmail draft fails | Display email content for manual sending |
