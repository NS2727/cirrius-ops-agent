# Discovery Sessions Template

**ClickUp Page ID:** 8cqa3a2-151757  
**Parent:** Discovery Templates (8cqa3a2-129397)

## How to Install

1. Enter the **Templates** library in ClickUp.
2. Check the **Docs** option in the left sidebar under "Template types".
3. Click the **Workspace Templates** option at the top of the left sidebar.
4. Identify the **Discovery Notes Doc Template**, click into it.
5. Click the **Use template** button in the top right of the window that appears.

---

## Template Structure

The Discovery Sessions template creates the following ClickUp Doc hierarchy for each project:

```
[Project] - Discovery Sessions
├── [MM/DD/YY] - [Meeting 1 Title]
│   ├── [Person 1] - [MM/DD/YY] - [Meeting Title]    (individual notes)
│   ├── [Person 2] - [MM/DD/YY] - [Meeting Title]    (individual notes)
│   └── [Person 3] - [MM/DD/YY] - [Meeting Title]    (individual notes)
├── [MM/DD/YY] - [Meeting 2 Title]
│   ├── [Person 1] - [MM/DD/YY] - [Meeting Title]
│   ├── [Person 2] - [MM/DD/YY] - [Meeting Title]
│   └── [Person 3] - [MM/DD/YY] - [Meeting Title]
└── [MM/DD/YY] - [Meeting 3 Title]
    ├── [Person 1] - [MM/DD/YY] - [Meeting Title]
    ├── [Person 2] - [MM/DD/YY] - [Meeting Title]
    └── [Person 3] - [MM/DD/YY] - [Meeting Title]
```

---

## Per-Meeting Page Template (Meeting Level)

Each `[MM/DD/YY] - [Meeting Title]` page uses this structure:

```
## Meeting Details
[@-mention ClickUp meeting task here]

## Agenda

### 1. Topics
1.
   1. ...
   2. ...
   3. ...

### 2. Callouts
1.
   1. ...
   2. ...
   3. ...

### 3. Outputs
1.
   1. ...
   2. ...
   3. ...
```

---

## Per-Person Notes Page

Each `[Person] - [MM/DD/YY] - [Meeting Title]` sub-page is blank by default — used for individual stakeholder discovery notes taken during the session. These sub-pages capture one stakeholder's responses and should be linked back to the meeting-level parent page.

---

## Naming Conventions

| Page Type | Pattern |
|-----------|---------|
| Project Root | `[Customer] - Discovery Sessions` |
| Session (meeting) | `[MM/DD/YY] - [Discovery Session Topic]` |
| Per-person notes | `[First Last] - [MM/DD/YY] - [Session Topic]` |

---

## Storage

Discovery Sessions docs live in the **ClickUp Project Management Folder** for the engagement, under the Discovery phase section. The doc root should be linked in **Project Links** on the ClickUp Project Overview.
