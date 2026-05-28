# /prime

Load full vault context and [AGENT_NAME] capabilities for a productive session.

## When to Use

- At the start of every new session
- After context compaction or long conversations
- Before complex tasks requiring full vault awareness
- When [AGENT_NAME] seems confused about structure or capabilities

## Actions

### Agent Teams Mode (if available)

If Agent Teams is enabled (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`), spawn a team for parallel context loading:

**Spawn 3 teammates:**

1. **vault-reader** — "Read and summarize these files, then message me the key details: (0) Read `<vault>/.claude/cirrius-config.json` — report user.name, agent.name, user.cirrius_role, and whether file was found. (1) `10_Command Center/Vault Index.md` — report counts of areas, projects, people. (2) `10_Command Center/My Mission Document.md` — note [USER_NAME]'s current roles and priorities. (3) `10_Command Center/Vault SOPs.md` — note any recent changes. (4) `10_Command Center/Tag Strategy.md` — note tag categories. (5) `10_Command Center/[AGENT_NAME] Memory Bank.md` — report last_compacted date and any recent context entries. (6) `50_Log/Session Scratch/session-scratch.md` — report count of uncompacted observations and their types."

2. **cop-scanner** — "Glob `30_Areas/*/COP - *.md` and `20_Projects/COP - *.md`. For each COP, extract YAML frontmatter (domain, status, priority, due, review_cycle, last_updated, updated_by). Read the `## Conclusions & Recommendations` section (stop at next `##`). Count open RFIs (status = open or in-progress). Find next Decision Point (earliest date >= today). Flag: (a) any COP where last_updated + review_cycle < today (overdue review), (b) any red or amber status, (c) any remaining `{{needs-input}}` placeholders. Message me a COP index table and alerts."

3. **task-inventory** — "Do these things and message me results: (1) Read `00_INBOX/Inbox Tasks.md` — count open tasks, note any with near due dates. (2) List files in `00_INBOX/` beyond the task queue. (3) Scan `plugin/skills/*/SKILL.md` — list each skill name. (4) Scan `plugin/commands/*.md` — list each command. (5) Check `40_Resources/Agent_docs/` for reference guides."

**Lead waits** for all teammates to report, then synthesizes into the status report. After receiving all messages, clean up the team.

**If Agent Teams is NOT available**, fall back to sequential mode below.

### Sequential Mode (fallback)

#### 0. Load Personalization Config

Read `<vault>/.claude/cirrius-config.json` (use [vault-path-resolution](./../skills/_conventions/vault-path-resolution.md) to find vault root first).

- If found: cache all identity values per [personalization convention](./../skills/_conventions/personalization.md). Log: `Config loaded — [USER_NAME] / [AGENT_NAME] / [CIRRIUS_ROLE]`.
- If not found: warn user. Continue with token labels as fallback.

#### 1. Load Vault Structure

Read and internalize these files:

| File | Purpose |
|------|---------|
| `10_Command Center/Vault Index.md` | Areas, projects, people registry |
| `10_Command Center/My Mission Document.md` | [USER_NAME]'s values, roles, life context |
| `10_Command Center/Vault SOPs.md` | System conventions and workflows |
| `10_Command Center/Tag Strategy.md` | Tag taxonomy and usage |
| `10_Command Center/[AGENT_NAME] Memory Bank.md` | Persistent memory and context |

#### 2. Load COPs (Common Operating Pictures)

Glob `30_Areas/*/COP - *.md` and `20_Projects/COP - *.md`. For each COP:
- Extract YAML frontmatter: domain, status, priority, due, review_cycle, last_updated
- Read `## Conclusions & Recommendations` section (stop at next `##`)
- Count open RFIs (status = open or in-progress)
- Find next Decision Point (earliest date >= today)

**Flag alerts:**
- Overdue reviews: `last_updated` + `review_cycle` < today
- Red or amber status COPs
- Any remaining `{{needs-input}}` placeholders (unfilled sections needing [USER_NAME]'s input)
- Decision Points within 7 days

#### 3. Load Session Scratch

Read `50_Log/Session Scratch/session-scratch.md`:
- Note count of uncompacted observations
- Review recent observations for cross-session continuity
- Flag if compaction is overdue (>7 days since `last_compacted` in Memory Bank)

#### 4. Check Task Queue

**[USER_NAME]'s Task Queue** — Read `00_INBOX/Inbox Tasks.md`:
- Count open tasks
- Note any with due dates or priority markers (#top3, #10min)
- These are [USER_NAME]'s personal tasks (not for [AGENT_NAME] to execute)

**Inbox Items** — Scan `00_INBOX/` folder:
- List any notes/files beyond the task queue
- These are unsorted items waiting for [USER_NAME] to process

#### 5. Inventory [AGENT_NAME] Capabilities

Scan the plugin folder for all capabilities:

**Skills** (`plugin/skills/*/SKILL.md`):
- List each skill name and its trigger/purpose
- Note any with reference materials in `references/` subfolder

**Commands** (`plugin/commands/*.md`):
- List available slash commands and brief purpose

**Reference Guides** (`40_Resources/Agent_docs/`):
- Note any reference guides available for context

### 6. Report Status

Provide a comprehensive but concise report:

```
**Session Primed**

🪪 **Identity:** [AGENT_NAME] / [USER_NAME] / [CIRRIUS_ROLE] (from cirrius-config.json ✓)
_Or if config missing:_ **Identity:** Config not found — using placeholder labels ⚠️

📁 **Vault Context**
- Areas: [count] active
- Projects: [count] active ([high priority count] high priority)
- People: [count] in registry
- Session scratch: [X] uncompacted observations
- Last compaction: [date] ([days] days ago)

📊 **COP Status**

**Areas:**
- [Area 1]: [status-color] | Last assessed [date] | [N] open RFIs
- [Area 2]: [status-color] | Last assessed [date] | [N] open RFIs

**Projects:**
- [Project 1]: [status-color] | Due [date] | [N] open RFIs | Next decision: [date]
- [Project 2]: [status-color] | Due [date] | [N] open RFIs

**Alerts:**
- [Overdue reviews, red/amber COPs, upcoming Decision Points, unfilled {{needs-input}} sections]

📋 **[USER_NAME]'s Tasks** (Inbox Tasks.md)
- [X] open tasks
- Due soon: [list any with near due dates]

📥 **Inbox Items** (unsorted)
- [X] items awaiting triage
- [list filenames if any]

🔧 **[AGENT_NAME] Capabilities**
- Skills: [list names]
- Commands: [list names]
- Reference Guides: [list names if any]

Ready for instructions.
```

## Notes

- Keep the report scannable — use the format above
- The Mission Document informs tone and priorities but doesn't need to be quoted
- If any files are missing, note it and continue with what's available
- [USER_NAME]'s tasks are for awareness only — don't offer to work on them unless asked
- If session scratch has 10+ observations, suggest running `/memory-compact`
- Agent Teams mode uses more tokens but loads faster; sequential is the reliable fallback
- **COP files are the single source of truth** for Areas and Projects — always reference them over legacy files
- COP frontmatter is loaded for the index; full COP content is loaded on demand during the session
