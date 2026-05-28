# Pre-Read Content Schema

The build script (`scripts/build_pre_read.py`) expects a JSON file with this structure. The script renders this into a standalone HTML page with 6 interactive tabs.

## JSON Schema

```json
{
  "meta": {
    "project_title": "NorthForce Phase I: SteerCo Meeting",
    "subtitle": "Great Day Improvements &middot; Salesforce Implementation",
    "client_name": "GDI",
    "engagement_type": "delivery_project",
    "harvest_project_id": 47648596,
    "date_display": "April 1, 2026",
    "time_display": "2:00 PM ET",
    "platform": "Microsoft Teams",
    "prepared_by": "{{user.display_name}}, Cirrius Solutions",
    "attendees": "Soo-Jin Behrstock, Brian Perry, Kristy Howe, Grant Davis, Jordan Yoerger, Emily Thuma, Pedro Guimaraes, Jonathan Cooper",
    "references": [
      "GDI+Cirrius Project Team Pre-Read &middot; March 31, 2026",
      "GDI+Cirrius Project Team Meeting Insights &middot; April 1, 2026"
    ],
    "storage_key": "gdi-steerco-2026-04-01",
    "export_filename": "GDI + Cirrius - SteerCo Pre Read - 2026.04.01 (DOWNLOAD + OPEN IN BROWSER)",
    "export_notes_title": "GDI SteerCo Notes - April 1, 2026",
    "branding": {
      "primary_color": "#133484",
      "secondary_color": "#f2a43a",
      "logo_path": "assets/project-northforce-logo.png"
    }
  },

  "purpose": {
    "primary_outcome": "We need to leave this call with executive alignment on governance and two open items that are blocking the April 15 kickoff.",
    "body_html": "<p>This is the <strong>first SteerCo meeting</strong> for NorthForce Phase I. The goal is to establish executive alignment on project health, governance, and the two items that require senior leadership attention before the <strong>April 15 kickoff</strong>.</p>",
    "progress_since": {
      "heading": "Progress Since Onsite (March 15)",
      "items": [
        "Discovery Phase Plan, Business Process Workbook, and Discovery Timeline <strong>drafts delivered 03/30</strong> &mdash; ahead of deadline; living documents in SharePoint",
        "Governance cadence set &mdash; SteerCo 2x/month, Project Team weekly; standing invites live",
        "SharePoint project repository provisioned; Cirrius team access confirmed"
      ]
    },
    "executive_attention": {
      "heading": "Items Requiring Executive Attention",
      "items": [
        {
          "badge_class": "badge-yellow",
          "badge_text": "Pending Approval",
          "text": "Onsite travel estimate &mdash; Jonathan Cooper sent estimate package to Brian Perry for email approval"
        },
        {
          "badge_class": "badge-red",
          "badge_text": "Needed",
          "text": "Establish a single final decision authority for scope and timeline during discovery/design"
        }
      ]
    }
  },

  "decisions": [
    {
      "number": "2.1",
      "title": "Onsite Travel: Email Approval Needed",
      "badge_class": "badge-yellow",
      "badge_text": "Pending Approval",
      "body_html": "<p>Brian Perry provided travel and expense guidance. GDI does not have a formal T&amp;E policy, but Brian shared clear guidelines:</p><ul><li>Mid-range auto rental</li><li>Economy air</li><li>Hotels 5-10 min from Twinsburg office</li><li>Per diem: $60/day flat rate (no itemized meals)</li></ul><p>Jonathan Cooper sent the travel estimate package to Brian yesterday. No formal change order needed &mdash; Brian will approve the estimate via email.</p>",
      "action_needed": "Brian to reply with email approval of the estimate package by EOD today.",
      "owner": "Brian Perry"
    },
    {
      "number": "2.2",
      "title": "Decision-Maker Governance",
      "badge_class": "badge-red",
      "badge_text": "Needed",
      "body_html": "<p>Four stakeholders are flagged as decision makers: Brian Perry (VP, Enterprise Applications), Soo-Jin Behrstock (CTO/CIO), Kristy Howe (CMO), and Grant Davis (CRO).</p><p><strong>Risk without single authority:</strong></p><ul><li>Missed milestones from delayed or conflicting approvals</li><li>Scope creep from competing priorities</li><li>Budget overruns</li></ul>",
      "action_needed": "Establish who holds final approval authority during discovery and design.",
      "owner": "Consultant / Brian Perry"
    }
  ],

  "readiness": {
    "callout": "This is the executive view of pre-kickoff readiness across all workstreams.",
    "callout_detail": "Cirrius-owned items are on track. The items requiring attention before April 15 are GDI-owned and joint &mdash; specifically travel approval, sandbox provisioning, and the CM alignment call. Use this tab to capture real-time status updates during the call.",
    "cirrius": {
      "heading": "Cirrius-Owned",
      "badge_class": "badge-green",
      "badge_text": "On Track",
      "items": [
        { "item": "Discovery deliverables (Phase Plan, Timeline, Business Process Workbook, questions &amp; mapping exercises)", "status_badge": "badge-green", "status_text": "Delivered", "owner": "Consultant", "due": "03/30 \u2713" },
        { "item": "SOW requirements in ClickUp", "status_badge": "badge-green", "status_text": "Delivered", "owner": "Consultant", "due": "03/30 \u2713" }
      ]
    },
    "client": {
      "heading": "GDI-Owned",
      "badge_class": "badge-yellow",
      "badge_text": "Action Needed",
      "items": [
        { "item": "Onsite travel estimate &mdash; email approval", "status_badge": "badge-yellow", "status_text": "Pending Approval", "owner": "Brian Perry", "due": "EOD Today" },
        { "item": "Customer journey &amp; KPI materials", "status_badge": "badge-blue", "status_text": "In Progress", "owner": "Pedro Guimaraes", "due": "04/11" }
      ]
    },
    "joint": {
      "heading": "Joint Items",
      "badge_class": "badge-blue",
      "badge_text": "Due Before April 15",
      "items": [
        { "item": "CM executive alignment call", "status_badge": "badge-green", "status_text": "Scheduled", "owner": "Soo-Jin, Brian, Jason, Emily, Al, Consultant", "due": "Thu Apr 9 &middot; 12pm ET" }
      ]
    }
  },

  "risks": {
    "intro": "Active risks identified for the NorthForce Phase I engagement. Owners are responsible for monitoring and escalation.",
    "items": [
      {
        "risk": "Multiple final decision makers &mdash; no single authority identified for key project decisions",
        "status_badge": "badge-monitoring",
        "status_text": "MONITORING",
        "mitigation": "Identify and confirm a single executive sponsor and decision authority before kickoff",
        "owner": "Consultant / Soo-Jin Behrstock",
        "target_date": "Apr 1"
      },
      {
        "risk": "Concurrent process definition &mdash; defining current and future-state processes simultaneously across discovery and design phases",
        "status_badge": "badge-monitoring",
        "status_text": "MONITORING",
        "mitigation": "Structure workshops to separate current-state documentation from future-state design; sequence appropriately",
        "owner": "Brian Perry",
        "target_date": "By Kickoff (Apr 15)"
      }
    ]
  },

  "action_items": [
    { "text": "Email approval of onsite travel estimate package", "owner": "Brian Perry", "due": "EOD Today", "done": false },
    { "text": "Establish single final decision authority for discovery/design", "owner": "Brian Perry / Soo-Jin", "due": "Today", "done": false },
    { "text": "CM executive alignment call scheduled &mdash; Thu Apr 9 &middot; 12pm ET", "owner": "Consultant / Emily", "due": "\u2713 Done", "done": true },
    { "text": "Deliver customer journey &amp; KPI materials", "owner": "Pedro Guimaraes", "due": "04/11", "done": false }
  ],

  "budget": {
    "engagement_type": "managed_services",
    "period_label": "April 2026",
    "hours_logged": 6.0,
    "hours_remaining": 74.0,
    "budget_hours": 80.0,
    "pct_remaining": 93,
    "pct_consumed": 7,
    "engagement_end": "Jun 30, 2026",
    "weeks_remaining": 12,
    "outstanding_invoice_amount": "$16,480",
    "outstanding_invoice_number": "8112",
    "outstanding_invoice_date": "Apr 1"
  }
}
```

## Field Notes

| Field | Required | Notes |
|-------|----------|-------|
| `meta.project_title` | yes | Header h1 — meeting or project name |
| `meta.subtitle` | yes | Client + engagement context (uses `&middot;` for dots) |
| `meta.client_name` | yes | Short client name used for placeholder text (e.g., "Thrasher", "GDI"). Populates `{{CLIENT_NAME}}` token. |
| `meta.branding` | no | Optional branding block. Omit to use Cirrius default navy/gold. |
| `meta.branding.primary_color` | no | Hex color for header background + primary UI elements (e.g., `"#003858"`). Defaults to `#1a365d`. |
| `meta.branding.secondary_color` | no | Hex accent color for tab underlines + card borders (e.g., `"#0090c8"`). Defaults to `#e2a612`. |
| `meta.branding.logo_path` | no | Relative path from skill root to client logo file (e.g., `"assets/thrasher-logo.png"`). Logo is base64-encoded and rendered white in the header. Omit if no logo. |
| `meta.engagement_type` | yes | `"managed_services"` or `"delivery_project"` — controls budget strip format and synthesis guidance |
| `meta.harvest_project_id` | no | Harvest project ID for Step 3e budget fetch. Find in Harvest project URL. |
| `meta.date_display` | yes | Full date string for the header |
| `meta.time_display` | yes | Time with timezone abbreviation |
| `meta.platform` | yes | Meeting platform (e.g., "Microsoft Teams", "Google Meet") |
| `meta.prepared_by` | yes | Always "{{user.display_name}}, Cirrius Solutions" unless overridden |
| `meta.attendees` | yes | Comma-separated attendee names |
| `meta.references` | yes | Array of reference document strings (each renders as a separate right-aligned line) |
| `meta.storage_key` | yes | Unique localStorage key per meeting (e.g., "gdi-steerco-2026-04-01") |
| `meta.export_filename` | yes | Base filename for Word export (without extension) |
| `meta.export_notes_title` | yes | Title line for "Copy All Notes" export |
| `purpose.primary_outcome` | yes | Bold callout text in the blue box on tab 1 |
| `purpose.body_html` | yes | Pre-rendered HTML for the main purpose paragraph |
| `purpose.progress_since` | yes | Heading + array of bullet items (HTML allowed in items) |
| `purpose.executive_attention` | yes | Heading + array of `{badge_class, badge_text, text}` items |
| `decisions[]` | yes | Array of 2-5 decision blocks |
| `decisions[].body_html` | yes | Pre-rendered HTML — supports `<p>`, `<ul>`, `<li>`, `<strong>` |
| `decisions[].action_needed` | yes | Plain text — "Action needed:" or "Decision needed:" prefix added by build script |
| `readiness.callout` | yes | Bold lead sentence for the blue callout box |
| `readiness.callout_detail` | yes | Supporting detail for the callout box |
| `readiness.cirrius` | yes | Cirrius-owned readiness section |
| `readiness.client` | yes | Client-owned readiness section |
| `readiness.joint` | yes | Joint readiness section |
| `readiness.*.items[]` | yes | Each has `item`, `status_badge`, `status_text`, `owner`, `due` |
| `risks.intro` | yes | Intro text below the "Risk Register" heading |
| `risks.items[]` | yes | Each has `risk`, `status_badge`, `status_text`, `mitigation`, `owner`, `target_date` |
| `action_items[]` | yes | Pre-populated action items; each has `text`, `owner`, `due`, `done` (boolean) |
| `budget` | no | Optional budget snapshot rendered as a metrics strip on Tab 1. Omit entirely if no Harvest data is available. |
| `budget.engagement_type` | yes (if budget present) | `"managed_services"` or `"delivery_project"` — controls which metrics are displayed |
| `budget.period_label` | yes (if budget present) | e.g., `"April 2026"` for MS or `"to date"` for delivery |
| `budget.hours_logged` | yes (if budget present) | Hours consumed in the current period |
| `budget.hours_remaining` | yes (if budget present) | Hours remaining in the current period (MS) or project (delivery) |
| `budget.budget_hours` | yes (if budget present) | Total budget hours for the period (MS: monthly; delivery: project total) |
| `budget.pct_remaining` | yes (if budget present) | Percentage of budget remaining (0-100) |
| `budget.pct_consumed` | yes (if budget present) | Percentage of budget consumed (0-100) |
| `budget.engagement_end` | no | Human-readable end date string (e.g., `"Jun 30, 2026"`) |
| `budget.weeks_remaining` | no | Integer weeks remaining until engagement end |
| `budget.all_time_invoiced` | no | Total invoiced amount for this project (auto-populated from Harvest API). Number, e.g., `16480.00` |
| `budget.total_outstanding` | no | Total outstanding (unpaid) invoice amount. Number, e.g., `4120.00` |
| `budget.outstanding_invoices` | no | Array of outstanding invoice objects: `[{number, amount, date, state}]` |
| `budget.outstanding_invoice_amount` | no | Legacy field — formatted string e.g., `"$16,480"`. Mapped from `total_outstanding` for backward compat. |
| `budget.outstanding_invoice_number` | no | Legacy field — first outstanding invoice number string |
| `budget.outstanding_invoice_date` | no | Legacy field — first outstanding invoice date (human-readable, e.g., `"Apr 1"`) |

## Badge Classes

Use these CSS class names in `badge_class` fields:

| Class | Color | Use For |
|-------|-------|---------|
| `badge-green` | Green | Delivered, On Track, Scheduled, Complete |
| `badge-yellow` | Yellow | Pending, Pending Approval, Action Needed |
| `badge-red` | Red | Needed, Overdue, Blocked |
| `badge-blue` | Blue | In Progress, Due Before [date] |
| `badge-captured` | Gray | RAIDD: newly captured |
| `badge-analyzing` | Blue | RAIDD: under analysis |
| `badge-monitoring` | Yellow | RAIDD: actively monitored |
| `badge-mitigating` | Orange | RAIDD: mitigation in progress |
| `badge-escalating` | Red | RAIDD: escalated |
| `badge-resolved` | Green | RAIDD: resolved |
| `badge-dismissed` | Gray | RAIDD: dismissed |
| `badge-closed` | Green | RAIDD: closed |
