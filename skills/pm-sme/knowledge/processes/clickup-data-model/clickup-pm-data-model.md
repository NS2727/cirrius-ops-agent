# ClickUp PM Data Model v1.0 (2026 Q1)

**Source:** ClickUp PM Data Model v1.0 whiteboard (2026Q1)  
**ClickUp Page ID:** 8cqa3a2-158977  
**Whiteboard:** https://app.clickup.com/9017036098/whiteboards/8cqa3a2-55557

---

## ClickUp Structural Hierarchy

ClickUp organizes work in a strict five-level hierarchy. Each level has a specific role in PM:

| Level | ClickUp Name | Color | PM Role |
|-------|-------------|-------|---------|
| 1 | **Space** | Gray | Represents the **Team** (e.g., Delta, Echo) |
| 2 | **Folder** | Purple | Represents the **Customer - Project** (one per engagement) |
| 3 | **List** | Blue | Represents a **work stream or control surface** within the project |
| 4 | **Task** | Green | Represents a **record** — Story, Requirement, Change Log entry, RAIDD entry, etc. |
| 5 | **Subtask** | Orange | Represents a **child record** — User Story is a child of its parent Requirement |

---

## Project Folder Structure

Each engagement is a **Folder** named `[Customer] - [Project]`, located inside the team's **Space**.

The folder contains the following **Lists** (each is a distinct control surface):

| List | Purpose |
|------|---------|
| **Project Plan** | Holds Milestones and Requirements (with child User Stories) — the primary delivery backlog |
| **Sprint(s)** | Active sprint work — User Stories are *added to* this list from Project Plan |
| **UAT (Customer Access)** | Customer-facing UAT tracking — User Stories are *added to* this list for Customer testing |
| **Change Log** | Environment and configuration change traceability — one record per change |
| **RAIDD Log** | Risks, Assumptions, Issues, Dependencies, Decisions — one record per RAIDD item |
| **Backlog** | Deferred or unscheduled work items — Backlog Records |

---

## Record Types (Tasks and Subtasks)

| Record | ClickUp Level | Located In | Description |
|--------|--------------|------------|-------------|
| **Milestone** | Task | Project Plan | Key delivery checkpoint or gate marker |
| **Requirement (Parent)** | Task | Project Plan | Business requirement; parent of one or more User Stories |
| **User Story (Child of Requirement)** | Subtask | Project Plan (child of Requirement) | Atomic unit of buildable work; child of its Requirement |
| **Change Log Record** | Task | Change Log | Single environment/configuration/code change entry |
| **RAIDD Log Record** | Task | RAIDD Log | Single Risk, Assumption, Issue, Dependency, or Decision |
| **Backlog Record** | Task | Backlog | Single deferred or unscheduled work item |

---

## Relationships

The data model uses four relationship types:

| Relationship | Arrow Style | Meaning |
|---|---|---|
| **Parent to Child** | Solid black → | Structural ClickUp hierarchy (e.g., Requirement → User Story) |
| **Located In** | Solid red ← | The record physically lives in this List/Folder |
| **Added To** | Dashed red → | The record is multi-homed — it appears in this List *in addition to* its home List (no duplication of data) |
| **Linked** | Dotted red → | A cross-reference relationship — records are connected but exist independently in their own Lists |

> **Critical:** All "Linked" relationships must be established using **ClickUp's native task link feature** — not via text references, @mentions, or URLs in descriptions or comments. Open the task → use the Links section → select the relationship type and target task. Description and comment text is narrative context only; it is never a substitute for a structured ClickUp task link.

---

## How User Stories Flow Through the Model

User Stories are the central work unit. Here is how a User Story moves through the model:

```
Requirement (Project Plan)
    └── User Story (Project Plan — child of Requirement)
            │
            ├── Added To → Sprint(s)         [when pulled into active sprint]
            ├── Added To → UAT               [when ready for Customer testing]
            │
            ├── Linked ↔ Change Log Record   [when a change is made to deliver this story]
            ├── Linked ↔ RAIDD Log Record    [when a risk/issue/decision is tied to this story]
            └── Linked ↔ Backlog Record      [when the story originates from or relates to a backlog item]
```

**Key principle:** "Added To" means the User Story appears in Sprint(s) and UAT *without being moved or duplicated* — it still lives in Project Plan under its Requirement. This preserves traceability: the Project Plan is always the source of truth for what was built and why.

---

## Full Structural Map

```
Team (Space)
└── [Customer] - [Project] (Folder)
    ├── Project Plan (List)
    │   ├── Milestone (Task)
    │   └── Requirement (Task)
    │       └── User Story (Subtask)
    │           ├── [Added To] Sprint(s)
    │           ├── [Added To] UAT
    │           ├── [Linked] Change Log Record
    │           ├── [Linked] RAIDD Log Record
    │           └── [Linked] Backlog Record
    ├── Sprint(s) (List)
    │   └── [User Stories added here from Project Plan]
    ├── UAT — Customer Access (List)
    │   └── [User Stories added here from Project Plan]
    ├── Change Log (List)
    │   └── Change Log Record (Task)
    ├── RAIDD Log (List)
    │   └── RAIDD Log Record (Task)
    └── Backlog (List)
        └── Backlog Record (Task)
```

---

## Key Principles for the PM SME Agent

1. **Project Plan is the source of truth for scope.** Requirements and User Stories live here. Sprint(s) and UAT are views into the same records, not separate copies.

2. **Every User Story must trace to a Requirement.** A Story without a parent Requirement is an orphan — it has no traceable business justification.

3. **Change Log, RAIDD Log, and Backlog are independent Lists** linked to Stories — they are not sub-items of Stories. Linking is bidirectional and always maintained in ClickUp.

4. **"Added To" vs. "Linked" distinction matters:**
   - *Added To* = the record exists in multiple Lists simultaneously (same ClickUp task, multiple locations)
   - *Linked* = a reference relationship between two separate ClickUp records

5. **How to create a Linked relationship — always use ClickUp's native task link feature.** Open the task → navigate to the Links section → select the relationship type → search for and select the target task. Never use description text, comments, or pasted URLs as a substitute for a structured ClickUp task link. Description and comment fields are for narrative context only. This applies to every cross-record relationship in the model: Story ↔ RAIDD entry, Story ↔ Change Log record, Story ↔ Backlog record, RAIDD entry ↔ Change Request, and any other cross-list relationship.

6. **Milestones are gate markers.** They live in Project Plan alongside Requirements and mark delivery phase transitions (Pre-Kickoff, Design Ready, UAT Exit, Go/No-Go, etc.).

7. **The Folder name follows the pattern `[Customer] - [Project]`** and is located inside the Team Space. The Salesforce Service Contract Record links to this Folder as one of its two root links.
