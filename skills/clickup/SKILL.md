---
name: clickup
description: |
  Interact with ClickUp workspace via MCP server for task management, time tracking, and docs.
  Use when: (1) [USER_NAME] says "create task", "ClickUp task", "add to ClickUp",
  (2) [USER_NAME] wants to track time: "start timer", "log time", "stop timer",
  (3) [USER_NAME] asks to search or check ClickUp: "search ClickUp", "find task", "check my tasks",
  (4) [USER_NAME] wants to update task status or details,
  (5) [USER_NAME] mentions ClickUp docs or chat.
  Triggers: "clickup", "create task", "track time", "start timer", "log time", "task status"

  REQUIRES: ClickUp MCP connected via claude.ai settings.
---

# ClickUp MCP Skill

Manage [USER_NAME]'s ClickUp workspace via the official MCP server.

## Prerequisites

- **ClickUp MCP**: Connected via claude.ai settings (see `40_Resources/Agent_docs/clickup_mcp_guide.md` for setup)

## Intent Router

| [USER_NAME] says... | Action |
|-------------|--------|
| "create task", "add task to ClickUp" | → Create Task (below) |
| "start timer", "track time on" | → Start Timer (below) |
| "stop timer", "log time" | → Stop/Log Time (below) |
| "search ClickUp", "find task" | → Search (below) |
| "update task", "mark as done" | → Update Task (below) |
| "ClickUp doc", "create document" | → See [docs_and_chat.md](references/docs_and_chat.md) |
| Complex task operations | → See [task_operations.md](references/task_operations.md) |
| Time tracking details | → See [time_tracking.md](references/time_tracking.md) |

## Quick Operations

### Create Task

```
create_task
  list_id: "[ask [USER_NAME] or search for list]"
  name: "[task name]"
  description: "[optional details]"
  due_date: "YYYY-MM-DD"
  priority: 2  # 1=Urgent, 2=High, 3=Normal, 4=Low
```

**If list_id unknown:**
1. `get_workspace_hierarchy` → find Space/Folder/List
2. Or ask [USER_NAME]: "Which list should I add this to?"

### Search Workspace

```
search_workspace
  query: "[keywords]"
```

Returns tasks, Lists, Folders, Docs matching query.

### Update Task

```
update_task
  task_id: "[from search or [USER_NAME]]"
  status: "complete"  # or "in progress", etc.
```

**Common status updates:**
- Mark done: `status: "complete"` or `status: "closed"`
- In progress: `status: "in progress"`
- Reassign: `assignees: ["user_id"]`

### Start Timer

```
start_time_tracking
  task_id: "[task to track]"
```

### Stop Timer

```
stop_time_tracking
```

### Log Time Manually

```
add_time_entry
  task_id: "[task]"
  duration: 3600000  # milliseconds (1 hour = 3600000)
  billable: true
```

## Workflow Patterns

### "Add this to ClickUp"

1. Ask [USER_NAME] for task name (or infer from context)
2. Ask which list (or use default if [USER_NAME] has one)
3. `create_task` with details
4. Confirm: "Created task '[name]' in [list]"

### "Track time on [task]"

1. `search_workspace` to find task
2. `start_time_tracking` on task_id
3. Confirm: "Timer started on '[task name]'"

### "What's on my plate?"

1. `search_workspace` with [USER_NAME]'s name or "assigned to me"
2. Summarize by priority/due date
3. Offer to update any tasks

## Gotchas

- **No deletes** — Cannot delete via MCP (safety)
- **OAuth required** — First use requires [USER_NAME] to authorize
- **IDs needed** — Most tools need list_id or task_id (search first)
- **Priority inverted** — 1=Urgent (highest), 4=Low (lowest)

## Reference Files

For detailed operations beyond the quick patterns above:

- **[task_operations.md](references/task_operations.md)** — Bulk operations, comments, tags, attachments
- **[time_tracking.md](references/time_tracking.md)** — Time entries, current timer, billable tracking
- **[docs_and_chat.md](references/docs_and_chat.md)** — Document creation, chat messages
