---
type: vault_index
description: "Machine-readable registry of ${USER_NAME}'s vault areas, projects, and people. Read by /prime at session start."
---

# Vault Index

This index provides a machine-readable reference for Claude Code to understand the vault structure without scanning all files.

## Areas

<!-- CUSTOMIZE: Add your life/work responsibility domains -->

| Area ID | Name | Folder Path | Primary Role |
|---------|------|-------------|--------------|
| work | [Your Company/Org] | 30_Areas/Area - [Company] | [role] |
| personal | Personal Growth | 30_Areas/Area - Growth | - |

## Active Projects

<!-- CUSTOMIZE: Add your active projects -->

| Project | Area | Due | Status | Description |
|---------|------|-----|--------|-------------|

## People Registry

<!-- CUSTOMIZE: Add people you interact with regularly -->

| ID | Name | Context |
|----|------|---------|

## Task Queues

| Queue | Owner | Purpose | Check Frequency |
|-------|-------|---------|-----------------|
| [[${AGENT_NAME} Tasks]] | Claude Code | Structured tasks for AI autonomous execution | Session start |
| [[Inbox Tasks]] | ${USER_NAME} | Quick capture human task inbox | - |

**Claude Code:** Always check [[${AGENT_NAME} Tasks]] at session start for pending work.

## Claude Code Commands

| Command | Purpose |
|---------|---------|
| `/create-daily-note [date]` | Generate daily note from template |
| `/command-create <desc>` | Create a new slash command |
| `/prime` | Re-run session priming after context loss |
| `/standup` | Generate daily standup for Slack |
| `/memory-compact` | Standalone memory compaction without full review |

## Folder Structure Quick Reference

```
00_INBOX          - Capture area for unsorted items
10_Command Center - Mission, SOPs, dashboards, this index
30_Areas          - Long-term responsibility domains
20_Projects       - Active projects with defined outcomes
40_Resources      - Knowledge library by topic
50_Log/Daily Notes/  - Daily notes
50_Log/Session Scratch/ - Agent session log
60_Templates      - Note templates
70_Archive        - Completed/closed items
```

## Tag Categories (Frontmatter)

<!-- CUSTOMIZE: Update role tags to match your roles -->

**Roles:** `#role/[your_primary_role]`, `#role/[role_2]`, `#role/[role_3]`

See `10_Command Center/Tag Strategy.md` for the full tag taxonomy.

**Content Types:** `#kind/resource_note`, `#kind/meeting`, `#kind/idea`, `#kind/quote`

**Review Frequency:** `#review/weekly`, `#review/monthly`, `#review/annual`

**Inline (Tasks Only):** `#top3`, `#10min`, `#status/*`

## Update Log

- [DATE]: Initial vault setup via ${AGENT_NAME} System
