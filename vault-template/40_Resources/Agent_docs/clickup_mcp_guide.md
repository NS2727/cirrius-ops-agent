---
type: resource
description: "ClickUp MCP server integration for task management, time tracking, and docs"
date: "2026-02-04"
tags: ["#kind/resource_note"]
_ai:
  created_by: ${AGENT_NAME_LOWERCASE}
  source_url: "https://developer.clickup.com/docs/mcp-tools"
---

# ClickUp MCP Reference Guide

> **Purpose:** When ${AGENT_NAME} interacts with ${USER_NAME}'s ClickUp workspace via MCP tools.
>
> **Docs:** https://developer.clickup.com/docs/mcp-tools

## Pattern Overview

ClickUp's official MCP server exposes workspace hierarchy, tasks, time tracking, docs, and chat. OAuth authentication on first use. No delete operations (safety).

## Setup

### Primary path — claude.ai connector (recommended)

If you use Claude Code Desktop, the ClickUp connector is available via **claude.ai settings**:

1. Go to **claude.ai → Settings → Integrations**
2. Find **ClickUp** and click **Connect**
3. Authorize access to your ClickUp workspace
4. Verify in a Claude session: ask "Search ClickUp for my recent tasks" — tools should respond

No `claude mcp add` command needed. The connector pre-authenticates via OAuth.

### Fallback path — standalone MCP server

Only use this if the claude.ai connector is not available in your region or plan:

```bash
# Check first — skip if claude.ai ClickUp connector already shows in claude mcp list
claude mcp list | grep -i clickup

# If not present, add the standalone server:
claude mcp add --transport http clickup "https://mcp.clickup.com/mcp"
```

> **Avoid running `claude mcp add` if the connector is already active** — this creates a duplicate
> server. Run `claude mcp remove clickup` to remove a standalone server you no longer need.

## Core Operations

### Search Workspace

```
search_workspace
  query: "project kickoff"
# Returns tasks, Lists, Folders, Docs matching query
```

### Create Task

```
create_task
  list_id: "901234567"
  name: "Review Q1 metrics"
  description: "Pull data from dashboard and summarize"
  assignees: ["user_abc123"]
  due_date: "2026-02-10"
  priority: 2  # 1=Urgent, 2=High, 3=Normal, 4=Low
```

### Update Task

```
update_task
  task_id: "abc123"
  status: "in progress"
  assignees: ["user_xyz789"]
  due_date: "2026-02-15"
```

### Time Tracking

```
# Start timer
start_time_tracking
  task_id: "abc123"

# Stop timer
stop_time_tracking

# Manual entry
add_time_entry
  task_id: "abc123"
  start: "2026-02-04T09:00:00Z"
  duration: 3600000  # milliseconds (1 hour)
  billable: true
```

### Workspace Navigation

```
# Get full hierarchy
get_workspace_hierarchy
# Returns: Spaces → Folders → Lists → Tasks

# Get specific list
get_list
  list_id: "901234567"
# Returns: list details + custom statuses
```

### Comments

```
create_task_comment
  task_id: "abc123"
  comment_text: "Updated the specs per @john's feedback"
```

### Docs

```
create_document
  space_id: "12345"
  name: "Meeting Notes - Feb 4"

create_document_page
  doc_id: "doc_abc"
  name: "Action Items"
  content: "## Next Steps\n\n- [ ] Follow up with client"
```

## Quick Reference

| Task | Tool |
|------|------|
| Find task | `search_workspace` |
| Create task | `create_task` |
| Update task | `update_task` |
| Start timer | `start_time_tracking` |
| Log time | `add_time_entry` |
| Get structure | `get_workspace_hierarchy` |
| Find person | `find_member_by_name` |
| Post to chat | `send_chat_message` |

## Gotchas

- **No deletes** — Cannot delete tasks, lists, or docs via MCP
- **OAuth only** — No API key auth, user must authorize
- **IDs required** — Most operations need list_id, task_id, etc. (use search first)
- **Priority numbers** — 1=Urgent, 2=High, 3=Normal, 4=Low (inverse of intuition)

## Further Reading

- [Setup Guide](https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server-1)
- [All Tools](https://developer.clickup.com/docs/mcp-tools)
