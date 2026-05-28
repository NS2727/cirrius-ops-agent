---
name: inbox-triage
description: |
  Triage and clean [USER_NAME]'s Inbox Tasks ([PATHS.INBOX]/Inbox Tasks.md) using the PARA method.
  Archives completed tasks, moves associated [AGENT_NAME] output files, and walks [USER_NAME] through
  each open task to decide: keep, move to project/area, delegate to [AGENT_NAME], complete, or delete.
  Use when: (1) [USER_NAME] says "clean my inbox", "triage inbox", "process inbox",
  (2) During weekly reviews when inbox needs clearing,
  (3) [USER_NAME] says "what's in my inbox?", "inbox zero", "clear inbox",
  (4) [USER_NAME] wants to move completed tasks to archive.
  Triggers: "clean inbox", "triage inbox", "process inbox", "inbox zero", "clear my inbox",
  "archive completed tasks", "clean up tasks"
  Use `--auto` when invoked by an orchestrator (e.g. /dream): skips Phase 3 (interactive triage), runs Phases 1, 2, and 4.
inputs:
  - "[PATHS.INBOX]/Inbox Tasks.md"
  - "[PATHS.INBOX]/[AGENT_NAME] Task Outputs/ (linked output files)"
outputs:
  - "[PATHS.ARCHIVE]/[USER_NAME] Inbox Tasks - Completed.md"
  - "[PATHS.ARCHIVE]/Archived [AGENT_NAME] Task Outputs/ (moved output files)"
---

# Inbox Triage

Process [USER_NAME]'s Inbox Tasks by archiving completed work and triaging open tasks using PARA.

## Files

| File | Role |
|------|------|
| `[PATHS.INBOX]/Inbox Tasks.md` | Source — [USER_NAME]'s task inbox |
| `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/` | [AGENT_NAME] output files linked from review tasks |
| `[PATHS.AREAS]/*/COP - *.md` | Destination — area COP Tasks section |
| `[PATHS.PROJECTS]/COP - *.md` | Destination — project COP Tasks section |
| `[PATHS.ARCHIVE]/[USER_NAME] Inbox Tasks - Completed.md` | Archive for completed tasks |
| `[PATHS.ARCHIVE]/Archived [AGENT_NAME] Task Outputs/` | Archive for reviewed [AGENT_NAME] output files |

## Mode

| Flag | Behavior |
|------|----------|
| _(no flag)_ | Interactive (default): run all phases including Phase 3 |
| `--auto` | Autonomous: skip Phase 3 (interactive triage), run Phases 1, 2, and 4. Idempotent. Safe to schedule. |

### Step 0: Detect Mode

Check invocation for `--auto`. If present, set mode = auto. Otherwise mode = interactive.

In auto mode: complete Phase 1 → Phase 2 → Phase 4. Skip Phase 3 unconditionally. Do not prompt the user.

## Workflow

### Phase 1: Inventory

1. Read `[PATHS.INBOX]/Inbox Tasks.md`
2. Separate into:
   - **Completed** — lines matching `- [x]`
   - **Open** — lines matching `- [ ]`
3. Report:

```
📋 **Inbox Status**
- Open tasks: [count]
- Completed tasks: [count]

Starting with completed tasks, then we'll work through open ones.
```

### Phase 2: Archive Completed Tasks

Process ALL `- [x]` lines automatically (no user interaction needed):

1. **Move linked [AGENT_NAME] output files** — if task contains `[[PATHS.INBOX]/[AGENT_NAME] Task Outputs/...]]`:
   - Move that file to `[PATHS.ARCHIVE]/Archived [AGENT_NAME] Task Outputs/`
   - Update the wiki-link in the task line to reflect the new path
2. **Append task line** to `[PATHS.ARCHIVE]/[USER_NAME] Inbox Tasks - Completed.md`
   - Create file if missing (template below)
   - Add under current month heading `## YYYY-MM` (create if needed)
3. **Remove task line** from `Inbox Tasks.md`

**Archive file template** (create only if missing):

```markdown
---
type: task_archive
description: "Archive of [USER_NAME]'s completed inbox tasks"
owner: tim
---

# [USER_NAME] Inbox Tasks - Completed

> Completed tasks archived from [[Inbox Tasks]]. Organized by month.

---
```

Report when done:

```
✅ Archived [count] completed tasks
   [count] [AGENT_NAME] output files moved to archive
```

### Phase 3: Triage Open Tasks

> **Skip this phase if mode = auto.** Phase 3 requires an interactive user. When invoked with `--auto`, proceed directly to Phase 4.

Present each `- [ ]` task one at a time:

```
📌 **Task:** [task text]

1. Keep in Inbox
2. Move to a Project
3. Move to an Area
4. Delegate to [AGENT_NAME]
5. Mark Complete
6. Delete
7. Skip
```

**Actions by choice:**

| Choice | Action |
|--------|--------|
| **Keep** | Leave in Inbox. Ask: needs a due date? additional details? priority (`#top3`)? |
| **Project** | Ask which project. Add task to that project's COP Tasks section (`[PATHS.PROJECTS]/COP - {Name}.md`). Remove from Inbox. |
| **Area** | Ask which area. Add task to that area's COP Tasks section (`[PATHS.AREAS]/Area - {Name}/COP - {Name}.md`). Remove from Inbox. |
| **Delegate** | Gather context, add task to the relevant COP Tasks section. Remove from Inbox. |
| **Complete** | Mark `[x]` with `✅ YYYY-MM-DD`. Archive immediately with Phase 2 logic. |
| **Delete** | Remove from Inbox entirely. |
| **Skip** | Move to next task. |

**Exit early:** If [USER_NAME] says "skip the rest", "stop", or "that's enough" — end triage.

### Phase 4: Summary

**In interactive mode**, emit:

```
📋 **Triage Complete**

- Archived: [count] completed
- Kept in inbox: [count]
- Moved to projects: [count]
- Moved to areas: [count]
- Delegated to [AGENT_NAME]: [count]
- Completed now: [count]
- Deleted: [count]
- Skipped: [count]

Inbox: [remaining] open tasks
```

**In `--auto` mode**, emit:

```
📋 **Inbox Triage Complete (auto)**

- Archived: [count] completed tasks
- [AGENT_NAME] output files moved: [count]
- Open tasks remaining: [count] (interactive triage skipped — run /inbox-triage to process)
```

## Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Inbox triage: archived [X] completed, triaged [Y] open | [Z] delegated, [W] moved
```

In `--auto` mode log:

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Inbox triage (--auto): archived [X] completed | [Y] open tasks remain
```
