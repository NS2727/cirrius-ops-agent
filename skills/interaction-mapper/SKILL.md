---
name: interaction-mapper
description: |
  Map [USER_NAME]'s email and Slack interactions into a Google Sheet and update vault people notes.
  Five-phase process: People Discovery, Email Pull, Slack Pull, Profile Synthesis, Vault Update.
  Produces a Google Sheet (persistent data repository) and enriched people `.md` notes.

  Use when: (1) [USER_NAME] says "run interaction mapper", "map my interactions", "build interaction profiles",
  (2) [USER_NAME] wants to refresh interaction data: "refresh interactions", "update interaction profiles",
  (3) [USER_NAME] wants to update people notes from email/Slack data,
  (4) [USER_NAME] says "interaction mapper" or "map interactions".

  Triggers: "interaction mapper", "map interactions", "build interaction profiles",
  "interaction profiles", "refresh interactions", "update interaction profiles",
  "interaction-mapper-run", "interaction-mapper-refresh"
---

# Interaction Mapper

Build a per-person interaction map from Gmail, Slack, and Salesforce data. The output is a Google Sheet (persistent data repository with 5 tabs) and enriched vault people notes with populated Interaction Profile sections.

**This is a multi-session skill.** Each phase is self-contained and resumable. The Google Sheet is the state machine — if context runs out, re-invoke the skill and it picks up where it left off.

## Reference Files

Load references per [Protocol C](./../_conventions/cop-context-loading.md#protocol-c-reference-loading). Files:

- `references/inputs.md` — User parameters: Google email, Slack ID, tier lists, sheet ID
- `references/phase-state.md` — Resume-detection logic and phase completion signals
- `40_Resources/Agent_docs/interaction_mapper_guide.md` — Full technical reference: API patterns, schemas, constraints, gotchas
- `40_Resources/Agent_docs/spreadsheet_creation_standards.md` — Sheet formatting standards

## Before You Start

**Constants (use these for ALL API calls):**

```
USER_EMAIL = [CIRRIUS_EMAIL]
USER_SLACK_ID = [USER_SLACK_ID]

GMAIL_EXCLUSION_FILTER = -subject:"Invitation:" -subject:"Updated invitation:" -subject:"Accepted:" -subject:"Declined:" -subject:"Canceled:" -subject:"Canceled event:" -subject:"Reminder:" -from:noreply -from:no-reply -from:notifications
```

**Hard constraints:**
- Slack plugin calls MUST be **sequential** — parallel calls may crash (behavior carried over from old MCP connector; verify with Salesforce plugin)
- Use the Slack plugin's search tool (verify name via `claude plugin list`; formerly `slack_search_public_and_private` under old MCP) — NEVER use a public-only search variant
- Gmail batch max: 25 messages per `get_gmail_messages_content_batch` call
- Sheet writes: use `value_input_option="RAW"` for literal strings
- Apply sheet formatting AFTER data population

**Context window management:**
- Expect 30-40 people to consume 2-3 full context windows
- Write to sheet after each tier (data is durable even if context compacts)
- Phase 4 synthesis MUST use sub-agents — never hold all email + Slack rows in main context
- If context is getting large, stop at a tier boundary and report progress

---

## Intent Router

| [USER_NAME] says... | Action |
|----------------------|--------|
| "run interaction mapper" / "interaction-mapper-run" | Full build: Phase 0 → 5 (check state, resume from last incomplete phase) |
| "refresh interactions" / "interaction-mapper-refresh" | Incremental refresh workflow |
| "resume phase N" | Jump directly to Phase N, skip earlier state detection |
| "what phase am I on?" | Read all tabs, report completion status per phase |

Before starting any workflow, read `references/inputs.md` and `references/phase-state.md`.

---

## Workflow: `/interaction-mapper-run` (Full Build)

### Phase 0: Setup & Sheet Creation

**Skip if:** Sheet ID already exists in `references/inputs.md`.

#### Steps

1. Read `references/inputs.md`. Confirm these are populated:
   - User Google Email
   - User Slack ID
   - At least 1 person in Tier 1 table
   - If any required inputs missing → stop and ask [USER_NAME] to fill them in

2. Create the Google Sheet:
   ```
   create_spreadsheet(
     title="Interaction Map - [USER_NAME]",
     sheet_names=["README", "People", "Email Log", "Slack Log", "Interaction Profiles"]
   )
   ```

3. Populate README tab per spreadsheet standards:
   ```
   modify_sheet_values(range="README!A1:A8", values=[
     ["Purpose: Per-person interaction map from Gmail, Slack, and Salesforce data"],
     ["Owner: [AGENT_NAME] (AI agent)"],
     ["Data Sources: Gmail, Slack, Salesforce"],
     ["Assumptions: Email exclusion filter removes calendar noise; Slack data is 6-month lookback"],
     ["Update Cadence: Monthly refresh via /interaction-mapper-refresh"],
     [""],
     ["Changelog:"],
     ["v1.0 | {today's date} | [AGENT_NAME] | Initial creation"]
   ])
   ```

4. Write headers to each data tab (see **Sheet Schema** section below for column definitions):
   - People: `Name | Email | Slack ID | Title | Team/Group | Priority Tier`
   - Email Log: `Person | Direction | Date | Subject | Snippet | Thread ID`
   - Slack Log: `Person | Channel ID | Channel Name | Channel Type | Date | Message Snippet | Thread?`
   - Interaction Profiles: `Person | Email Freq | Slack Freq | Primary Channels | Interaction Nature | Topics | Dynamics | Key Threads | Summary`

5. Format headers on all data tabs:
   ```
   format_sheet_range(range="{Tab}!1:1", bold=True, background_color="#4472C4", text_color="#FFFFFF")
   ```
   Freeze row 1 on each tab.

6. Report the Sheet ID to [USER_NAME]. Ask them to paste it into `references/inputs.md` under `Sheet ID`.

7. Log: `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: Interaction Map sheet {id} with 5 tabs`

---

### Phase 1: People Discovery

**Resume check:** `read_sheet_values(range="People!A2:F2")`. If non-empty, report count and ask: "People tab has N entries. Skip to Phase 2 or re-run discovery?"

#### Steps

1. **Tier 1 + Tier 2 (authoritative source):**
   - Read tier tables from `references/inputs.md`
   - Write Tier 1 rows to People tab first, then Tier 2
   - These are the anchor — all subsequent discovery adds Tier 3 around them

2. **Gmail discovery:**
   ```
   search_gmail_messages(
     query="newer_than:90d {GMAIL_EXCLUSION_FILTER}",
     page_size=25,
     user_google_email="[CIRRIUS_EMAIL]"
   )
   ```
   - Parse unique From/To email addresses from results
   - Deduplicate against People tab (match by email)
   - New addresses = Tier 3 candidates

3. **Slack discovery:**
   - Search for the user's own messages to find active channels using the Slack plugin's search tool
     (verify tool name via `claude plugin list`; formerly `slack_search_public_and_private` under old MCP):
     ```
     <slack_search_tool>(query="from:<@[USER_SLACK_ID]>", response_format="concise", limit=20)
     ```
   - Extract unique channel names from results
   - For key channels, search for other participants (sequential, one channel at a time):
     ```
     <slack_search_tool>(query="in:{channel_name}", response_format="concise", limit=10)
     ```
   - Pull profiles for new Slack user IDs using the Slack plugin's user profile tool
     (verify tool name via `claude plugin list`; formerly `slack_read_user_profile` under old MCP) — sequential
   - Deduplicate against People tab by email or name

4. **Salesforce discovery:**
   ```
   soql_query(query="SELECT Name, Email, Title FROM User WHERE IsActive = true")
   ```
   - Merge any names/emails not already discovered
   - Deduplicate against People tab by email

5. **Assign Tier 3** to all newly discovered people.

6. **Write to People tab** after each source batch (Gmail batch → write, Slack batch → write, Salesforce batch → write). Use `value_input_option="RAW"`.

7. Report: "Phase 1 complete. {N} people in People tab (T1: {n}, T2: {n}, T3: {n})."

8. Log: `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Phase 1 complete: {N} people discovered (T1:{n}, T2:{n}, T3:{n})`

---

### Phase 2: Email Pull

**Resume check:** Read `Email Log!A2:A500`. Build set of person names already present. Compare against `People!A2:A100`. Process only missing names.

Page-size limiting per [pagination convention](./../_conventions/pagination.md) Pattern C. Tier-specific `page_size` values below.

#### Data Depth by Tier

| Tier | Received emails | Sent emails | `page_size` |
|------|----------------|-------------|-------------|
| 1 | 20 | 20 | 20 |
| 2 | 10 | 10 | 10 |
| 3 | 5-10 | 5-10 | 10 |

#### Steps

1. Read People tab. Sort by tier (process T1 → T2 → T3).

2. For each person not already in Email Log:
   - **Received emails:**
     ```
     search_gmail_messages(
       query="from:{person_email} {GMAIL_EXCLUSION_FILTER}",
       page_size={tier_page_size},
       user_google_email="[CIRRIUS_EMAIL]"
     )
     ```
   - **Sent emails:**
     ```
     search_gmail_messages(
       query="to:{person_email} {GMAIL_EXCLUSION_FILTER}",
       page_size={tier_page_size},
       user_google_email="[CIRRIUS_EMAIL]"
     )
     ```
   - Collect message IDs from both searches
   - Batch-fetch metadata (max 25 per call):
     ```
     get_gmail_messages_content_batch(message_ids=[...first 25...], format="metadata")
     ```
     If >25 IDs, make a second batch call for the remainder.
   - Build rows: `[Person name, Direction (Sent/Received), Date (YYYY-MM-DD), Subject, Snippet (first 200 chars), Thread ID]`

3. **Write after each TIER completes** — one batch write per tier:
   ```
   modify_sheet_values(
     range="Email Log!A{next_empty_row}:F{end_row}",
     values=tier_rows,
     value_input_option="RAW"
   )
   ```

4. After each tier write, report: "Tier {N} email pull complete. {N} rows written."

5. Tier 3 people may have zero emails — that is expected. Skip them silently.

6. Log: `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Phase 2 complete: {N} email rows in Email Log`

---

### Phase 3: Slack Pull

**Resume check:** Read `Slack Log!A2:A500`. Build set of person names already present. Compare against People tab (only people with Slack IDs). Process only missing names.

**CRITICAL: All Slack searches must be sequential. One call at a time. No parallelism.**

#### Data Depth by Tier (6-Month Lookback)

| Tier | Messages | `limit` |
|------|----------|---------|
| 1 | 20 | 20 |
| 2 | 10-15 | 15 |
| 3 | 5-10 | 10 |

Calculate the 6-month lookback date: `{today minus 6 months in YYYY-MM-DD}`. Use `after:{date}` in queries.

#### Steps

1. Read People tab. Filter to people with a Slack ID (column C non-empty). Sort by tier.

2. For each person not already in Slack Log (**one at a time, sequential**),
   call the Slack plugin's search tool (verify tool name via `claude plugin list`; formerly `slack_search_public_and_private` under old MCP):
   ```
   <slack_search_tool>(
     query="from:<@{slack_id}> after:{6_months_ago_date}",
     response_format="concise",
     limit={tier_limit}
   )
   ```
   - Extract from results: channel ID, channel name, channel type (public_channel / private_channel / im / mpim), date, message snippet (first 100 chars), thread status (Yes/No)
   - Build rows per Slack Log schema
   - **Group DMs (mpim) are high-signal** — they reveal informal working groups and decision-making clusters

3. **Write after each TIER completes:**
   ```
   modify_sheet_values(
     range="Slack Log!A{next_empty_row}:G{end_row}",
     values=tier_rows,
     value_input_option="RAW"
   )
   ```

4. After each tier write, report: "Tier {N} Slack pull complete. {N} rows written."

5. People with no Slack ID are skipped — that's expected. People with a Slack ID but zero results are also fine.

6. Log: `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Phase 3 complete: {N} Slack rows in Slack Log`

---

### Phase 4: Profile Synthesis

**Resume check:** Read `Interaction Profiles!A2:A100`. Compare against `People!A2:A100`. Synthesize only missing names.

**MANDATORY: Use Task sub-agents for synthesis. Do NOT hold all Email Log + Slack Log rows in main context.**

#### Steps

1. Read People tab for the full person list and tiers.

2. Identify people not yet in Interaction Profiles tab.

3. Delegate synthesis in batches of 5-8 people using Task sub-agents. Batch within tiers (Tier 1 first, then Tier 2, then Tier 3):

   ```
   Task(subagent_type="general-purpose", prompt="""
   You are synthesizing interaction profiles from email and Slack data in a Google Sheet.

   Sheet ID: {sheet_id}
   People to profile: {list of 5-8 names}
   User Google Email for MCP calls: [CIRRIUS_EMAIL]

   For each person:
   1. Read their Email Log rows: read_sheet_values on "Email Log" tab, filter column A for the person's name
   2. Read their Slack Log rows: read_sheet_values on "Slack Log" tab, filter column A for the person's name
   3. If a person has no rows in either log, still generate a profile noting "no email data" or "no Slack data"

   Generate a profile for each person as a JSON object:
   {
     "person": "Full Name",
     "email_freq": "High (N emails, cadence)" or "None",
     "slack_freq": "High (daily)" or "Moderate (weekly)" or "None",
     "primary_channels": "#channel1, #channel2, DM, email",
     "interaction_nature": "Multi-phrase description of relationship type and collaboration style",
     "topics": "Detailed comma-separated topics with parenthetical specifics",
     "dynamics": "Multi-sentence paragraph: who initiates, tone, formality, communication preferences",
     "key_threads": "Notable email subjects or Slack conversations",
     "summary": "2-3 sentence characterization of the relationship and interaction patterns"
   }

   Format rules for profile values:
   - email_freq/slack_freq: Include count and cadence, e.g., "High (16 emails, weekly)" not just "weekly"
   - interaction_nature: Multi-phrase, not single enum. E.g., "Delivery leadership peer, project co-management, AI adoption sounding board"
   - topics: Detailed with parenthetical specifics. E.g., "Project delivery (Tactile UAT, timeline risks), resource planning (staffing gaps, contractor onboarding)"
   - dynamics: Full paragraph describing the working dynamic
   - summary: Substantive 2-3 sentences, not generic

   Return ONLY a JSON array of profile objects. No commentary, no preamble, no markdown fencing.
   """)
   ```

4. Collect JSON from each sub-agent. Parse into rows.

5. **Write to Interaction Profiles tab after each sub-agent returns** (not just after each tier):
   ```
   modify_sheet_values(
     range="Interaction Profiles!A{next_row}:I{end_row}",
     values=batch_rows,
     value_input_option="RAW"
   )
   ```

6. Report after each batch: "Profiled {N} people (batch {M}). {remaining} remaining."

7. Log: `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Phase 4 complete: {N} profiles in Interaction Profiles tab`

---

### Phase 5: Vault People Note Update

**Resume check:** Glob `40_Resources/People/Person - *.md`. Compare filenames against `Interaction Profiles!A:A`. Identify:
- People with notes BUT unpopulated Interaction Profile (contains "To be populated by interaction-mapper")
- People with notes AND populated Interaction Profile → update with fresh data
- People with NO note → create new note

#### Steps

1. Read Interaction Profiles tab in full.
2. Read People tab for email, Slack ID, title, organization data.

3. **For each person with an EXISTING note:**
   - Read the existing `40_Resources/People/Person - {Name}.md`
   - Locate the `## Interaction Profile` section
   - Replace everything from `## Interaction Profile` through the end of `### Summary` content with fresh data
   - Update frontmatter fields if empty or different: `email`, `slack_id`, `organization`, `role_title`
   - Add `#tier/N` to frontmatter `tags` array if not already present
   - Do NOT modify: Key Facts, Context, Associated Areas/Projects, Interaction Log, Contact, dataview blocks (1-on-1s, SOARs)
   - Write the updated file

4. **For each person with NO existing note:**
   - Use the `people-note-creator` skill workflow (steps 1-6):
     - Name, Organization, Role/Title from People tab
     - Relationship: default "Colleague" (or "Client" if org differs from the user's company)
     - Email, Slack ID from People tab
     - Areas: relevant area tags from vault context
   - After note creation, update the `## Interaction Profile` section with synthesized data
   - Add `#tier/N` to frontmatter `tags`

5. **Interaction Profile format** (match the existing note style):
   ```markdown
   ## Interaction Profile

   > Auto-populated by the interaction-mapper skill. Manual edits welcome.

   - **Email Frequency:** {from profile, e.g., "High (16 emails, weekly)"}
   - **Slack Frequency:** {from profile, e.g., "Moderate (weekly)"}
   - **Primary Channels:** {from profile, e.g., "DM (primary), #project-alpha, #team-chat"}
   - **Interaction Nature:** {from profile, multi-phrase}
   - **Topics:** {from profile, detailed with parentheticals}
   - **Dynamics:** {from profile, multi-sentence paragraph}
   - **Last Updated:** {today's date YYYY-MM-DD}

   ### Summary

   {from profile, 2-3 substantive sentences}
   ```

6. Update `10_Command Center/Vault Index.md` People Registry for any NEW people added.

7. Report: "Phase 5 complete. {N} notes updated, {M} new notes created."

8. Log:
   ```
   [YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Phase 5 complete: {N} people notes updated, {M} created
   [YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Updated: 10_Command Center/Vault Index.md - added {M} new people
   ```

---

## Workflow: `/interaction-mapper-refresh` (Incremental Update)

Use when the sheet already exists and [USER_NAME] wants to pull new interaction data since the last run.

### Before Starting

1. Read `references/inputs.md` — Sheet ID is required. If missing, stop.
2. Read Email Log tab: for each person in column A, find their latest date in column C. This is `last_pull_date` per person.
3. Read Slack Log tab: same — find latest date per person in column E.

### Refresh Phase 1: Detect New People

- Run the same discovery sources as Phase 1 (Gmail 90-day, Slack channels, Salesforce)
- Compare against existing People tab
- Add only NEW people (not already in People tab) as Tier 3
- Report: "Found {N} new people since last run. Added to People tab as Tier 3."

### Refresh Phase 2: Incremental Email Pull

For each person in People tab:
- If they have zero Email Log rows → full pull (same as Phase 2 first-run)
- If they have existing rows → incremental:
  ```
  search_gmail_messages(
    query="from:{email} {GMAIL_EXCLUSION_FILTER} after:{last_pull_date}",
    page_size=10,
    user_google_email="[CIRRIUS_EMAIL]"
  )
  ```
- Append new rows to Email Log. Do NOT overwrite existing rows.
- Write after each tier.

### Refresh Phase 3: Incremental Slack Pull

For each person with a Slack ID:
- If they have zero Slack Log rows → full 6-month pull
- If they have existing rows → filter for messages after their latest date using the Slack plugin's search tool
  (verify tool name via `claude plugin list`; formerly `slack_search_public_and_private` under old MCP):
  ```
  <slack_search_tool>(
    query="from:<@{slack_id}> after:{last_pull_date}",
    response_format="concise",
    limit=10
  )
  ```
- Sequential only. Append new rows to Slack Log.
- Write after each tier.

### Refresh Phase 4: Re-Synthesize Changed Profiles

- Identify people who received new Email Log or Slack Log rows during this refresh
- Re-run Phase 4 synthesis (sub-agents) ONLY for those people
- Overwrite their existing row in Interaction Profiles tab (match on column A person name)

### Refresh Phase 5: Update Vault Notes

- Update only people whose Interaction Profiles changed during this refresh
- Update `Last Updated` date in each modified note
- Create new notes for any new Tier 3 people added in Refresh Phase 1

### Refresh Logging

Report at start: "Incremental refresh. {N} people have new data since {most_recent_date}."

Log: `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Interaction mapper refresh complete: {N} profiles updated, {M} new people added`

---

## Sheet Schema

### People Tab

| Column | Header | Content | Example |
|--------|--------|---------|---------|
| A | Name | Full name | "Ryan Wagner" |
| B | Email | Work email | "ryan.wagner@example.com" |
| C | Slack ID | Slack member ID | "U05608ARM8D" |
| D | Title | Job title | "Account Executive" |
| E | Team/Group | Department or team | "Sales" |
| F | Priority Tier | 1 / 2 / 3 | "1" |

### Email Log Tab

| Column | Header | Content | Example |
|--------|--------|---------|---------|
| A | Person | Name (from People tab) | "Ryan Wagner" |
| B | Direction | Sent / Received | "Received" |
| C | Date | YYYY-MM-DD | "2026-01-15" |
| D | Subject | Email subject line | "Project RFP Update" |
| E | Snippet | First 200 chars of body | "Hey, wanted to flag..." |
| F | Thread ID | Gmail thread ID | "18d4a2b3c4e5f6" |

### Slack Log Tab

| Column | Header | Content | Example |
|--------|--------|---------|---------|
| A | Person | Name (from People tab) | "Ryan Wagner" |
| B | Channel ID | Slack channel ID | "C05A1B2C3D4" |
| C | Channel Name | Channel name | "#project-rfp" |
| D | Channel Type | public_channel / private_channel / im / mpim | "private_channel" |
| E | Date | YYYY-MM-DD | "2026-01-20" |
| F | Message Snippet | First 100 chars | "Just got word from the team..." |
| G | Thread? | Yes / No | "No" |

### Interaction Profiles Tab

| Column | Header | Content | Example |
|--------|--------|---------|---------|
| A | Person | Name | "Ryan Wagner" |
| B | Email Freq | Count + cadence | "Moderate (15 emails, monthly)" |
| C | Slack Freq | Count + cadence | "Moderate (weekly)" |
| D | Primary Channels | Channel list | "DM, #sales-leadership" |
| E | Interaction Nature | Multi-phrase types | "Sales peer, pipeline coordination" |
| F | Topics | Detailed topics | "Client RFP (signing, timeline), New prospect (verbal)" |
| G | Dynamics | Paragraph | "Energetic sales partner..." |
| H | Key Threads | Notable subjects | "Client RFP signing, prospect verbal" |
| I | Summary | 2-3 sentences | "Account Executive and sales collaborator..." |

---

## Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) {Phase description} | Interaction Mapper
```

Examples:
```
[2026-02-22 14:00] ACTION ([AGENT_NAME]) Created: Interaction Map sheet 1abc2def3ghi with 5 tabs | Interaction Mapper Phase 0
[2026-02-22 14:30] ACTION ([AGENT_NAME]) Phase 1 complete: 34 people discovered (T1:8, T2:8, T3:18) | Interaction Mapper
[2026-02-22 15:00] ACTION ([AGENT_NAME]) Phase 2 complete: 412 email rows in Email Log | Interaction Mapper
[2026-02-22 15:45] ACTION ([AGENT_NAME]) Phase 3 complete: 178 Slack rows in Slack Log | Interaction Mapper
[2026-02-22 16:15] ACTION ([AGENT_NAME]) Phase 4 complete: 34 profiles synthesized | Interaction Mapper
[2026-02-22 16:45] ACTION ([AGENT_NAME]) Phase 5 complete: 26 notes updated, 8 created | Interaction Mapper
```
