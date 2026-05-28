---
name: obsidian-meeting-note
description: |
  Create meeting notes in [USER_NAME]'s Obsidian vault using the standard template.
  Use when: (1) [USER_NAME] says "create meeting note", "log a meeting", "meeting with...",
  (2) After a meeting when [USER_NAME] wants to capture notes,
  (3) [USER_NAME] provides a meeting transcript to process,
  (4) Scheduling or preparing for an upcoming meeting.
  Triggers: "meeting note", "meeting with", "log meeting", "capture meeting", "meeting notes for"
---

# Obsidian Meeting Note

Create meeting notes using the vault's simplified template.

## Workflow

### 1. Gather Meeting Info

Collect or ask for:

| Field | Required | Example |
|-------|----------|---------|
| **Title** | Yes | "AI Agent Lab Planning" |
| **Area** | Yes | Area IDs from Vault Index |
| **Date** | Yes (default: today) | 2026-02-03 |
| **Attendees** | Yes | [USER_NAME], [Colleague 1], [Colleague 2] |
| **Purpose** | Yes | "Review deployment timeline" |

### 2. Determine File Location

**Filename:** `Meeting - YYYY-MM-DD - {Title}.md`

**Location by Area:**

<!-- CUSTOMIZE: Update area folders to match your Vault Index -->
| Area ID | Folder Path |
|---------|-------------|
| work | `30_Areas/Area - [Company]/Meetings/` |
| personal | `30_Areas/Area - Growth/Meetings/` |
<!-- Add more areas as needed -->

If `Meetings/` subfolder doesn't exist, create it.

### 3. Generate Note

```markdown
---
type: meeting
date: "YYYY-MM-DD"
area: {area_id}
tags: ["#kind/meeting"]
_ai:
  created_by: [agent_name]
---
# Meeting - YYYY-MM-DD - {Title}

**Attendees:** {attendees}

**Purpose:** {purpose}

---

## Discussion

- {key points from meeting}

---

## Action Items

- [ ] {action item with owner if known}
```

### 4. Write and Confirm

1. Create the file at the determined path
2. Report: "Created meeting note: `{filepath}`"
3. If [USER_NAME] provided transcript/notes, populate Discussion and Action Items

### 5. Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: [area folder]/Meetings/[filename]
```

## From Transcript

If [USER_NAME] provides a meeting transcript:
1. Extract key discussion points
2. Identify action items with owners
3. Identify attendees from the transcript
4. Populate all sections
5. Present draft for [USER_NAME]'s review before finalizing
