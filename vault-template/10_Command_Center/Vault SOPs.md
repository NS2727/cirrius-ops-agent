---
title: ${USER_NAME}'s Obsidian Vault SOPs
owner: ${USER_NAME}
last_updated: "2026-02-06"
review_schedule: quarterly
---

# ${USER_NAME}'s Obsidian Vault SOPs

> **TL;DR:** A PARA-based Obsidian vault for mission-driven life management, enhanced by ${AGENT_NAME} (Claude Code AI agent). Capture in `00_INBOX/`, organize into Areas/Projects/Resources, review weekly.

## Definition of Done (A Well-Maintained Vault)

Your vault is healthy when:
- [ ] `00_INBOX/` has < 5 unsorted items
- [ ] All active projects have clear next actions
- [ ] Weekly review completed within the last 7 days
- [ ] No stale items in `00_INBOX/`
- [ ] No orphan notes (everything linked to an Area, Project, or Resource folder)

---

## Quick Start

**New to this vault?**

1. Read [[My Mission Document]] — your north star
2. Skim this SOP — understand the structure
3. Start capturing in `00_INBOX/Inbox Tasks.md`
4. Process inbox during weekly review

**Returning after time away?**

1. Check `00_INBOX/` for unsorted items
2. Check today's daily note for priorities and status
3. Run weekly review if overdue

**Using ${AGENT_NAME} (Claude Code)?**

1. Start session → ${AGENT_NAME} runs `/prime` automatically
2. Say what you need → ${AGENT_NAME} suggests or executes
3. Tell ${AGENT_NAME} what you need — it executes in-session or via routines

---

## System Purpose

This vault operationalizes your mission:

> **[YOUR MISSION STATEMENT — Fill in from My Mission Document]**

The system supports:
- **Aligned action** — Every project connects to mission and roles
- **Disciplined execution** — Nothing falls through cracks
- **Continuous improvement** — Weekly reviews refine the system
- **AI augmentation** — ${AGENT_NAME} handles routine work, freeing you for judgment calls

---

## Folder Structure

```
00_INBOX/           → Capture area, task queues
10_Command Center/  → Mission, SOPs, ${AGENT_NAME} Memory Bank
30_Areas/           → Long-term responsibility domains (never complete)
20_Projects/        → Active work with defined outcomes (complete and archive)
40_Resources/       → Knowledge library by topic
50_Log/Daily Notes/ → Daily notes (YYYY-MM-DD - Daily Note.md)
50_Log/Session Scratch/ → Agent session log; compacted weekly
60_Templates/       → Note templates
70_Archive/         → Completed/closed items
```

### Folder Roles

| Folder | Purpose | Examples |
|--------|---------|----------|
| `00_INBOX/` | Unsorted capture, task queue | Quick notes, Inbox Tasks, ${AGENT_NAME} Task Outputs |
| `10_Command Center/` | System configuration, north star docs | Mission Document, this SOP, ${AGENT_NAME} Memory Bank |
| `30_Areas/` | Ongoing life domains you maintain; each has a COP file | [Your areas from Vault Index] |
| `20_Projects/` | Time-bound work with clear "done"; each has a COP file | [Your projects] |
| `40_Resources/` | Reference material, knowledge | Book notes, topic guides, ${AGENT_NAME} docs |
| `50_Log/` | Time-based records | Daily notes (`Daily Notes/`), agent session log (`Session Scratch/`) |
| `60_Templates/` | Note templates for consistency | Project template, meeting template |
| `70_Archive/` | Completed projects, past seasons | Finished projects, old area snapshots, ${USER_NAME} Inbox Tasks - Completed, Archived ${AGENT_NAME} Task Outputs |

---

## Working with ${AGENT_NAME}

${AGENT_NAME} is your AI coworker (Claude Code) configured for this vault. ${AGENT_NAME} can read, create, and organize notes while respecting vault conventions.

### What ${AGENT_NAME} Does

| Capability | Description |
|------------|-------------|
| **Creates notes** | Meetings, COPs, daily notes — properly formatted and filed |
| **Manages COPs** | Creates, updates, assesses, and briefs on Common Operating Pictures |
| **Manages tasks** | Executes tasks in-session or via Claude Routines; captures to Inbox |
| **Runs workflows** | Standups, weekly reviews, memory compaction, inbox triage, COP assessments |
| **Searches vault** | Finds information across Areas, Projects, Resources |
| **Follows conventions** | Uses templates, correct naming, updates vault index |

### What ${AGENT_NAME} Doesn't Do

- Modify existing notes without asking (creates freely, edits with permission)
- Make judgment calls on ambiguous requests (asks clarifying questions)
- Access external systems without MCP setup (Google Calendar, etc. — in progress)

### Commands (Slash Commands)

Type these in Claude Code to trigger specific workflows:

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `/prime` | Load vault context | Session start, after context loss |
| `/create-daily-note` | Generate today's daily note | Morning routine |
| `/standup-cirrius` | Generate Cirrius standup for Slack | Before Slack standup |
| `/memory-compact` | Compact session observations to Memory Bank — archives session-scratch, routes by type (project → COPs, people → people notes, user/agent-meta → MB) | Mid-week or before breaks |
| `/publish-agent` | Sync improved vault files to GitHub repo | After skill/command changes |
| `/command-create <desc>` | Create a new slash command | Automating new workflows |

### Skills (Automatic Triggers)

Skills activate automatically when you use trigger phrases:

| Skill | Triggers | What It Does |
|-------|----------|--------------|
| **obsidian-read-vault** | Session start, vault questions | Loads vault structure and context |
| **obsidian-meeting-note** | "meeting note", "meeting with...", "log meeting" | Creates meeting note from template |
| **cop-manager** | "cop", "create cop", "cop brief", "cop assess", "update cop" | Create, update, assess, brief COPs |
| **capture-to-inbox** | "capture this", "quick note", "remind me to" | Fast capture to Inbox Tasks |
| **skill-creator** | "create a skill", "new skill" | Guide for building new skills |
| **agent-reference-guide** | "reference guide", "document for agent" | Create reference guides for ${AGENT_NAME} |
| **people-note-creator** | "person note", "add person", "new contact" | Create person notes for relationship tracking |
| **inbox-triage** | "clean inbox", "triage inbox", "inbox zero" | Archive completed tasks, triage open tasks using PARA |
| **google-workspace** | "send email", "check my calendar", "search Drive" | Google Workspace: Gmail, Calendar, Drive, Docs, Sheets |
| **clickup** | "create task", "track time", "start timer", "ClickUp" | ClickUp MCP: tasks, time tracking, docs, chat |

### ${AGENT_NAME}'s Memory

${AGENT_NAME} maintains context across sessions via:

| File | Purpose |
|------|---------|
| [[${AGENT_NAME} Memory Bank]] | Persistent memory — user preferences, workflow patterns, agent friction/gaps |
| `50_Log/Session Scratch/session-scratch.md` | Session observations — compacted weekly |

**Memory is updated:**
- On-demand via `/memory-compact`
- Archives session-scratch to 70_Archive/Session_Scratch/{date}.md after each run
- Extracts from COP Situation Logs (since last_compacted) + session-scratch — not daily notes
- Manually when you tell ${AGENT_NAME} to remember something

### Delegating Work to ${AGENT_NAME}

**Quick capture (your tasks):**
> "Remind me to call Mike about the deployment"
→ Adds to `Inbox Tasks.md`

**Immediate execution:**
> "Create a meeting note for my call with Lisa about Experian"
→ ${AGENT_NAME} creates the note now

### Common ${AGENT_NAME} Workflows

**Morning startup:**
1. Open Claude Code → ${AGENT_NAME} primes automatically
2. "Create today's daily note" → generates daily note
3. "Generate my standup" → `/standup-cirrius` output
4. Tell ${AGENT_NAME} what you need

**Capturing during work:**
- "Quick note: follow up with Ryan on pricing" → Inbox Tasks
- "Meeting note for the AI Agent Lab sync" → Creates note, prompts for details
- Mobile access → Use Claude Code's `/remote-control`

**End of week:**
- "Run weekly review" → Full workflow with mission reflection
- Or: "Compact memory" → Just memory compaction without full review

---

## Task Management

### Task Queue

One queue in your vault — **Inbox Tasks** — your quick-capture checklist. ${AGENT_NAME} executes tasks you tell it about in-session or via Claude Routines.

**Format:** `- [ ] Verb - Object #role #status 📅 Due Date`

```markdown
- [ ] Call Mike about deployment #role/[your_role] 📅 2026-02-05
- [ ] Research QuickBooks MCP #10min
- [ ] [Personal task example] #role/[your_role]
```

**Use for:**
- Quick capture during calls/meetings
- Tasks requiring human judgment
- Personal reminders

**Output files:** ${AGENT_NAME} task outputs (plans, research, reports) land in `00_INBOX/${AGENT_NAME} Task Outputs/` for ${USER_NAME}'s review. After review, outputs are archived to `70_Archive/Archived ${AGENT_NAME} Task Outputs/`.

**Scheduled work** (daily note, weekly review, etc.) runs via **Claude Routines** in the Claude Desktop app.

### Task Syntax (Obsidian Tasks Plugin)

Use exact Unicode emoji:

| Emoji | Meaning | Example |
|-------|---------|---------|
| 📅 | Due date | `📅 2026-02-05` |
| ✅ | Completed | `✅ 2026-02-03` |
| ❌ | Cancelled | `❌ 2026-02-03` |
| 🔁 | Recurring | `🔁 every day` |

**Priority tags:** `#top3` (daily priorities), `#10min` (quick wins)

---

## Core Concepts

### PARA in This Vault

| Component | Definition | Key Question |
|-----------|------------|--------------|
| **Areas** | Ongoing responsibility domains | "What do I maintain?" |
| **Projects** | Outcomes with a finish line | "What am I completing?" |
| **Resources** | Knowledge that supports judgment | "What do I reference?" |
| **Archives** | Completed work, past seasons | "What's done but worth keeping?" |

### Mission & Roles

Your [[My Mission Document]] anchors everything:

- **Mission** → Why you exist and act
- **Values** → How you behave (from your Mission Document)
- **Roles** → Where you express the mission ([Your roles from Mission Document])
- **Habits** → Daily embodiment of the mission

**Revisit during weekly review** to prevent drift.

### Inbox vs Log

| Folder | Purpose | Content |
|--------|---------|---------|
| `00_INBOX/` | Capture — things not yet sorted | Unsorted notes, task queues |
| `50_Log/` | Record — what actually happened | Daily notes, weekly reviews |

---

## Tag Strategy

Tag taxonomy has moved to its own file: see `10_Command Center/Tag Strategy.md`.

---

## Naming Conventions

| Type | Pattern | Example |
|------|---------|---------|
| **Daily Notes** | `YYYY-MM-DD - Daily Note.md` | `2026-02-04 - Daily Note.md` |
| **Weekly Reviews** | `YYYY-Www - Weekly Review.md` | `2026-W06 - Weekly Review.md` |
| **Area COPs** | `COP - {Name}.md` in `30_Areas/Area - {Name}/` | `COP - Cirrius.md` |
| **Project COPs** | `COP - {Name}.md` in `20_Projects/` | `COP - AI Agent Lab.md` |
| **Meetings** | `Meeting - YYYY-MM-DD - Title.md` | `Meeting - 2026-02-04 - AI Agent Lab Sync.md` |
| **Books** | `Book - Author - Short Title.md` | `Book - Covey - Seven Habits.md` |
| **Ideas** | `Idea - Working Title.md` | `Idea - Limitations of Human Mind.md` |

---

## Templates

Templates live in `60_Templates/`. Use Obsidian's Templates plugin or ask ${AGENT_NAME} to create notes from them.

| Template | Purpose | Location |
|----------|---------|----------|
| Daily Note | Daily planning and reflection | `60_Templates/Template - Daily Note.md` |
| Weekly Review | Weekly review workflow | `60_Templates/Template - Weekly Review.md` |
| COP - Area | Area Common Operating Picture | `60_Templates/COP - Area.md` |
| COP - Project | Project Common Operating Picture | `60_Templates/COP - Project.md` |
| Meeting Notes | Meeting capture | `60_Templates/Template - Meeting Notes.md` |
| Book Note | Book summaries | `60_Templates/Template - Book Note.md` |
| Idea Seed | Writing/thinking seeds | `60_Templates/Template - Idea Seed.md` |

**${AGENT_NAME} uses these automatically** when creating notes via skills.

---

## Operational Rhythms

### Daily (10-20 min)

1. **Morning:**
   - Open daily note (or ask ${AGENT_NAME}: "create today's daily note")
   - Set Top 3 priorities aligned with mission/roles
   - Check calendar (or wait for Google Workspace MCP)
   - Generate standup if needed (`/standup-cirrius`)

2. **During day:**
   - Capture to `00_INBOX/` — don't organize in the moment
   - Ask ${AGENT_NAME} for quick notes, meeting notes as needed

3. **Evening:**
   - Fill in daily note reflection
   - Mark completed tasks

### Weekly (30-60 min)

Run `/memory-compact` or manually:

1. **Return to Mission** — Read [[My Mission Document]], reflect on alignment
2. **Review Roles** — Check each role for attention needed
3. **Responsibility Check** — Walk through Areas, note what needs focus
4. **Project Execution** — Update project statuses, define next actions
5. **Learning Review** — What did you read/learn? Any insights to capture?
6. **Calendar Audit** — Review past week, prep coming week
7. **Choose Focus** — One thing that would make next week successful
8. **Process Inbox** — Clear `00_INBOX/` to < 5 items
9. **Gratitude & Reflection** — End with thankfulness

### Monthly/Quarterly (Optional)

- Deep review of all Areas
- Prune Projects (archive what's done or dead)
- Reassess learning focus
- Refine mission/habits if needed

---

## Frontmatter Conventions

All notes use YAML frontmatter:

```yaml
---
type: project          # Note type (project, area, meeting, etc.)
description: "Brief description for ${AGENT_NAME} context"
status: active         # active, completed, on_hold
area: [area_id]        # Area ID from Vault Index
primary_role: [role]   # Primary role tag (without #role/)
due: "2026-03-31"      # Quote dates
tags: ["#role/[your_role]"]    # Quote tags in arrays
_ai:
  created_by: ${AGENT_NAME_LOWERCASE}    # If ${AGENT_NAME} created this note
---
```

**Required fields:** `type`, `description`
**Quote dates and tags** — Prevents YAML parsing issues

---

## Key Reference Files

| File | Purpose |
|------|---------|
| [[My Mission Document]] | North star — Mission, Values, Roles |
| [[${AGENT_NAME} Memory Bank]] | ${AGENT_NAME}'s persistent context |
| [[Inbox Tasks]] | Quick-capture task queue |
| `00_INBOX/${AGENT_NAME} Task Outputs/` | ${AGENT_NAME} output files awaiting review |
| `70_Archive/${USER_NAME} Inbox Tasks - Completed.md` | Archive of ${USER_NAME}'s completed inbox tasks |
| `70_Archive/Archived ${AGENT_NAME} Task Outputs/` | Archive of reviewed ${AGENT_NAME} output files |

---

## Vault Index

The vault index (areas, projects, people registry) lives in its own file: see `10_Command Center/Vault Index.md`. Edit that file directly to register new Areas or Projects.

---

## Common Issues

| Problem | Solution |
|---------|----------|
| ${AGENT_NAME} seems confused about vault | Run `/prime` to reload context |
| Can't find a note | Check `00_INBOX/` for unsorted items, or ask ${AGENT_NAME} to search |
| Task syntax not working | Verify Unicode emoji (📅 not :calendar:) |
| Template variables showing raw | Use Templater plugin or ask ${AGENT_NAME} to create the note |
| Vault Index outdated | Update `10_Command Center/Vault Index.md`, or ask ${AGENT_NAME} after creating new Areas/Projects |
| ${AGENT_NAME} not executing tasks | Tell ${AGENT_NAME} directly or set up a Claude Routine for scheduled work |

---

## Questions?

- **Vault structure/conventions:** Review this SOP and `10_Command Center/Vault Index.md`
- **${AGENT_NAME} capabilities:** Check skills list above or ask "What can you do?"
- **Mission alignment:** Re-read [[My Mission Document]]
- **Technical issues with ${AGENT_NAME}:** Check `.claude/` folder configuration
