# Meeting Insights Content Schema

## JSON Input Format

Pass this structure to `scripts/build_meeting_insights.py` as a `.json` file.

```json
{
  "subheading":    "Thrasher · Managed Services",
  "meeting_name":  "Thrasher & Cirrius MS Weekly Touchpoint",
  "datetime":      "Monday, March 24, 2026 · 9:29 AM PDT",
  "attendees":     "Alice Smith (Cirrius Solutions), Bob Jones (Cirrius Solutions), Carol Davis (Client)",
  "facilitated_by": "Jenny Adams, Cirrius Solutions",
  "reference":     "Thrasher & Cirrius MS Weekly Touchpoint · 3/17/2026",
  "summary":       "Single narrative paragraph. Tight, outcome-focused.",

  "decisions": [
    {
      "title": "Follow-up appointments automation to be fully deprecated from Field Service Mobile",
      "body":  "Thrasher leadership decided to remove the ability for sales reps and service techs to create follow-up appointments via FSM...",
      "owner": "Matt Witt, Thrasher"
    }
  ],

  "action_items": [
    { "num": "1", "desc": "Meet with dev team to align on API requirements", "owner": "Jenny Adams", "due": "03/25/2026" }
  ],

  "raidd": [
    { "type": "Risk",       "desc": "...", "owner": "Alice Smith",   "date": "03/24/2026" },
    { "type": "Assumption", "desc": "...", "owner": "Jenny Adams",  "date": "03/24/2026" },
    { "type": "Issue",      "desc": "...", "owner": "Carol Davis",   "date": "03/24/2026" },
    { "type": "Decision",   "desc": "...", "owner": "Matt Witt",    "date": "03/24/2026" },
    { "type": "Dependency", "desc": "...", "owner": "Jenny Adams",  "date": "03/24/2026" }
  ],

  "open_questions": [
    "First question — full sentence with owner if known.",
    "Second question."
  ],

  "next_datetime": "Thursday, March 26, 2026 · 2:00 PM Central",
  "next_link":     "TBD — Matt Witt to confirm and send updated invite",
  "next_focus":    "API requirements walkthrough · E30 email review · Follow-up appointments UAT",

  "recording_url":  "https://drive.google.com/file/d/FILE_ID/view",
  "transcript_url": "https://docs.google.com/document/d/DOC_ID/edit"
}
```

## Field Notes

| Field | Notes |
|-------|-------|
| `subheading` | Client · Engagement Type (e.g. "GDI · Salesforce Implementation") |
| `decisions` | Template supports 2. Include all that were locked in this meeting. |
| `action_items` | `num` is display number (string). `due` format: MM/DD/YYYY or "ASAP". |
| `raidd` | `type` must be one of: Risk, Assumption, Issue, Decision, Dependency |
| `open_questions` | Full sentences. Template has 3 bullets; additional ones auto-inserted. |
| `footer` | Auto-generated from `subheading` as `"{subheading}  \|  Cirrius Solutions, Inc."` |

## RAIDD Type Colors

| Type | Color |
|------|-------|
| Risk | #C0392B (red) |
| Assumption | #1F5FA6 (blue) |
| Issue | #7B2D8B (purple) |
| Decision | #1A7A4A (green) |
| Dependency | #B05000 (orange) |

## Important: XML Safety

**All user content is automatically XML-escaped by the build script via `html.escape()`.** You do not need to pre-escape content in the JSON. Write natural text — ampersands, angle brackets, etc. are handled.
