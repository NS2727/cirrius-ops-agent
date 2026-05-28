---
description: "Generate Cirrius-focused daily standup for Slack"
---

# Cirrius Standup Generator

Generate a daily standup update for [USER_NAME]'s Cirrius Solutions team Slack channel. Only includes Cirrius/[CIRRIUS_ROLE]-related items — excludes personal, [BUSINESS_ENTITY_1] (STRs), [BUSINESS_ENTITY_2], and community activities.

## Context (INPUT)

**Cirrius-Related Sources:**
- Area COP: `30_Areas/Area - Cirrius/COP - Cirrius.md`
- Project COPs: `20_Projects/COP - AI Agent Lab.md`, `20_Projects/COP - RAISE - Agent Rollout 2026.md`
- Daily Notes: `50_Log/Daily Notes/YYYY-MM-DD - Daily Note.md`
- **Calendar:** gws CLI (`cirrius-google list` → get credentials path for [CIRRIUS_EMAIL] account → `gws calendar +agenda --calendar primary`)
- **Email:** gws CLI (`gws gmail +triage`)

**IMPORTANT — Google Account:** Always use the account with label matching [CIRRIUS_EMAIL] from `cirrius-google list`. Never use personal or other business accounts.

**Filter Criteria — INCLUDE only:**
- Tasks in `COP - Cirrius.md`
- Tasks in Cirrius-related Project COPs (`COP - AI Agent Lab.md`, `COP - RAISE - Agent Rollout 2026.md`)
- Tasks tagged `#role/[CIRRIUS_ROLE_TAG]`
- Top 3 tasks from today's daily note IF they relate to Cirrius/[CIRRIUS_ROLE] work
- Decision Points within 48 hours from any Cirrius-related COP
- Calendar events from Cirrius Google Workspace (work meetings only)
- Unread Gmail threads requiring action (Cirrius inbox)

**Filter Criteria — EXCLUDE:**
- Anything in non-Cirrius Area COPs (e.g., `COP - [BUSINESS_ENTITY_1].md`, personal areas)
- Non-Cirrius Project COPs
- Personal habits, personal tasks
- Personal calendar events (blocked time, personal, etc.)
- Marketing emails, automated notifications, newsletters
- [PERSONAL_PROJECT] or other non-Cirrius personal projects

**Date Logic:**
- "Yesterday" = most recent weekday (skip weekends for Monday standups)
- "Today" = current date

## Process (PROCESS)

1. **Determine dates**
   - Today's date
   - Yesterday's date (or Friday if today is Monday)

2. **Find Yesterday's Completions (Cirrius only)**
   - Check yesterday's daily note for completed tasks (✅) related to Cirrius/[CIRRIUS_ROLE]
   - Check yesterday's daily note `## 📝 Notes / Log` section for Cirrius-related work items
   - Check `COP - Cirrius.md` Tasks section for tasks with completion date = yesterday
   - Check Cirrius-related Project COPs for tasks completed yesterday
   - Deduplicate if same task appears in multiple places
   - **Filter Notes/Log:** Only include items mentioning Cirrius, [CIRRIUS_ROLE], clients, or other clear Cirrius work. Exclude non-work areas, personal items, community, [AGENT_NAME]/vault items.

3. **Find Today's Tasks (Cirrius only)**
   - Read today's daily note Top 3 section — include items related to Cirrius/[CIRRIUS_ROLE]
   - Check today's daily note `## 📝 Notes / Log` section for Cirrius-related planned work
   - Check `COP - Cirrius.md` Tasks section for tasks due today
   - Check Cirrius-related Project COPs for tasks due today
   - Check Decision Points within 48 hours from Cirrius-related COPs — include as "Upcoming" items
   - Deduplicate and prioritize Top 3 items first
   - **Filter Notes/Log:** Same filter as step 2 — only Cirrius business items

4. **Pull Today's Calendar via gws CLI**
   - Resolve credentials for the [CIRRIUS_EMAIL] account:
     ```bash
     CREDS=$(cirrius-google list 2>/dev/null | python3 -c "import sys,json; accts=json.load(sys.stdin)['accounts']; print(next(a for a in accts if a.get('label','').lower()=='cirrius')['credentials_path'])") 2>/dev/null
     [ -f "$CREDS" ] || { echo "GAP: cirrius-google [CIRRIUS_EMAIL] credentials missing — log gws blindspot and continue"; }
     ```
   - Run:
     ```bash
     GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws calendar +agenda --calendar primary
     ```
   - If the command succeeds:
     - Extract meeting titles, times, and attendee counts
     - **Filter:** Only include work meetings with attendees (skip "Blocked" time blocks, personal events, lunch blocks)
     - Sort by start time
   - If the command fails (no account connected, credentials expired):
     - Skip the Meetings section entirely (graceful fallback)
     - Do NOT show an error or mention the missing calendar

5. **Pull Unread Email Summary via gws CLI**
   - Run:
     ```bash
     GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws gmail +triage
     ```
   - If the command succeeds:
     - Count total unread threads
     - Identify threads needing action (from known people, client names, internal team)
     - **Filter:** Exclude marketing, automated notifications, newsletters, calendar invites
     - Summarize as: "[X] unread — [key thread 1], [key thread 2]" (max 3 highlighted threads)
   - If the command fails:
     - Skip the Inbox section entirely (graceful fallback)
     - Do NOT show an error

6. **Format for Slack**

## Output Format (OUTPUT)

Output a clean, copy-paste ready standup message:

```
**[Day of Week] [M/D]**

**Yesterday:**
• [Completed task 1]
• [Completed task 2]
• [Completed task 3]

**Today:**
• [Planned task 1]
• [Planned task 2]
• [Planned task 3]

**Meetings:** _(only if calendar gws call succeeded)_
• [Time] - [Meeting title] ([attendee count])
• [Time] - [Meeting title] ([attendee count])

**Inbox:** _(only if Gmail gws call succeeded)_
• [X] unread — [key thread from sender re: subject], [key thread 2]

_"[Random quote from [USER_NAME]'s mission document]"_
— _This standup update was generated by [AGENT_NAME], [USER_NAME]'s second brain_
```

**Quote Selection:**
Randomly select ONE quote from [USER_NAME]'s favorite phrases in `10_Command Center/My Mission Document.md`. Read the "My Favorite Phrases, Quotes, and Mantras" section at runtime and pick one randomly. If no quotes are configured, omit the quote line from the standup.

**Formatting Rules:**
- Use bullet points (•) not dashes
- Keep task descriptions concise (< 10 words each)
- No wiki-links or markdown formatting beyond bold
- No hashtags or metadata
- Maximum 5 items per section (prioritize most important)
- If no items for a section, write "• No updates"
- **Meetings section:** Only include if gws calendar call succeeded; omit entirely if unavailable
- Meeting times in 12-hour format (e.g., "9:00 AM", "2:30 PM")
- Meeting attendee count in parentheses (e.g., "(5 attendees)")
- **Inbox section:** Only include if gws Gmail call succeeded; omit entirely if unavailable
- Inbox summary: total unread count + max 3 highlighted threads (sender + brief subject)
- Quote appears in italics at the bottom with [AGENT_NAME] attribution

**CRITICAL — Final Response Rule (for non-interactive mode compatibility):**
Your final response text MUST contain the complete, formatted standup message — the full block shown in the Output Format section above. This is non-negotiable because in `-p` (print) mode the final response is the ONLY text captured. Do not summarize, abbreviate, or reference "above." The standup IS your response.

After the standup block, add on a new line:
"Standup ready — copy and paste above into Slack."
</output>
