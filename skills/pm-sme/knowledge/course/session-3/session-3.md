# PM SME - Course Session 3: Discovery (Part 2 / Design)

## Solution Approved & Build‑Ready

_Simple is scalable | Documentation drives delivery | Consistency creates trust_

## 1. Phase: Discovery (Part 2 / Design)

Discovery (Part 2 / Design) ensures the solution design is approved, build-ready, and anchored to the agreed outcomes and backlog.

**Why this matters:** getting to an approved, build-ready design reduces delivery risk, shortens build cycles, and gives the Customer confidence that what we build will meet their needs.

Outputs required:
- A documented, reviewed, and **Customer‑approved Solution Design Doc (Lucid)**
- A prioritized backlog of Stories that **meet Definition of Ready (DoR)** and directly trace back to the approved design and key business processes
- Major design tradeoffs captured as **Decisions** in the RAIDD Log (and **Change Requests** where Customer expectations must change)
- A clear testing approach identified so that Development and UAT can proceed predictably

This session hard‑wires these EM behaviors:

1. **No design without a checkpoint:** Every material design outcome goes through a named **decision checkpoint** with the Customer and is captured as **Decisions** in the RAIDD Log.
2. **No Story enters Dev without traceability:** Any Story moving into **"Ready for Dev"** status must link back to approved design artifacts, meet **Definition of Ready (DoR)**, and reflect the agreed testing approach.
3. **Decisions and tradeoffs live in ClickUp, not in transient comms:** Slack, email, and meeting recordings/transcripts are for discussion and context; **ClickUp RAIDD + linked artifacts** are the evidence record.

---

## 2. Artifacts

### 2.a. Project Management Folder (ClickUp)

1. **Design Decisions (ClickUp Records)** — All material design tradeoffs logged as Decisions. Each Decision references the relevant section of the Solution Design Doc (Lucid) and the related Stories. **Location:** ClickUp list `RAIDD Log` → **Decisions** view.

2. **Dev‑Ready Stories (ClickUp Records)** — Stories meeting Definition of Ready (DoR) for Development. **Location:** Backlog list → **"Backlog Review"** view in **"Ready for Dev"** status, or Project Plan list in **"Backlog"** status.

3. **Testing Approach (ClickUp Doc)** — Overall approach and plan for testing (internal QA / external UAT), linked back to all Stories.

4. **UAT List (ClickUp List)** — When Story is in **"UAT"** status, automation adds it to the ClickUp UAT list which Customers also have access to.

### 2.b. Project Documentation Folder (Google Drive)

1. **Solution Design Doc (Lucid PDF)** — Customer‑facing doc summarizing end‑to‑end solution, key business processes, data model, integrations, and non‑functional requirements. Includes a **Design Decision Summary** section.

2. **Updated Governance Map for Build (Lucid PDF) — AS NEEDED** — Shows who approves design changes, when checkpoints occur, and how escalations flow.

3. **Testing Workbook (Google Sheet)** — Contains a Test Script for every End User scenario. Each Story is mapped to at least one End User scenario with a corresponding Test Script.

---

## 3. Gate

### 3.a. Gate Inputs
- Session 2 gate passed (Discovery outcomes and scope locked; initial backlog created)
- Design workshops/readouts completed with the right Customer decision‑makers
- Updated Governance Map ready to reflect build‑phase checkpoints and escalation
- Solution Design Doc (Lucid) drafted, reviewed internally, and ready for Customer approval
- Initial set of Stories refined toward DoR based on the emerging design

### 3.b. Gate Tests

| Artifact | Tool | Pass criteria | Evidence location |
|----------|------|---------------|-------------------|
| Solution Design Doc | Lucid | Doc is complete, reviewed internally, and presented to the right Customer decision‑makers; key business processes, integrations, data model, and non‑functional requirements are clearly described. | Linked under Project Links on the Project Management Folder overview and in relevant Stories/RAIDD Decisions. |
| Design Decisions | ClickUp RAIDD Log | All material design tradeoffs are captured as Decisions with clear rationale, owner, and status; each is linked to related Stories and, where appropriate, to the Solution Design Doc section. | ClickUp `RAIDD Log` list → Decisions view; discoverable from Project Links. |
| Dev‑Ready Stories | ClickUp Backlog | Stories that will move into Development are in "Ready for Dev" status, meet DoR (see §4.a), and link back to the Solution Design Doc and any relevant RAIDD items. | ClickUp `Backlog` list → "Backlog Review" view; Stories show linked design and RAIDD entries. |
| Testing Workbook | Google Sheet | All Stories must have a Test Script tab per End User scenario in the Testing Workbook and linked from the Story. | Testing Workbook in Google Drive + links from Stories; discoverable from Project Links. |
| Testing Approach | ClickUp Doc | The overall approach and plan for testing (internal QA / external UAT) is detailed in the Testing Approach doc, which is linked to all Stories. | Linked under Project Links on the Project Management Folder overview and in all Stories. |
| Governance Map for Build | Lucid | Governance Map includes design checkpoint, build checkpoint, UAT go/no‑go, and escalation paths; matches how the pod is actually operating. | Governance Map artifact in Project Documentation Folder; linked from Project Links. |

---

## 4. Enforcement

### 4.a. Definition of Ready (DoR) for Stories Entering Development

A Story is **"Ready"** to enter Development when **all** of the following are true:

1. **Status & priority:** Story is prioritized and sits in **"READY FOR DEV"** status in Backlog list, or **"TO DO"** status in Project Plan list.
2. **Clarity of scope:** Story describes a single, coherent outcome that a single pod can complete. `As A (Persona)`, `I Need / Want (Goal)`, and `So That (Reason)` fields are clear enough that a new developer could understand without re‑running Discovery.
3. **Acceptance criteria:** Clear, testable acceptance criteria in `Given`...`When`...`Then` format, aligned to the approved Solution Design Doc. Cover both happy path and key edge cases.
4. **Traceability to design:** Story **links directly to the relevant section** of the **Solution Design Doc (Lucid)**. Any design assumptions or tradeoffs are logged as Decisions in the RAIDD Log and linked back to the Story.
5. **Dependencies & environments:** Upstream/downstream dependencies identified, logged in RAIDD Log, and linked back to the Story.
6. **Testing approach:** Story has a **Test Script tab per End User scenario** in the Testing Workbook, linked from the Story. Story is linked to the **Testing Approach** doc.
7. **Risks, issues, and changes surfaced:** Any material risk or open issue is logged in the **RAIDD Log** with an owner and linked back to the Story.

### 4.b. Actions
- **Enforce DoR before Development:** EM and SA ensure no Story moves into **"READY FOR DEV"** or **"TO DO"** unless it meets DoR and links to the Solution Design Doc.
- **Daily RAIDD hygiene:** EM reviews the RAIDD Log daily.
- **Keep Governance Map and practice in sync:** When actual behavior diverges from the Governance Map, EM either brings practice back in line or updates the Governance Map.
- **Change control separation:** When design discussions reveal new or changed expectations, route through **Change Request**.
- **Maintain evidence systems of record:** Artifacts live in Google Drive and are linked from ClickUp Project Links.

### 4.c. Gotchas & Fixes

| Gotcha | Why it blocks the gate | Fix (EM actions) |
|--------|------------------------|------------------|
| Design not in Project Links | Design evidence is not discoverable; reviewers can't verify solution approval or traceability. | Store the Solution Design Doc in the Project Documentation Folder and link it in Project Links and relevant Stories. |
| Decisions lost in transient comms | Key design tradeoffs are undocumented or buried, leading to missing rationale and unclear ownership. | After significant discussion, create/update RAIDD Decisions/Issues and link them to the Solution Design Doc and Stories. |
| Stories lack traceability to design | Stories move to Development with no proof they align to approved design. | Enforce DoR: do not allow Stories into "Ready for Dev" unless they link to the relevant Solution Design Doc section. |
| Governance Map not followed | Approvals and escalations occur outside documented process. | Treat the Governance Map as a living artifact; update it when practice changes. |
| Change control bypassed | Scope/timeline/budget changes happen informally, resulting in uncontrolled project drift. | When new or changed expectations arise, route them through Change Request instead of quietly altering scope. |
