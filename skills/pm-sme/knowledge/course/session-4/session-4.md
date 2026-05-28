# PM SME - Course Session 4: Development (Part 1 / Build + Internal QA)

## Build Complete, Internally Tested & Under Explicit Change Control

_Simple is scalable | Documentation drives delivery | Consistency creates trust_

---

## 1. Phase: Development (Part 1 / Build + Internal QA)

Development (Part 1) covers the **build and internal QA** work needed to get from an approved design and dev‑ready Stories to:

- Working configuration/customizations that meet the approved design.
- Internal QA completed with **evidence** that each Story behaves as intended.
- All material changes in **scope, schedule, or budget** captured and governed as **Change Requests**, with visible RAIDD Log record and Customer communication.

**Why this matters:** Development is where uncontrolled "small changes", weak QA, and invisible scope creep quietly destroy **margins, trust, and predictability**.

- If build work is not explicitly tied back to approved design and Stories, teams silently re‑open Discovery inside Development.
- If internal QA is informal ("it works on my machine"), defects slide into UAT, burning Customer goodwill and time.
- If environment changes are not captured and governed through the Change Log, the engagement drifts operationally: changes are made without a clear record of what moved where, when, by whom, or why.
- If contract impacts (scope, schedule, or budget) are not captured and governed through formal Change Requests (with supporting RAIDD entries), the engagement drifts commercially: more work is done than contracted, dates slip, and nobody can show a clear evidence trail for what was approved.

This session hard‑wires these EM behaviors:

1. **No work without a Story** — All build activity is driven by Stories that met Definition of Ready (DoR) in Session 3 and are now in active Development.
2. **No Story exits Dev without evidence** — Each Story must meet Definition of Done (DoD) for Development before it moves to UAT.
3. **No silent environment change** — Any change made to a Customer environment (config change, code deployment, integration update, bulk data load, etc.) is captured in the **Change Log** and linked back to the relevant Story.
4. **No silent contract impact** — Any material impact to **scope, schedule, or budget** is captured as a **RAIDD Log** record and formal **Change Request**, and is reviewed with / approved by the Customer. The RAIDD entry, Change Request, and impacted Stories are all cross‑linked and surfaced in Customer status reporting.

**Systems-of-record this phase leans on:**
- **ClickUp:** Stories, Change Log records, RAIDD Log records, Change Request records.
- **Google Drive:** Testing Workbook, Capacity & Burndown Tracker.

---

## 2. Artifacts

_Artifacts are how we evidence that Development is controlled, tested, and operating under explicit change control._

### 2.a. Project Management Folder (ClickUp)

1. **In‑Progress & Ready‑for‑UAT Stories (ClickUp Records)**
   - Stories actively being built or completed during Development. Each Story:
     - Was **Dev‑Ready** from Session 3 (meets DoR, linked to design & Testing Workbook).
     - Shows status progression through Development (e.g., `In Progress` → `QA` → `UAT`).
     - Links to its **Test Script(s)** and QA evidence attached.
   - **Location – In‑Progress:** ClickUp `Backlog` or `Project Plan` list → views showing Stories in **active Dev statuses**.
   - **Location – Ready‑for‑UAT:** ClickUp `UAT` list → "Cirrius Review" view.
   - **Traceability:** Stories linked back to **Requirement / Request** so a reviewer can follow: Story → Design → Requirement / Request → Contract.

2. **RAIDD Log (ClickUp Records)**
   - Tracks the **governance** around Development, including:
     - Risks / issues related to build, internal QA, environments, and capacity/burn.
     - Decisions on design tradeoffs that affect how Stories are implemented.
     - Dependencies across Stories and the related Requirements / Requests.
     - The risk / issue / decision side of any Change Requests raised in this phase.
   - **Location:** ClickUp `RAIDD Log` list → filtered views for **Risks**, **Issues**, **Decisions**. Linked under **Project Links**.
   - **Traceability:** Entries linked back to the relevant **Story** or **Requirement / Request** so a reviewer can follow: RAIDD Log → Story → Design → Requirement / Request → Contract.

3. **Change Log (ClickUp Records)**
   - Single source of truth for **changes made to the Customer's environments during the engagement** — what changed, where, when, by whom, and why.
   - **Location:** ClickUp `Change Log` list → **All Change Log** view.
   - **Traceability:** Entries linked back to the relevant **Story** so a reviewer can follow: Change Log → Story → Design → Requirement / Request → Contract.

4. **Change Requests (ClickUp Records)**
   - Catalog of all **material scope, schedule, or budget changes** that have been raised or requested, the decision taken, and the Customer approval details.
   - **Location:** ClickUp `Change Requests` list → **All Requests** view.
   - **Governance Traceability:** Each Change Request is **paired with a RAIDD Log entry** that tracks the risk/issue/decision around it, and is cross‑linked to relevant **Stories** and **Requirements / Requests**.

5. **QA Evidence (ClickUp Story Records)**
   - Concrete **QA artifacts** (screenshots, exports, logs, etc.) supporting internal QA sign‑off before UAT, added directly to the relevant Story as a comment to evidence the results recorded in the `QA Passed` custom field and Testing Workbook.
   - **Location:** ClickUp as `Comments` on the relevant Story.
   - **Traceability:** For each Story, a reviewer can follow: Story → attached QA evidence → corresponding Test Script in Testing Workbook → Story → QA Passed field.

### 2.b. Project Documentation Folder (Google Drive)

1. **Testing Workbook (Google Sheet)**
   - Single location showing **Test Scripts** and **test results** for all scenarios for each Story, evidencing that internal QA has been planned and executed.
   - **Location:** Google Drive → Project Documentation Folder → **Development Folder**. Also linked from **Project Links** on the Project Management Folder overview in ClickUp.
   - **Traceability:** Each Story is linked to all relevant test script scenarios (tabs) in the workbook via the `Test Script` custom field, so a reviewer can follow: Contract → Requirement / Request → Story → Test Scripts → Results.

2. **Capacity & Burndown Tracker (Google Sheet)**
   - Single location showing **planned vs actual capacity and burn** for the pod across the engagement, evidencing that the team's hours, roles, and increments are tracking to the project plan (or signaling when a replanning / Change Request discussion is needed).
   - **Location:** Google Drive → Project Documentation Folder → **Project Management folder**. Also linked from **Project Links** on the Project Management Folder overview in ClickUp.
   - **Traceability:** Each Sprint allocation and pod member's time entries tie back to the **ClickUp Project Plan / Stories** and time entries in **Harvest**, so a reviewer can follow: Contract → Project Plan (ClickUp) → Sprint (ClickUp) → Capacity & Burndown Tracker.

---

## 3. Gate

_The gate ensures Development is controlled, internally tested, and operating under explicit change control before Stories are exposed to Customer UAT._

### 3.a. Gate Inputs

- Session 3 gates passed.
- Stories passed DoR and sit in `TO DO` (Project Plan) or `READY FOR DEV` (Backlog).
- Testing Workbook and Testing Approach artifacts in place from Session 3.
- RAIDD Log active and current.

### 3.b. Gate Tests

| Artifact | Tool | Pass criteria | Evidence location |
|----------|------|---------------|-------------------|
| In‑Progress & Ready‑for‑UAT Stories | ClickUp | Stories that will move into UAT are in `UAT` status, meet Dev‑phase DoD (see §4.a), and have all traceability links established. | **In‑Progress:** ClickUp `Backlog` or `Project Plan` list → active Dev status views. **Ready‑for‑UAT:** ClickUp `UAT` list → "Cirrius Review" view. |
| QA Evidence | ClickUp | Concrete QA artifacts (screenshots, exports, logs, etc.) supporting internal QA sign‑off before UAT, added as comments on the Story evidencing the `QA Passed` custom field and Testing Workbook. | ClickUp as `Comments` on the relevant Story. |
| Change Log | ClickUp | All environment changes related to Development (config, code, integrations, data, etc.) are captured in the Change Log and linked back to the relevant Stories. | ClickUp `Change Log` list → **All Change Log** view. |
| Change Requests | ClickUp | Any material scope/schedule/budget changes identified during Development are captured as Change Requests with status and Customer approval details, and are linked back to relevant ClickUp records. | ClickUp `Change Requests` list → **All Requests** view. |
| RAIDD Log | ClickUp | All Development phase risks/assumptions/issues/decisions/dependencies (including those tied to Change Requests and environment changes) are logged, assigned, have a `Next Action`, and are current. | ClickUp `RAIDD Log` list → filtered views for **Risks**, **Issues**, **Decisions**. Linked under **Project Links**. |
| Testing Workbook | Google Drive | Test Scripts are written for each scenario for all Stories. Each Story is linked to all relevant test script scenarios (tabs) in the workbook via the `Test Script` custom field. | Google Drive → Project Documentation Folder → **Development Folder**. Also linked from **Project Links**. |

---

## 4. Enforcement

_Enforcement is how we keep Development controls alive after the gate — not just during a single sprint review._

### 4.a. Definition of Done (DoD) for Stories Exiting Development (Ready for UAT)

A Story is **"Done (Dev)"** and ready to enter UAT when **all** of the following are true:

1. **Status & ownership:** The Story sits in **`UAT`** status, with a tester and due date assigned.
2. **Acceptance Criteria:** The Acceptance Criteria on the Story are met in the build and explicitly verifiable via testing.
3. **Internal QA passed:** Internal QA has been performed and passed, defects logged and resolved (or explicitly deferred with RAIDD Log record coverage), QA evidence is captured as comments on the Story, and QA results are confirmed via the `QA Passed` custom field on the Story.
4. **Traceability established:** The Story links directly to all relevant artifacts and records (Solution Design, Test Scripts, QA Evidence, RAIDD Log, Change Log, Change Request).
5. **Dependencies & data handled:** Environment / data pre‑requisites for this Story have been met or explicitly called out, and any related **Dependencies** or **Deferrals** are captured as **RAIDD Log** records and linked back to the Story.
6. **Environment changes logged:** All environment changes required to support the development of the Story are captured in the **Change Log** and linked back to the Story.
7. **No silent contract impact:** If delivery of this Story revealed a **material scope/schedule/budget impact**, it is captured as a **Change Request** and accompanying **RAIDD Log** record, with Customer approval status clearly visible.

### 4.b. Actions

- **Enforce DoD before UAT:** EM and SA ensure no Story moves into `UAT` unless it meets Dev‑phase DoD and has all required links (Solution Design, Test Scripts, QA Evidence, RAIDD Log, Change Log, Change Request).
- **Daily RAIDD hygiene:** EM reviews the **RAIDD Log** daily during Development to:
  - Convert emerging Dev/QA concerns into **Risks, Issues, and Decisions**.
  - Tie Change Requests to RAIDD entries and impacted Stories.
  - Keep Customer‑visible risks / issues ready for Weekly Touchpoint and SteerCo.
- **Change control separation:**
  - Use the **Change Log** for environment changes.
  - Use **Change Requests + RAIDD** for material scope/schedule/budget impacts.
- **Maintain evidence systems-of-record:** Ensure artifacts live in the correct systems-of-record (ClickUp vs Google Drive) and are discoverable by linking to relevant records.

### 4.c. Meetings

#### Internal Meetings

| Meeting | Owner | Participants | Cadence | Purpose | Evidence Produced |
|---------|-------|-------------|---------|---------|-------------------|
| Daily Standup | EM | Pod members | Daily | Coordinate Development work, surface blockers, confirm what is moving to internal QA. | Updates to Stories, RAIDD entries for new risks/issues, notes on capacity/burn. |
| Dev/QA Working Session | SA / SC | Consultants, QA, BA, SC, SA | As needed during Development | Work through complex Stories, clarify design intent, and align on test coverage. | Decisions and actions captured in Stories/RAIDD; updates to Testing Workbook. |
| Defect Triage | SC / QA Lead | EM, SA, SC, QA Lead, Consultants | Multiple times weekly during active QA | Review and prioritize defects, assign owners, decide on fix vs defer, identify Change Requests if scope/timeline impact emerges. | Updated defect statuses in Stories; RAIDD entries and potential Change Requests. |

#### Customer Meetings

| Meeting | Owner | Participants | Cadence | Purpose | Evidence Produced |
|---------|-------|-------------|---------|---------|-------------------|
| Weekly Touchpoint | EM | EM, key Customer stakeholders, relevant pod members | Weekly | Maintain alignment on Development progress, risks, and upcoming UAT readiness; surface any Change Requests. | Status notes; RAIDD reviewed/updated; Change Requests summarized; links to Change Log where relevant. |
| SteerCo | EM | EM, Customer Executive Sponsor, Cirrius Leadership Sponsor | Monthly | Provide executive‑level visibility into Development progress, Change Requests, and major risks/issues. | Pack includes links to RAIDD, Change Request Register, Change Log; decisions/escalations logged in RAIDD. |

### 4.d. Gotchas & Fixes

| Gotcha | Why it blocks the gate | Fix (EM actions) |
|--------|------------------------|------------------|
| Environment changes not logged | Reviewers cannot see what changed, where, when, or why; debugging and audit trail suffer, and production readiness is unclear. | Stand up and enforce use of the Change Log; require entries for all environment changes related to Stories and Requirements / Requests. |
| Defects leaking into UAT | Customer encounters avoidable defects, burning trust and time; UAT becomes QA. | Enforce Dev‑phase DoD and internal QA completion before moving Stories to UAT; require Testing Workbook and QA evidence as gate checks. |
| Change control bypassed | Scope/timeline/budget changes happen informally, resulting in uncontrolled project drift and mismanaged Customer expectations. | Route material impacts through **Change Requests + RAIDD Log**, with Customer review/approval; reflect decisions in status reports. |
| RAIDD not updated | Risks/issues/decisions from Development stay in transient comms, making it hard to manage or escalate. | Convert Slack/email/meeting outcomes into RAIDD Log entries, assign owners, and keep them current; use RAIDD Log as the backbone of status and SteerCo reporting. |
| Testing artifacts hard to find | QA evidence is scattered or missing, making it impossible to verify readiness quickly. | Enforce Stories linked directly to scenarios (tabs) in Testing Workbook and QA evidence exists only on Story as comment; treat these as required artifacts at the gate. |
