# Pagination

Convention for iterating through paginated MCP tool results. Skills that query ClickUp, Gmail, or Slack must collect all pages before processing to avoid partial-data bugs.

---

## Core Rule

**Collect ALL pages before processing.** Never process partial results — downstream logic (dedup, sorting, grouping) assumes the full dataset is available.

---

## Pattern A: Page-Number Pagination

Used with MCP tools that accept a `page` parameter (0-indexed).

### Procedure

1. Call the MCP tool with `page: 0`
2. If the response returns a full page of results (count equals the page limit), increment `page` and repeat
3. Stop when the response returns fewer results than the page limit, or an empty array
4. Combine all pages into a single collection before processing

### Applicable Tools

| Tool | Page Limit | Stop Condition |
|------|-----------|----------------|
| `clickup_filter_tasks` | 100 | `tasks` array is empty or count < 100 |

### Example

```
page = 0
all_tasks = []
loop:
  result = clickup_filter_tasks(list_id: "...", page: page)
  all_tasks += result.tasks
  if len(result.tasks) < 100: break
  page += 1
# Now process all_tasks
```

---

## Pattern B: Cursor-Based Pagination

Used with MCP tools that return a cursor for the next page.

### Procedure

1. Call the MCP tool without a cursor (first page)
2. If the response includes a `cursor` value, call again with that cursor
3. Stop when no cursor is returned
4. Combine all pages into a single collection before processing

### Applicable Tools

| Tool | Used By |
|------|---------|
| `clickup_search` | clickup-export, raidd-export |

---

## Pattern C: Page-Size Limiting

Used with MCP tools that accept a `page_size` parameter to cap results per call. No looping required — the skill controls depth via tier-based limits.

### Applicable Tools

| Tool | Used By |
|------|---------|
| `search_gmail_messages` | interaction-mapper |
| Slack message history | interaction-mapper |

---

## Skills Using This Convention

| Skill | Pattern | Tools |
|-------|---------|-------|
| meeting-setup | A (page-number) | `clickup_filter_tasks` |
| weekly-status-report | A (page-number) | `clickup_filter_tasks` |
| clickup-export | B (cursor) | `clickup_search` |
| raidd-export | B (cursor) | `clickup_search` |
| interaction-mapper | C (page-size) | `search_gmail_messages`, Slack |

---

## Skill Integration

Reference this convention in your SKILL.md where pagination occurs:

```markdown
Paginate per [pagination convention](./../_conventions/pagination.md).
```

Add tool-specific details inline (e.g., which fields to extract, stop conditions) alongside the reference.
