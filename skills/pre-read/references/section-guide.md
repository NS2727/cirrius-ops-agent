# Pre-Read Section Guide

Guidance for synthesizing raw data into pre-read content. The output is a 6-tab interactive HTML page. Each tab has a specific purpose and tone.

---

## Tab 1: Purpose

**Source data:** COP Conclusions & Recommendations, recent Situation Log entries, previous pre-read/meeting insights

**Tone:** Direct, outcome-focused. Not a recap — a framing of what this specific meeting needs to accomplish.

**Structure:**
- `primary_outcome`: One bold sentence stating the meeting's goal. Example: "We need to leave this call with executive alignment on governance and two open items that are blocking the April 15 kickoff."
- `body_html`: 1-2 paragraphs providing context. Reference what happened since the last meeting, what shifted, what needs resolution. Pre-render as HTML (`<p>`, `<strong>`, `<em>`).
- `progress_since.heading`: Timeframe-framed heading (e.g., "Progress Since Onsite (March 15)")
- `progress_since.items[]`: Array of bullet-point strings. Use `<strong>` for dates and key facts. Each item is one accomplishment or milestone.
- `executive_attention.heading`: "Items Requiring Executive Attention" (or similar)
- `executive_attention.items[]`: Each has a `badge_class`, `badge_text`, and `text`. These are the 2-3 items that the meeting MUST address.
- `attendees`: Comma-separated list of attendee names (from calendar event).

**Do:**
- Frame around decisions and outcomes, not status updates
- Reference specific dates and deliverables
- Acknowledge prior context (last meeting, last pre-read)
- Include all progress items worth surfacing — this is the executive summary

**Don't:**
- Rehash the full project history
- List every open item (tabs 2-5 handle that)

---

## Tab 2: Decisions Needed

**Source data:** COP Decision Points, open RFIs, overdue delegated tasks, RAIDD items with "captured" status that need resolution, upcoming deadlines

**Tone:** Each decision is a specific thing the group must resolve on this call. Come prepared to decide.

**Structure:** Each decision has:
- `number`: "2.1", "2.2", etc.
- `title`: Short topic name (e.g., "Onsite Travel: Email Approval Needed")
- `badge_class` + `badge_text`: Status badge for the decision (see badge reference below)
- `body_html`: Pre-rendered HTML — 2-4 sentences of context plus supporting lists/details
- `action_needed`: Plain text describing the specific action or decision required. The build script prepends "Action needed:" or "Decision needed:" as appropriate.
- `owner`: Who is responsible for driving this to resolution

**Synthesis rules:**
- Open RFIs → become decisions if resolvable on this call
- Overdue delegated tasks → become decisions with "status update" framing
- Upcoming decision points → become decisions
- RAIDD items (especially risks and issues) → become decisions if they need group discussion
- Limit to 2-5 decisions. If more exist, prioritize by urgency and group related items.

**Do:**
- Be specific about what "resolved" looks like
- Name the owner
- Provide enough context that attendees can prepare
- Assign an appropriate status badge (Pending Approval, Needed, Blocked, etc.)

**Don't:**
- Include items that are purely informational (save those for Tab 3)
- Include items the consultant can resolve alone (those are tasks, not meeting outcomes)

---

## Tab 3: Workstreams

**Source data:** COP active tasks (user's and delegated), ClickUp open tasks (with Next Action custom field for MS engagements), items from previous meeting insights that haven't been completed

**Tone:** Executive dashboard view. Crisp table rows, not paragraphs.

**Structure:**
- `callout` + `callout_detail`: Blue callout box framing the readiness view. Lead with the bold summary, follow with supporting detail.
- Three sections: `cirrius`, `client`, `joint` — each has:
  - `heading`: Section name (e.g., "Cirrius-Owned")
  - `badge_class` + `badge_text`: Overall section status badge
  - `items[]`: Array of table rows, each with:
    - `item`: Task/deliverable description
    - `status_badge` + `status_text`: Row-level status
    - `owner`: Task owner
    - `due`: Due date or status indicator

**Synthesis rules:**
- Group by ownership: Cirrius-owned vs. client-owned vs. joint
- Assign overall section badge based on worst-case item status (all green = "On Track", any yellow = "Action Needed", any red = "Blocked")
- Include recently completed items ONLY in the Cirrius section to show progress
- Flag overdue items with explicit due dates
- Order by urgency within each section

**Badge assignment for readiness rows:**
| Scenario | Badge |
|----------|-------|
| Delivered/Complete | `badge-green` "Delivered" or "Complete" |
| In progress, on track | `badge-blue` "In Progress" |
| Scheduled, not started | `badge-green` "Scheduled" |
| Pending action from someone | `badge-yellow` "Pending" or "Pending Approval" |
| Overdue or blocked | `badge-red` "Overdue" or "Blocked" |
| Not yet assigned/scheduled | `badge-yellow` "Not set" |

---

## Tab 4: Risks

**Source data:** RAIDD log (risk items), COP Running Estimate > Assumptions, COP Dependencies

**Tone:** Structured register. Each risk has a clear description, status, mitigation plan, owner, and target resolution date.

**Structure:**
- `intro`: Brief intro text below "Risk Register" heading
- `items[]`: Array of risk entries, each with:
  - `risk`: Description of the risk and its potential impact
  - `status_badge` + `status_text`: RAIDD status (see RAIDD badge reference)
  - `mitigation`: Planned mitigation or response strategy
  - `owner`: Person responsible for monitoring and escalation
  - `target_date`: When mitigation should be complete or risk should be resolved

**Synthesis rules:**
- Pull from RAIDD log "risk" type items
- Also synthesize risks from COP Assumptions that could be invalidated
- Each risk needs both a description AND a mitigation plan — don't include risks without actionable mitigations
- Limit to 3-6 risks for readability
- Order by severity/urgency

**RAIDD status reference:**
| Status | Badge Class | When to Use |
|--------|-------------|-------------|
| CAPTURED | `badge-captured` | Newly identified, not yet analyzed |
| ANALYZING | `badge-analyzing` | Under investigation to determine impact |
| MONITORING | `badge-monitoring` | Understood and being watched; mitigation in place |
| MITIGATING | `badge-mitigating` | Active mitigation work underway |
| ESCALATING | `badge-escalating` | Requires senior leadership intervention |
| RESOLVED | `badge-resolved` | Mitigation complete, risk retired |
| DISMISSED | `badge-dismissed` | Determined to be non-material |
| CLOSED | `badge-closed` | Formally closed |

---

## Tab 5: Action Items

**Source data:** COP active tasks (delegated), ClickUp open tasks, items from Tabs 2-3 that imply action items

**Tone:** Tracker, not narrative. Each item is a single actionable line.

**Structure:**
- `action_items[]`: Array of items, each with:
  - `text`: Concise action description
  - `owner`: Who is responsible
  - `due`: Due date or "TBD"
  - `done`: Boolean — true only for items confirmed complete

**Synthesis rules:**
- Pull from decisions (Tab 2) — each decision implies at least one action item
- Pull from readiness items (Tab 3) that need follow-up
- Pull from COP delegated tasks that are overdue or due soon
- Pre-populate completed items only if they provide context (e.g., "CM alignment call scheduled — ✓ Done")
- Order: open items by due date, completed items at the end
- Keep to 4-8 items — this is what needs to happen immediately, not a full backlog

---

## Tab 6: Parking Lot

**Source data:** None — this tab starts empty.

**Structure:** A single notes textarea. No pre-populated content.

**Purpose:** During the live meeting, items that come up but are out of scope for this call get captured here. The facilitator moves topics to the parking lot in real time.

---

---

## Engagement Type: Managed Services vs. Delivery Project

The `meta.engagement_type` field controls synthesis approach and budget strip format. Always set it correctly.

### Managed Services (`"managed_services"`)

MS engagements are ongoing, rhythm-based, and billed against a monthly hour bucket. Synthesis emphasis:

- **Tab 1 Purpose:** Frame around hour utilization, active workstream momentum, and commercial health (renewal, invoices). Budget strip shows: monthly hours logged/remaining, outstanding invoice, engagement end.
- **Tab 2 Decisions:** Focus on workstream prioritization (backlog lock), deployment go/no-go decisions, and commercial/contract items. Month-end utilization risk is a recurring decision driver.
- **Tab 3 Workstreams:** Source from ClickUp MS list. **Always read the `Next Action` custom field** — it is the most current status for each request. Group by Cirrius-owned (delivery execution) vs. client-owned (UAT, approvals, sign-offs). Name items with plain English (not ClickUp IDs as the primary label).
- **Tab 4 Risks:** Hour utilization, UAT backlog, contract renewal. Do NOT surface internal Cirrius execution risks (James Booth tasks, QA steps) as executive risks.
- **Executive altitude:** Drop all ClickUp task IDs to parenthetical references. Remove internal team management items. Only surface what the executive sponsor needs to decide or be aware of.

### Delivery Project (`"delivery_project"`)

Delivery projects are milestone-based with a defined end state. Synthesis emphasis:

- **Tab 1 Purpose:** Frame around milestone achievement, upcoming phase gates, and scope/timeline health. Budget strip shows: hours consumed, % burn rate, engagement end.
- **Tab 2 Decisions:** Focus on scope decisions, phase gate approvals, staffing/timeline adjustments, and executive sponsor actions needed.
- **Tab 3 Workstreams:** Source from ClickUp project plan tasks. Group by Cirrius-owned (delivery) vs. client-owned (inputs, approvals, decisions). Include milestone completion status.
- **Tab 4 Risks:** Scope creep, decision-maker clarity, resource availability, integration dependencies.
- **Executive altitude:** Frame everything against the project end state and timeline. Skip task-level operational details.

---

## Budget Strip (Tab 1)

The budget strip is rendered automatically by the build script from the `budget` top-level field. **Do not embed budget data inside `body_html`.**

- Populate the `budget` field from Harvest via Step 3e in SKILL.md.
- For MS: metrics shown are hours logged, budget remaining, outstanding invoice (if any), and engagement end.
- For delivery: metrics shown are hours consumed, % consumed, and engagement end.
- Colors are auto-applied: green for healthy, amber for caution, red for over-budget.
- If no Harvest project ID is known, omit the `budget` field entirely — the page renders cleanly without it.

---

## General Notes

- **HTML in content fields:** Fields ending in `_html` contain pre-rendered HTML. The synthesis step should produce these directly using `<p>`, `<strong>`, `<em>`, `<ul>`, `<li>` tags. The build script injects them as-is.
- **Plain text fields:** All other text fields are plain text. The build script handles HTML escaping.
- **Badge consistency:** Use the same badge class for the same status across all tabs. If "Pending Approval" is `badge-yellow` in Tab 2, it should be `badge-yellow` in Tab 3 as well.
- **Notes textareas:** Each tab section gets a notes textarea automatically. The `data-key` attributes are generated by the build script from section identifiers.
- **Client name:** Always set `meta.client_name` to the short client name (e.g., `"Thrasher"`, `"GDI"`). This personalises the Workstreams tab notes placeholder and the `{{CLIENT_NAME}}` template token.
