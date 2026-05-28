# Task Operations Reference

Advanced task operations beyond basic create/update.

## Table of Contents

- [Bulk Operations](#bulk-operations)
- [Comments](#comments)
- [Tags](#tags)
- [Attachments](#attachments)
- [Workspace Navigation](#workspace-navigation)

## Bulk Operations

### Create Multiple Tasks

```
create_bulk_tasks
  list_id: "901234567"
  tasks: [
    { name: "Task 1", priority: 2 },
    { name: "Task 2", priority: 3 },
    { name: "Task 3", due_date: "2026-02-10" }
  ]
```

### Update Multiple Tasks

```
update_bulk_tasks
  task_ids: ["abc123", "def456", "ghi789"]
  status: "in progress"
  assignees: ["user_xyz"]
```

## Comments

### Get Task Comments

```
get_task_comments
  task_id: "abc123"
```

### Add Comment

```
create_task_comment
  task_id: "abc123"
  comment_text: "Updated per @john's feedback. Ready for review."
```

**Note:** Supports @mentions and markdown formatting.

## Tags

### Add Tag

```
add_tag_to_task
  task_id: "abc123"
  tag_name: "urgent"
```

### Remove Tag

```
remove_tag_from_task
  task_id: "abc123"
  tag_name: "urgent"
```

**Note:** Tag must already exist in workspace. Cannot create new tags via MCP.

## Attachments

### Attach File to Task

```
attach_file_to_task
  task_id: "abc123"
  file_path: "/path/to/file.pdf"
```

## Workspace Navigation

### Get Full Hierarchy

```
get_workspace_hierarchy
```

Returns structure:
```
Workspace
├── Space (space_id)
│   ├── Folder (folder_id)
│   │   └── List (list_id)
│   └── List (folderless)
```

### Get List Details

```
get_list
  list_id: "901234567"
```

Returns: list name, custom statuses, settings.

### Create New List

```
create_list
  space_id: "12345"
  name: "Sprint 42"
```

### Create List in Folder

```
create_list_in_folder
  folder_id: "67890"
  name: "Q1 Deliverables"
```

### Get/Create Folder

```
get_folder
  folder_id: "67890"

create_folder
  space_id: "12345"
  name: "2026 Projects"
```

## Members

### Find Team Member

```
find_member_by_name
  query: "John Smith"
```

Returns user_id for assignments.

### Get All Members

```
get_workspace_members
```

### Resolve Assignees

```
resolve_assignees
  names: ["John", "jane@company.com"]
```

Confirms user IDs from names/emails.
