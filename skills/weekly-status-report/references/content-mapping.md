# Content Mapping — Slide Assembly & Field Specs

## Slide Selection by Engagement Type

| Slide Type | Implementation (e.g., GDI) | Managed Services (e.g., Thrasher) |
|------------|---------------------------|----------------------------------|
| `title` | Always | Always |
| `dashboard` | Always | Always |
| `client_actions` | Yes — if any open client actions exist | Yes — if any open client actions exist |
| `decisions` | Yes — if any decisions made/needed exist | Yes — if any decisions made/needed exist |
| `coming_up` | Yes — if any events in next 30 days | Yes — if any events in next 30 days |
| `kpi_charts` | Yes — if data available | Yes — if data available |
| `gantt` | Yes — phases + milestones | Yes — monthly periods from config |
| `requirements` | Yes — if config has requirements tag | Skip |
| `workstream_progress` | Yes — if config has workstreams | Skip |
| `raidd` | Always | Always |
| `activity` | Always | Always |
| `resources` | Yes — if config has resources | Skip |
| `closing` | Always | Always |

## Field Specs Per Slide

### Title slide
- `title`: "{Display Name} — Weekly Status Report"
- `subtitle`: "{Phase} · Week of {month day, year}"

### Dashboard slide
- `cards`: Always 6 cards. Card 6 differs by engagement type; all other positions are identical:

  | Position | Both Engagement Types | Exception |
  |----------|-----------------------|-----------|
  | 1 | OVERDUE | — |
  | 2 | RISKS & ISSUES | — |
  | 3 | DECISIONS NEEDED | — |
  | 4 | IN PROGRESS | — |
  | 5 | COMPLETED | — |
  | 6 | DAYS TO KICKOFF (implementation) | HOURS REMAINING (managed services) |

  - RISKS & ISSUES count = open Risk and Issue type items from RAIDD only. Do not count Assumptions, Decisions, or Dependencies.
  - DECISIONS NEEDED count = open Decision-type RAIDD items (applies to both engagement types).

- **Card `status` field**: Set `"status": "red"`, `"amber"`, or `"green"` to override default color. Builder resolves: explicit `status` → label default → neutral.
  - **OVERDUE card rule:** Always set `"status": "red"` when value > 0. Set `"status": "green"` when value is 0. Never use amber for OVERDUE.

  Default colors when no `status` is set:
  - OVERDUE, BLOCKED → red
  - DECISIONS NEEDED → amber
  - RISKS & ISSUES → orange
  - IN PROGRESS, DAYS TO KICKOFF → blue
  - COMPLETED, HOURS REMAINING → green

- `narrative`: 4-6 bullet summary from COP facts this week + meeting notes + completed tasks. If COP unavailable, generate from ClickUp data only.
- `budgets`: One entry per Harvest project from the JSON output. Fields: `name` (derive from Harvest project name — strip the client name prefix, e.g., "Great Day Improvements - Salesforce Configuration" → "Salesforce Configuration"; "Thrasher - Managed Services (80) - 2026 H1" → "Managed Services"), `consumed` (hours_consumed), `budget` (budget_hours), `percent` (percent_consumed). Round consumed to nearest integer for display.
- **Month boundary note:** Harvest `budget_is_monthly` projects scope consumed hours to the current month. If the reporting week spans two months, the script uses the `--week-of` date's month. Always pass the Friday of the reporting week as `--week-of` to keep the budget period consistent.
- `month_pace`: Pace visual comparing budget remaining vs. month remaining. Fields: `budget_consumed_pct` (percent_consumed from Harvest combined), `month_elapsed_pct` (calendar days elapsed / days in month × 100), `days_elapsed`, `days_total`, `period_label` (e.g., "April 2026"). Builder computes remaining %s and pace label (On Pace / Under Pace — Utilization Risk / Ahead of Pace — Overage Risk). **`combined_budget` is deprecated — do not use.**
- Card subtitles: Use `"subtitle"` only when a unit clarifier is genuinely needed (e.g., `"subtitle": "of 80h April budget"` on HOURS REMAINING). Do not add subtitles to DECISIONS NEEDED or IN PROGRESS — the label is self-explanatory.

### Client Actions slide (`client_actions`)
- `items`: Tasks or action items that require action from the **client team** (not Cirrius). Max 8 items.
- Sources (use all that apply, deduplicate):
  - ClickUp tasks tagged `#client-action` in the engagement folder (use `clickup_filter_tasks` with tag filter)
  - ClickUp tasks with `status: "waiting on client"` (or similar waiting status in the engagement's workflow)
  - COP open RFIs where the response owner is a client stakeholder
- Each item fields: `owner` (client person name), `action` (what is needed from them, 1 sentence), `due` (YYYY-MM-DD from task due date, omit if none), `status` (`overdue` if past due date, `due-soon` if due within 7 days, `open` otherwise)
- **Sort order:** Items are automatically sorted by due date ascending (earliest first). Items with no due date appear last. Provide items in any order — the builder sorts them.
- **If no client action items exist:** omit this section entirely — do not include an empty slide.
- **Tone:** Frame as actions needed from the client, not as criticisms. Sentence case, no blame language.

### Decisions slide (`decisions`)
- Two columns: decisions already made (left) and decisions still needed (right).
- Sources for **made** decisions:
  - Decision-type RAIDD items with status `captured` or `resolved`
  - COP Conclusions & Recommendations with a decision marker (e.g., "Decision:" prefix)
  - Limit to decisions made in the **last 30 days** — do not surface stale decisions from months ago
- Sources for **needed** decisions:
  - Decision-type RAIDD items with status `analyzing`, `monitoring`, or `escalating`
  - COP Decision Points section (upcoming decision gates)
  - Open RFIs in COP where a decision is the expected output
- Each made item fields: `text` (1-sentence decision description), `date` (YYYY-MM-DD, when decided), `owner` (who made the call — optional)
- Each needed item fields: `text` (1-sentence description of what needs to be decided), `due` (YYYY-MM-DD deadline, if known), `owner` (who should make the call — optional)
- **If both columns are empty:** omit this section entirely.
- **RAIDD inference for Decisions:** When scanning RAIDD items, apply the type inference rule from Step 1b. Items containing "decision", "confirmed", "approved", "selected", "chose" → Decision type.

### Coming Up slide (`coming_up`)
- Upcoming events and milestones in the **next 30 days**. Max 8 items, sorted by date ascending.
- Sources (use all that apply, deduplicate by date + label):
  - ClickUp milestone tasks with due dates in next 30 days
  - Upcoming meetings from vault Meetings folder (glob for meeting files dated in next 30 days)
  - COP Decision Points section items dated in next 30 days
  - Key phase transitions (phase end dates from config falling in next 30 days)
- Each item fields: `date` (YYYY-MM-DD), `label` (event/milestone name, ≤ 40 chars), `type` (`milestone` / `meeting` / `deadline` / `phase`)
- **If no events fall in the next 30 days:** omit this section entirely.

### Gantt slide
- `phases`: From engagement config Phases table. Each: `name`, `start`, `end`, `status` ("Active" for current phase, "" for others)
- `milestones`: From ClickUp milestones query. Each: `name`, `short_name` (max 12 chars), `date`, `status` (done/on track/at risk/overdue)
- `project_start`, `project_end`, `today`: From config and current date

### Requirements slide (implementations only)
- `summary`: `total`, `todo`, `in_progress`, `complete` counts, `user_stories` total
- `requirements`: Top 10 by progress. Each: `name`, `done` (completed subtasks), `total` (total subtasks). If no subtasks, use 0/0.

### Risk Register slide (`raidd`)
- `items`: Top 10 **Risk and Issue type items only** from ClickUp RAIDD query. Assumptions, Decisions, and Dependencies are excluded from this section. Each: `type` (Risk or Issue), `desc`, `status`, `url` (ClickUp task URL — always include)
- **Display order (enforced by builder):** Risks before Issues. Within each type: non-new statuses first (Escalating > Mitigating > Monitoring > Captured > Analyzing), then `status: "new"` items last. Provide items in any order — builder sorts.

### Activity slide
- `people`: From completed-this-week query, grouped by assignee. Each: `name`, `task_count`, `summary` (1-line description of their contributions). Max 8 people.
- `workstreams` field on each person (**both engagement types**): Populate with the workstream or work category tags for that person's contributions this week. Source from the ClickUp list or tag the task belongs to. Omit the field if no meaningful workstream can be determined — do not include an empty array.

### KPI Charts slide (when data available)
- `title`: Descriptive heading (e.g., "Work in progress breakdown")
- `panels`: 2–4 chart panels. Select based on available data:
  - **Donut/pie panels**: Group tasks by status, workstream, or RAIDD type. Each data item: `{"label": str, "value": count}`
  - **Bar panels**: Categorical comparisons. Same data format as donut.
  - **Line panels**: Trends over time. Needs `x_labels` (week labels) and `series` array with `{"name": str, "values": [num]}`.
- **Implementation priority order** (include all with ≥2 data points, up to 3):
  1. RAIDD by type — pie chart, group non-resolved items by inferred type
  2. Tasks by status — bar chart, group by status
  3. Tasks by workstream — donut from workstream list queries
- **Managed services priority order** (same rule):
  1. Hours by task type — donut from Harvest `by_task_period`. **Exclude non-billable tasks** (where `billable: false`).
  2. RAIDD by type — pie chart
  3. Hours by person this week — bar chart from Harvest `by_person_this_week`. **Map directly from Harvest JSON — do not manually estimate.** Omit persons with 0 billable hours.
- **Skip rule:** If a panel has <2 data points, skip it. If <2 panels qualify, omit `kpi_charts` slide entirely.

### Workstream Progress slide (implementations with workstreams)
- `workstreams`: One row per workstream from config. Query ClickUp tasks in that list, count done vs total. Status: >80% = "on track", 50-80% = "at risk", <50% = "overdue", 100% = "done".

### Resources slide (implementations)
- `links`: From engagement config Resources section. Each: `label`, `url`, `description`.

### Closing slide
- `name`: `{{user.display_name}}` — from user config
- `role`: `"Engagement Manager"` — or user's actual role
- `email`: `{{user.email}}` — from user config

## Section Dividers

Section dividers are **optional visual breaks**. Use sparingly — only when the deck has 8+ slides. When included:
- `section_primary` (uses engagement's primary color): before the gantt slide and before the raidd slide
- `section_secondary` (uses engagement's secondary color): before the requirements slide (implementations only)
- **Never** put a divider before the first content slide (dashboard) or before the closing slide
