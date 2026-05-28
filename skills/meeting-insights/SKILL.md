---
name: meeting-insights
description: |
  Generate a Meeting Insights DOCX and branded HTML page from a Google Meet or Teams transcript.
  Extracts action items, decisions, risks, and key themes; publishes an HTML report to GitHub Pages.
  Use when: (1) [USER_NAME] provides a meeting transcript to analyze,
  (2) [USER_NAME] says "meeting insights", "analyze this transcript", "process transcript",
  (3) After a call when [USER_NAME] wants structured action items and a shareable summary.
triggers: ["meeting insights", "analyze transcript", "process transcript", "meeting summary from transcript", "transcript analysis"]
---

# Meeting Insights Skill

Generates a filled Meeting Insights DOCX from a Google Meet or Teams transcript, optionally publishes a branded HTML insights page to GitHub Pages, and syncs outcomes to ClickUp, Slack, and the Obsidian vault.

> **Complementary boundary with obsidian-meeting-note:** This skill produces **client-facing HTML deliverables** and syncs to external systems (ClickUp, Slack, Drive). The **obsidian-meeting-note** skill creates **internal vault meeting notes** for personal capture. Both may run for the same meeting — they serve different audiences.

## Workflow

### Execution Rules

- **Every step MUST execute unless its documented skip condition is met.** Never ask "want me to proceed with Step X?" — if the routing match exists, proceed.
- Steps 1–6 are **ALWAYS RUN**. Steps 7–15 are **RUN IF MATCH** (route via engagement config).
- User confirmation gates (Steps 10, 11, 14) are for reviewing *content*, not deciding whether to run the step.
- If a step fails (API error, no data), note the failure and continue. Do not silently skip remaining steps.

---

### Step 0: Resolve Engagement Config

Resolve engagement per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution). Extract: `drive`, `slack`, `clickup`, `cop_name`. Store as `engagement` for all subsequent steps.

---

**1. Identify the transcript**

**Primary — Google Meet:** Search the engagement's Meet recordings folder (from `engagement.drive.meet_recordings_folder`) unless the user specifies a different location.

```
google_drive_search: '<meet_recordings_folder>' in parents and name contains '<MEETING_NAME>'
  order_by: modifiedTime desc
```

**Fallback — Calendar event attachments:** If the Drive search returns no results, find the transcript via Google Calendar:

1. List today's calendar events matching the meeting name:
   ```
   gcal_list_events:
     calendarId: {{user.primary_calendar}}
     q: '<MEETING_NAME>'
     timeMin: '<TODAY>T00:00:00'
     timeMax: '<TODAY>T23:59:59'
     timeZone: '{{user.timezone}}'
     condenseEventDetails: false
   ```
2. Find the event whose `summary` best matches the requested meeting.
3. Read `attachments[]` on the matched event. The Gemini Notes doc will appear as an attachment with a title containing "Notes by Gemini" and a `fileId`.
4. If no attachment is found, ask the user to provide the transcript link or file ID directly.

**Teams path — engagement transcripts folder:** If both primary paths fail, check whether the meeting is a Teams meeting (conference URL contains `teams.microsoft.com`).

1. **Google Drive transcripts folder:** Resolve `engagement.drive.transcripts_folder_id`. If set, `list_drive_items` on that folder and match by filename containing the meeting name and/or date.
2. If no transcript found, ask the user to provide the transcript link or file ID directly.

Once the `fileId` is resolved, fetch the full document with `get_drive_file_content`.

Google Meet transcripts (Gemini Notes) include both summary and full transcript. Teams transcripts are raw .docx files with speaker-timestamped text — no summary header, no recording URLs.

**2. Extract content**

Read the full transcript and extract all fields per the schema in `references/content-schema.md`.

Extraction rules:
- **Summary**: Single tight narrative paragraph. Outcomes and decisions only — no process narration.
- **Decisions**: Only items that are locked/agreed. Max 2 per template slot. Include decision owner. **Every locked decision must also appear as a Decision-type entry in the `raidd` array.**
- **Action items**: Every item with an owner. Number sequentially from 1. Use "ASAP" if no date given.
- **RAIDD**: `A = Assumptions` (not Actions). Valid types: Risk, Assumption, Issue, Decision, Dependency. Infer from context — surface items even if not explicitly labeled.
- **Open questions**: Unresolved items only. Full sentences. Include owner or next step if known.
- **Next meeting**: Infer from closing remarks if not stated explicitly.
- **Recording/Transcript URLs**: Extract from Gemini Notes header. For Teams transcripts, leave empty.

**3. Build the JSON content file**

Write content to `/tmp/meeting_insights_content.json`. Read `references/content-schema.md` for the full schema before building the JSON.

**3.5. Optional voice-edit (offer before build)**

Before running the build script, offer [USER_NAME] a voice-edit pass on the prose fields (summary, decision narratives, risk descriptions, key takeaways):

> Run voice-edit on the meeting insights content before building the DOCX? (humanize + proofread, audience tag: `CLIENT-DOC` for external meetings / `INTERNAL` for internal)

Resolve the audience tag using the same internal/external routing as Step 5b (ClickUp tag → fallback keyword check on the meeting title). If yes, invoke the `voice-edit` skill with the prose content and the resolved audience tag. Update `/tmp/meeting_insights_content.json` with the edited prose before Step 4.

If no, proceed with the original content. **This step is offer-only — never run voice-edit automatically.**

**4. Run the build script**

```bash
SKILL_DIR="{{paths.skills_dir}}/meeting-insights"

python3 "$SKILL_DIR/scripts/build_meeting_insights.py" \
  /tmp/meeting_insights_content.json \
  '{{paths.output_dir}}/Meeting Insights - <CLIENT> <MEETING_TYPE> - <YYYY-MM-DD>.docx'
```

Filename convention: `Meeting Insights - {Client} {Meeting Type} - {YYYY-MM-DD}.docx`

**5. Confirm output**

Report the output file path and a brief summary of what was captured (# decisions, # action items, # RAIDD entries).

**5b. Generate HTML and publish to GitHub Pages** (RUN IF ENGAGEMENT HAS CONFIG)

Check whether the engagement config was loaded in Step 0. If no config → skip this step silently and set `pages_url=""`.

If config exists → proceed:

1. **Build HTML:**
```bash
SKILL_DIR="{{paths.skills_dir}}/meeting-insights"
CONFIG_FILE="{vault_root}/20_Projects/Engagements/{slug}.json"

python3 "$SKILL_DIR/scripts/build_meeting_insights_html.py" \
  /tmp/meeting_insights_content.json \
  /tmp/meeting_insights.html \
  --config-file "$CONFIG_FILE"
```

2. **Resolve internal/external routing via ClickUp tag:**

Search ClickUp for the meeting task by name and date. Use `clickup_search` with the meeting name as keywords.

- If task found: read its `tags` array.
  - Tag `internal` → use `--internal`
  - Tag `external` → omit `--internal`
  - No routing tag → fall back to internal keyword check (see below)
- If task not found → fall back to internal keyword check

> **Fuzzy matching:** ClickUp task names may differ slightly. If exact match returns no results, retry with shorter keyword subset. Accept closest match by name + date.

**Cache the task ID** — save as `clickup_task_id` for reuse in Step 7.

**Internal keyword check:** If the meeting title contains any of these keywords (case-insensitive), route to `--internal`: "Internal:", "Standup", "Alignment", "Process", "Cirrius Internal", "Cirrius" (catch-all when no client keyword matches).

3. **Publish to Pages** (invoke **pages-publisher** skill):

Output name format: `{slug} - cirrius - meeting-insights - {meeting-title-slug} - {YYYY-MM-DD}`

```bash
PUBLISHER="{{paths.skills_dir}}/pages-publisher"

# External meeting:
python3 "$PUBLISHER/scripts/publish_to_pages.py" \
  --html-file /tmp/meeting_insights.html \
  --engagement-key {slug} \
  --output-name "{output_name}" \
  --item-label "{meeting_title}"

# Internal meeting (add --internal):
python3 "$PUBLISHER/scripts/publish_to_pages.py" \
  --html-file /tmp/meeting_insights.html \
  --engagement-key {slug} \
  --output-name "{output_name}" \
  --item-label "{meeting_title}" \
  --internal
```

4. **Store the URL:** Parse the JSON response and save `pages_url` for use in Steps 7 and 10. If publish fails, log the error, set `pages_url=""`, and continue.

**6. Upload DOCX to Google Drive**

Resolve the target Drive folder from `engagement.drive.folder_id`. If not set, ask the user which folder to use.

Upload the DOCX using `create_drive_file`:
```
create_drive_file:
  file_name: "Meeting Insights - {Client} {Meeting Type} - {YYYY-MM-DD}.docx"
  folder_id: <engagement.drive.folder_id>
  mime_type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
  fileUrl: "file://{{paths.output_dir}}/Meeting Insights - {Client} {Meeting Type} - {YYYY-MM-DD}.docx"
```

Then get the shareable link using `get_drive_shareable_link` with the returned file ID.

**7. Post meeting insights as ClickUp comment**

Use `clickup_task_id` cached from Step 5b if available. If Step 5b was skipped, search ClickUp: match by meeting name and date in the engagement's meetings list (`engagement.clickup.meetings_list_id`).

Post a comment on the task with the meeting insights formatted as:
```
📋 Meeting Insights — {Meeting Title} · {MM/DD/YYYY}

{Summary paragraph}

🎯 Decisions
• {Decision 1} — {Owner}

✅ Action Items
• {Owner}: {Action} (due {date})

⚠️ Risks & Issues
• {Risk/Issue} — {Owner}

❓ Open Questions
• {Question}

📎 Meeting Insights DOCX: {Drive shareable link}
📎 Meeting Notes & Transcript: {Transcript link}   ← omit if empty (Teams)
🌐 Meeting Insights Page: {pages_url}   ← omit if empty
```

If no matching ClickUp task is found, note it and continue.

**8. Load insights into Obsidian meeting note**

Find the matching meeting note by searching for `calendar_event_id` in frontmatter. Fallback: glob `**/Meetings/Meeting - {YYYY-MM-DD} - *{meeting title}*.md`.

Merge a `## Meeting Insights` section with subsections:
- `### Decisions` — bullet list with owners
- `### Action Items` — User-owned items use Obsidian task syntax (`- [ ] Owner: description 📅 due`). Others' items use plain bullets for reference only.
- `### Key Takeaways` — 2-4 project-level observations
- `### RAIDD` — All types from the `raidd` array
- `### Open Questions` — unresolved items with owners
- Links to Drive DOCX and transcript at bottom

**9. Mark or create "Meeting Insights" COP task**

Resolve the COP from `engagement.cop_name`.

1. Grep the target COP file for a task containing "Create & send Meeting Insights" and a keyword matching the meeting name.
2. **If found and unchecked**: mark it complete — change `- [ ]` to `- [x]` and append `✅ {today's date}`.
3. **If not found**: insert a completed task in the active tasks section.
4. If `cop_name` is empty, skip silently.

**10. Draft Slack message and await confirmation**

> **Skip for recurring internal standups.** Non-standup internal meetings may still be posted — use judgment and user's confirmation gate.

Resolve the target channel from `engagement.slack.channel_id` and `engagement.slack.channel_name`. If not set, ask the user which channel to use.

Compose the message using the format defined in `references/slack-message-format.md` section of this SKILL.md (see Message Format below), then display it to the user exactly as it will appear. **Do not post until the user explicitly confirms.**

Once confirmed, post to the resolved channel using the Slack by Salesforce plugin.
(Verify current tool name via `claude plugin list` — formerly `slack_send_message` under old MCP.)

**11. Vault integration — propose COP and task updates** (RUN IF MATCH + USER GATE)

> **Internal standups:** Skip for recurring internal standups. Route engagement-specific items to the engagement COP directly.

Resolve target COP from `engagement.cop_name`. Parse content JSON, draft updates, de-duplicate against existing COP tasks, present proposed changes, apply on confirmation.
Full procedure: `references/vault-cop-integration.md`

**12-14. RAIDD and action item sync to ClickUp** (RUN IF MATCH + USER GATE)

> **Internal standups:** Skip entirely. Route items to the referenced engagement's list separately.

Cross-check extracted RAIDD items against `engagement.clickup.raidd_list_id` and action items against `engagement.clickup.pm_list_id`. Semantic dedup against existing tasks. Batch-present proposed creates for user confirmation.
Full procedure: `references/clickup-sync-workflow.md`

**15. Attach DOCX to ClickUp meeting task** (RUN IF MATCH)

Find matching meeting task in `engagement.clickup.meetings_list_id` by name + date. Attach DOCX using direct download URL.
Full procedure: `references/clickup-attachment.md`

**16. Write Task Outputs Receipt**

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Meeting Insights - {YYYY-MM-DD}.md`
- **Artifact URL:** Drive link from DOCX upload in step 6

## Completion Checklist (MANDATORY)

Report status for each step when the skill run is complete:
1-Transcript | 2-Extract | 3-JSON | 4-DOCX | 5-Confirm | 5b-HTML/Pages | 6-Upload | 7-ClickUp comment | 8-Obsidian note | 9-COP task | 10-Slack | 11-Vault integration | 12-RAIDD sync | 13-Action sync | 14-ClickUp batch | 15-ClickUp attach | 16-Receipt

Use ✅ (done), ⏭️ skip: {reason}, or ❌ (failed). Every skip needs a specific reason.

## Message Format

```
**Meeting Insights — {meeting_name} · {date}**

{summary paragraph}

**📢 Callouts**
• {callout_1}
• {callout_2}
• {callout_3}

**🎯 Decisions**
• {decision_1_title} — **{decision_1_owner}**

**✅ Action Items**
• {Owner firstname}: {desc} **(due {due})**

**⚠️ Risks**
• {risk_desc} — **{risk_owner}**

**❓ Open Questions**
• {question_1}

📎 [{drive_label}]({drive_url})  ·  [{transcript_label}]({transcript_url})
```

> **Conditional footer rendering (Teams meetings):** If `transcript_url` is empty, omit the transcript link entirely. Never include `[label]()` with an empty URL.

> **Formatting rules:**
> - Use `**bold**` (double asterisks) for bold — single `*` renders as italic.
> - Use `[text](url)` for links.
> - **Section spacing:** Insert a line containing a single space character between each section block for visual separation.

### Section Rules

- **Callouts**: Infer 2–4 key project-level observations from the meeting content.
- **Decisions**: From the `decisions` array. Include all locked decisions.
- **Action Items**: Person-first format with first name only.
- **Risks**: Only `raidd` entries where `type` = "Risk".
- **Open Questions**: From the `open_questions` array.
- **Footer**: Link the Drive DOCX and transcript. Omit any link if URL is empty.
- Omit any section that has no content.

## References

- **`references/content-schema.md`** — Full JSON schema, field notes, RAIDD color codes. Read when building the content JSON.
- **`references/vault-cop-integration.md`** — COP and vault task update procedure (Step 11).
- **`references/clickup-sync-workflow.md`** — RAIDD and action item sync to ClickUp (Steps 12–14).
- **`references/clickup-attachment.md`** — ClickUp DOCX attachment procedure (Step 15).
- **`assets/meeting-insights-template.docx`** — Source template used by the DOCX build script (do not modify directly).

## Prerequisites

- **Google Workspace MCP** — Gmail, Calendar, Drive access
- **ClickUp MCP** — Task search, comments, custom fields
- **Slack** — Channel posting via Slack by Salesforce plugin (verify tool name via `claude plugin list`)
- **Engagement config** — `{vault_root}/20_Projects/Engagements/{slug}.json` with Drive, Slack, and ClickUp routing fields populated

## Pulse Role

See [pulse-pipeline convention](./../_conventions/pulse-pipeline.md).
