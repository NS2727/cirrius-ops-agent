# PM SME - Course Session 5: Development (Part 2 / UAT + Release Readiness)

## Evidence‑Backed UAT, Controlled Defects, and a Decision‑Quality Go/No‑Go Pack

_Simple is scalable | Documentation drives delivery | Consistency creates trust_

---

## 1. Phase: Testing (Part 2 / UAT + Release Readiness)

Testing is the phase covering Customer‑facing UAT work required to move from internally tested Stories to a decision‑quality Go/No‑Go pack for deployment.

**Why this matters:** Unmanaged or under‑evidenced UAT burns Customer trust and time on avoidable defects, introduces scope creep through "while you're in there…" requests, and leaves the team without a defensible view of coverage, quality, and risk going into cutover.

This session hard‑wires these EM behaviors:

1. **No UAT without a plan** — UAT scope, testers, environments, and success criteria are defined before execution and tracked in ClickUp + Testing Workbook (not just slides or Slack).
2. **No Story exits UAT without evidence** — Every Story in the release either (a) has passed UAT with evidence (Testing Workbook + ClickUp UAT fields) or (b) is explicitly deferred or risk‑accepted with RAIDD coverage and Change Requests as needed.
3. **No silent contract impact from UAT** — Any material scope/schedule/budget impact discovered in UAT is captured as a RAIDD entry + Change Request, not handled "on the side".
4. **No Go/No‑Go without a pack** — The Go/No‑Go decision is made from an evidence‑backed pack anchored to ClickUp views + Testing Workbook, not anecdotes.

---

## 2. Artifacts

_Artifacts are the evidence that UAT was planned, executed, and evaluated in a controlled way._

**Reminder:** Per the Course Appendices testing standard, all Stories have at least one Test Script per End User scenario. Test Scripts live in the Testing Workbook, and each Story links to its scripts.

### 2.a. Project Management Folder (ClickUp)

1. **Stories in UAT & Ready for Release (ClickUp Records)** — Track Stories in UAT and Stories ready for release using ClickUp list and Project Plan views. Traceability: Contract → Requirement/Request → Story → Test Script(s) → UAT Results → RAIDD/Change Requests.

2. **UAT Defects (ClickUp List)** — UAT defects are logged in the **UAT Defects** list in the Project Management Folder, with severity and disposition, and linked to the relevant Stories and Requirements/Requests. RAIDD is used to track any escalated risks, issues, or decisions arising from these defects, not as the primary defect log.

3. **Change Requests from UAT (ClickUp Records)** — Any material scope/schedule/budget impacts arising from UAT are captured as Change Requests, each paired with a RAIDD entry and cross‑linked to affected Stories, Requirements/Requests, and defects.

4. **Go/No‑Go Pack (ClickUp Doc / Views)** — A curated Go/No‑Go summary (release scope, coverage summary, defect summary, RAIDD highlights, Change Requests, recommendation) stored as a ClickUp Doc or central view set and linked from Project Links.

### 2.b. Project Documentation Folder (Google Drive)

1. **Testing Workbook (Google Sheet)** — The UAT evidence spine: one or more Test Scripts per End User scenario per Story, with UAT results (Pass/Fail, notes, date, tester) per scenario. Located in the Project Documentation Folder in a Testing/UAT subfolder and linked from Project Links.

2. **UAT Approval & Go Sign-Off (Google Doc / Microsoft Word)** — Single customer-facing document used as the formal gate artifact between Development (UAT) and Deployment. Summarizes what was tested, what was found, key defects and Change Requests, risk posture, and the recommended decision, and captures the final Go / Conditional Go / No-Go sign-off. Stored in the Project Documentation Folder (Testing/UAT or Gate Approvals subfolder) and linked from Project Links. The document references ClickUp views and the Testing Workbook rather than duplicating detailed data.

---

## 3. Gate: UAT Complete & Release Ready

_This gate ensures UAT has been executed to a standard where the Go/No‑Go decision can be made confidently._

### 3.a. Gate Inputs

- Session 4 gate passed (Dev‑phase DoD met; internal QA evidence captured).
- UAT scope and testers confirmed (which Stories/scenarios; which End Users).
- UAT environments prepared and stable (data, access, integrations).
- Testing Workbook fully scripted per Story and End User scenario.
- RAIDD Log active and current, including UAT‑related risks/dependencies.

### 3.b. Gate Tests

| Artifact | Tool | Pass criteria | Evidence location |
|----------|------|---------------|-------------------|
| Stories in UAT & Ready for Release | ClickUp lists/views | UAT status/fields complete; traceability to Test Scripts | ClickUp Project Management Folder – Stories in UAT views, discoverable from Project Links. |
| Testing Workbook | Google Sheet | Scripts and results filled in for each in-scope Story/scenario; gaps logged as risks | Project Documentation Folder in Google Drive (Testing/UAT subfolder), linked from Project Links. |
| UAT Defects | ClickUp UAT Defects list | All defects captured, triaged, and dispositioned; no unexplained open Sev 1–2 defects in the release | ClickUp UAT Defects list in the Project Management Folder, discoverable from Project Links. |
| Change Requests | ClickUp | All material changes from UAT represented as CRs with Customer decisions and links to impacted Stories | ClickUp Change Requests list, discoverable from Project Links. |
| Go/No-Go Pack | ClickUp Doc/view set | Contains release scope, coverage summary, defect summary, key RAIDD items, Change Requests, and a recommendation | Go/No-Go Doc and views, discoverable from Project Links. |
| UAT Approval & Go Sign-Off | Google Doc / Microsoft Word | Signed or otherwise explicitly approved UAT Approval & Go Sign-Off document exists for the release, reflecting the current scope, UAT results, defects, risks, and Change Requests, and linking to the canonical ClickUp pack. | Project Documentation Folder in Google Drive (Testing/UAT or Gate Approvals subfolder), linked from Project Links. |

### 3.c. Gate Outputs

- **All Pass:** All UAT gate tests are satisfied and the pod may proceed to schedule and prepare the **Customer Go/No-Go Meeting** for this release, using the Go/No-Go pack as the primary input to that decision and to downstream cutover planning (Session 6).
- **Any Fail:** The release is **not** ready to proceed. The pod must halt progression, remediate the failing items (e.g., missing test coverage, unresolved Sev 1–2 defects, incomplete Go/No-Go pack, unapproved Change Requests), and **escalate via RAIDD and/or SteerCo** when the issue materially impacts scope, schedule, or budget, or the release timeline is at risk and cannot be resolved within the pod's control.

The signed **UAT Approval & Go Sign-Off** document is stored in the Project Documentation Folder and linked from Project Links, and the corresponding Go / Conditional Go / No-Go decision is logged as a RAIDD Decision in ClickUp.

---

## 4. Enforcement

_Ongoing enforcement for this phase follows **Appendix B: Ongoing Enforcement**, with a specific focus here on UAT execution, defect control, and preparing an evidence-backed Go/No-Go decision._

The UAT Approval & Go Sign-Off document serves as the formal gate artifact, summarizing and approving the release based on the canonical records in ClickUp and the Testing Workbook.

### 4.a. Definition of Done (DoD) for Stories Exiting UAT (Ready for Deployment)

1. **Status & ownership** — Story in a Ready for Release/Deployment status with clear owner for cutover.
2. **UAT results** — All associated Test Scripts show Pass (or explicitly accepted exceptions) with notes where helpful.
3. **Evidence captured** — UAT outcomes reflected in ClickUp via UAT‑related fields and, where helpful, comments/attachments.
4. **Defects resolved or dispositioned** — All UAT defects are resolved, deferred via RAIDD with risk accepted, or out‑of‑scope via approved Change Request.
5. **Traceability intact** — Full chain from Contract → Requirement/Request → Story → Test Script(s) → UAT results → RAIDD/CRs.
6. **No silent contract impact** — Any material impact from UAT has a RAIDD entry and, where appropriate, an approved Change Request before inclusion in the release.

### 4.b. Actions (EM‑Centric Enforcement)

- Daily internal UAT triage huddles to review Stories in UAT, defect queue, and RAIDD items; decide on fixes vs deferrals vs scope changes; and update ClickUp + Testing Workbook live.
- Structured Customer UAT touchpoints that use ClickUp UAT views and Testing Workbook as the agenda and route new expectations through RAIDD + Change Requests.
- Go/No‑Go prep that assembles the Go/No‑Go pack from live data and pre‑briefs Delivery Director / Sponsor when risk posture is tight or trending to Conditional Go/No‑Go.

### 4.c. Meetings

#### Internal Meetings

| Meeting | Purpose | Cadence | Attendees | Outputs |
|---------|---------|---------|-----------|---------|
| Daily Pod Standup | Review ClickUp work-in-flight, blockers, dependencies, and decisions needed; enforce daily hygiene and control visibility. | Daily (15 min) | Pod (EM, SA, delivery team members as assigned) | Updated ClickUp Story statuses and fields; blockers and dependencies captured or updated in the RAIDD Log; next actions and owners confirmed. |
| UAT Triage / Readiness Review | Drive daily progress through UAT, unblock testers, and make decisions on defects and scope (fix vs defer vs change). | Daily during active UAT | EM, SA, relevant dev/QA team members | Updated UAT Story statuses and UAT-related fields in ClickUp; UAT defects triaged and updated in the UAT Defects list; Testing Workbook updated with latest results; clear list of fixes, deferrals, and scope changes to route through Change Requests as needed, with RAIDD entries only for escalated risks, issues, or decisions. |
| Internal Go/No-Go Prep | Assemble and review the Go/No-Go pack, align on recommendation (Go / Conditional Go / No-Go), and plan how to present risk posture. | Once per release, before the Customer Go/No-Go meeting | EM, SA, Delivery Director (as needed) | Draft or updated Go/No-Go pack (ClickUp Doc/views) assembled; risk posture and recommendation documented; list of pre-Go/No-Go follow-ups and owners captured in ClickUp (Stories/RAIDD). |

#### Customer Meetings

| Meeting | Purpose | Cadence | Attendees | Outputs |
|---------|---------|---------|-----------|---------|
| Weekly Touchpoint | Review progress in ClickUp, confirm priorities for the next increment, review RAIDD, confirm capacity forecast (G/Y/R), and drive decisions/next steps. | Weekly (30–60 min) | Customer PO, key Customer SMEs (as needed), EM, SA | Priorities and near-term scope confirmed and reflected in ClickUp; RAIDD Log updated with new/changed risks, issues, decisions, and dependencies; capacity forecast (G/Y/R) and any required Change Requests documented. |
| Customer UAT Working Sessions | Walk through Stories and scenarios in UAT, clarify expectations, and agree on defect handling and any scope changes. | As needed (often 1–2x/week) during UAT | Customer PO + SMEs, EM, SA | UAT results recorded in the Testing Workbook and ClickUp UAT fields; new or updated UAT defects logged and triaged in the UAT Defects list; scope changes or new asks routed into Change Requests with links to Stories and any related RAIDD entries. |
| Customer Go/No-Go Meeting | Make an explicit Go / Conditional Go / No-Go decision for the release based on the assembled Go/No-Go pack. | Once per release | Customer Sponsor/execs, Customer PO, EM, SA, Delivery Director (as needed) | Formal Go / Conditional Go / No-Go decision captured as a RAIDD Decision and in the Go/No-Go pack; agreed list of follow-up actions captured in ClickUp; confirmed deployment window and communication plan. |
| Monthly SteerCo | Review KPIs/outcomes, burn vs hours bank, major risks/issues, change requests/decisions, and escalation items. | Monthly (30–60 min, as needed) | Customer Sponsor/execs, Customer PO, EM, SA (Delivery Director as needed) | SteerCo readout deck and/or notes updated and stored in the Project Documentation Folder (and linked in Project Links); directional decisions and escalations captured as RAIDD Decisions/Issues; any resulting scope/schedule/budget changes initiated as Change Requests and linked back to the Service Contract and Project Plan. |

### 4.d. Gotchas & Fixes

| Gotcha | Why it breaks the phase | Fix (EM actions) |
|--------|------------------------|------------------|
| UAT done informally in Slack/email | No system-of-record, no traceability, missed defects | Enforce all UAT activity in ClickUp + Testing Workbook |
| Test Scripts incomplete or missing for some Stories | Coverage gaps, untested scenarios, defensibility lost | Require at least one Test Script per End User scenario for every Story |
| Defects tracked only in chat or ad‑hoc spreadsheets | Defects lost or missed, no audit trail | Log all UAT defects in the ClickUp UAT Defects list with severity/disposition; use RAIDD only for risks, issues, or decisions arising from those defects. |
| New asks discovered in UAT handled as quick favors | Scope creep, contract exposure, no Customer approval | Route all material changes through RAIDD + Change Request |
| Go/No‑Go decided without a pack | Decisions made on anecdotes, not evidence; risk of missed issues | Require a centralized Go/No‑Go pack anchored to ClickUp views + Testing Workbook |
