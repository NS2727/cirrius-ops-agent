---
name: people-note-creator
description: |
  Create person notes in [USER_NAME]'s Obsidian vault for relationship tracking.
  Use when: (1) [USER_NAME] mentions meeting someone new worth tracking,
  (2) [USER_NAME] says "create a person note", "add person", "track this person",
  (3) [USER_NAME] wants to document a contact or relationship,
  (4) After a meeting where a new person was introduced.
  Triggers: "person note", "add person", "new contact", "track this person", "who is [name]" (if creating)
---

# People Note Creator

Create person notes for relationship tracking and context preservation.

## Workflow

### 1. Gather Person Info

Collect or ask for:

| Field | Required | Example |
|-------|----------|---------|
| **Name** | Yes | "Jane Smith" |
| **Organization** | Yes | "Experian" |
| **Role/Title** | No | "EES Program Manager" |
| **Relationship** | Yes | "Client contact", "Colleague", "Vendor" |
| **Context** | Yes | How [USER_NAME] knows them, what they work on together |
| **Areas** | No | Area IDs from Vault Index (e.g., work, personal) |

### 2. Generate Person ID

Create a lowercase ID: `firstname.lastname` or `firstname` if last name unknown.

Examples:
- Jane Smith → `jane.smith`
- Ryan E. → `ryan.e`
- Gavin → `gavin`

### 3. Determine File Location

**Filename:** `Person - {Name}.md`

Example: `Person - Jane Smith.md`

**Location:** `40_Resources/People/`

### 4. Generate Note

Use this template:

```markdown
---
type: person
description: "{context - one line}"
person_id: "{id}"
organization: "{org}"
role_title: "{role}"
relationship: "{relationship type}"
areas: ["{area_id}"]
tags: ["#kind/person"]
_ai:
  created_by: [agent_name]
---

# {Name}

## Context

**Organization:** {organization}
**Role:** {role/title or "Unknown"}
**Relationship:** {how [USER_NAME] knows them}

## Key Facts

- {relevant background from conversation}
- {expertise/interests if known}

## Associated Areas/Projects

- [[Area - {related area}]]

## Interaction Log

### {today's date YYYY-MM-DD}
- Initial contact noted

## Contact

- Email: {if provided}
- Phone: {if provided}
- LinkedIn: {if provided}
```

### 5. Update Vault Index

Add to `10_Command Center/Vault Index.md` under `## People Registry`:

```markdown
| {person_id} | {Name} | {Context} |
```

### 6. Write and Confirm

1. Create file at `40_Resources/People/`
2. Update Vault Index People Registry
3. Report: "Created person note: `{filepath}` and updated People Registry"

### 7. Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: 40_Resources/People/[filename]
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Updated: 10_Command Center/Vault Index.md - added person [name]
```

## Relationship Types

| Type | Use For |
|------|---------|
| Colleague | Cirrius team members |
| Client | Customer contacts |
| Vendor | Service providers, partners |
| Friend | Personal relationships |
| Family | Family members |
| Mentor | Advisors, coaches |
| Mentee | People [USER_NAME] mentors |
| Community | Neighborhood, civic, volunteer |

## Area IDs

<!-- CUSTOMIZE: Update these to match your Vault Index Areas -->
| Area ID | Full Name |
|---------|-----------|
| work | [Your Company] |
| personal | Personal Growth |
<!-- Add more areas as needed -->

## Quick Create (Minimal Info)

If only name and context are known:

1. Create note with name only
2. Set organization to "Unknown"
3. Set relationship to best guess
4. Add to Vault Index
5. Note that details can be filled in later
