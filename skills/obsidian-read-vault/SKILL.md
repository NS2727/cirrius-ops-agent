---
name: obsidian-read-vault
description: |
  Load and understand [USER_NAME]'s Obsidian vault structure, areas, projects, and people.
  Use when: (1) Starting a new session, (2) After context compaction via /prime,
  (3) Before creating or modifying vault notes, (4) When asked about vault contents,
  structure, or organization, (5) When needing to find or reference existing notes.
triggers: ["read my vault", "load vault", "obsidian vault", "prime vault", "what's in my vault", "vault structure"]
---

# Obsidian Vault Reader

Load vault context for [USER_NAME]'s PARA-organized Obsidian vault.

## Quick Start

Read these files in order:

1. `10_Command Center/Vault Index.md` — Areas, projects, people
2. `00_INBOX/Inbox Tasks.md` — Open tasks

## Vault Structure

```
00_INBOX/           → Quick capture, Inbox Tasks, [AGENT_NAME] Task Outputs
10_Command Center/  → Vault Index, Mission, SOPs, dashboards
30_Areas/           → Long-term responsibility (your Areas from Vault Index)
20_Projects/        → Active projects (P - Role - Outcome - Due.md)
40_Resources/       → Knowledge library by topic
50_Log/Daily Notes/ → Daily notes (YYYY-MM-DD - Daily Note.md)
70_Archive/         → Completed items, [AGENT_NAME] Tasks - Completed.md
```

## Key Conventions

**Frontmatter fields:** `type`, `description`, `status`, `area`, `primary_role`, `tags`, `_ai.created_by`

**Naming patterns:**
- Area COPs: `30_Areas/Area - {Name}/COP - {Name}.md` (authoritative area file)
- Project COPs: `20_Projects/COP - {Project Name}.md` (authoritative project file)
- Meetings: `Meeting - YYYY-MM-DD - Title.md`
- Area folders: `Area - Name/` (contain COP + subfolders like Meetings/, Resources/)

**Task emoji (exact Unicode):** 📅 (due), ✅ (done), ❌ (cancelled), 🔁 (recurring)

**Never modify:** `tasks`/`dataview` code blocks, wiki-links `[[...]]`

## After Loading

Report status:

```
**Session Ready**
- Vault context loaded
- [X] pending tasks ([Y] high priority)
- Ready for instructions, or I can start on [top task]
```

## Deep Context (When Needed)

For specific tasks, also read:
- `10_Command Center/My Mission Document.md` — [USER_NAME]'s values, roles, context
- `10_Command Center/Vault SOPs.md` — Full system documentation

## Full Context (for /prime)

When called via `/prime`, also load these for deeper session awareness:
- `30_Areas/*/COP - *.md` — All Area COPs (the authoritative source for each area's status, priorities, metrics, and running estimate)
- `20_Projects/COP - *.md` — All Project COPs (the authoritative source for each project's status, critical tasks, end state, and running estimate)
- `50_Log/Session Scratch/session-scratch.md` — Uncompacted session observations for cross-session continuity

**COP files are the single source of truth** for Areas and Projects. When assessing status, checking priorities, or making recommendations, always reference the COP — not legacy Area or Project files.

These leverage the 1M token context window to provide COP-level awareness
throughout the session without needing mid-session file reads.
