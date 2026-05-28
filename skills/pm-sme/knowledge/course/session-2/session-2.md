# PM SME - Course Session 2: Discovery (Part 1)

## Outcomes Aligned & Backlog Ready

_Simple is scalable | Documentation drives delivery | Consistency creates trust_

## 1. Phase: Discovery

Discovery ensures Customer outcomes, scope, and backlog are aligned and traceable so the team knows exactly what success looks like.

Why this matters: tight Discovery prevents rework and misaligned expectations, and creates a single source of truth for what we are delivering and why.

## 2. Artifacts

Session 2 includes only Discovery-specific artifacts not already covered in Session 1.

### 2.a. Project Management Folder (ClickUp)
- **Discovery Notes:** [Project] - Discovery Sessions
- **Discovery Readout:** Discovery Readout Template

### 2.b. Project Documentation Folder (Google Drive)
- **Discovery Sub-Folder**
- **Process / Journey Maps** (Lucid)

See the following **appendices** for full information on artifacts usage, naming, and storage:
- Appendix A: Artifact Catalog
- Appendix D: Naming & Storage Standards

## 3. Gate

_The gate ensures Discovery outputs are decision‑quality and ready for Design._

### 3.a. Gate Inputs
- Session 1 gate passed
- Customer SMEs confirmed and Discovery sessions scheduled (time + attendance)
- Discovery scope and agenda locked (top Requests and/or business process areas selected + objectives per session defined)

### 3.b. Gate Tests

| Artifact | Tool | Pass criteria | Evidence location |
|----------|------|---------------|-------------------|
| Outcomes + success metrics | ClickUp Doc + Drive | Outcomes and success measures documented in the Discovery Readout and acknowledged by Customer PO/Sponsor. | Project Links on Project Management Folder Overview |
| Scope boundaries | ClickUp Doc + Drive | In-scope / out-of-scope / assumptions documented in the Discovery Readout; any new expectations routed to the Change Request path. | Project Links on Project Management Folder Overview |
| Backlog is Design-ready | ClickUp | Stories created from the selected Requests and/or business process areas; prioritized; owner + target date set; testable acceptance criteria present; dependencies captured. | Project Links on Project Management Folder Overview |
| Capacity Discipline | Google Sheets | Next increment commitment fits weekly capacity plan (hours/person and remaining hours bank); constraints reflected in sequencing/target dates with one-line forecast recorded and documented in the Discovery Readout. | Project Links on Project Management Folder Overview |
| RAIDD + Decisions Live | ClickUp | Decisions submitted via RAIDD Log Intake; RAIDD Log current; EM daily review; Customer review on Weekly Touchpoint (SteerCo as needed). | Project Links on Project Management Folder Overview |
| Discovery Folder | Google Drive | Discovery sessions executed; notes/evidence captured and stored and accessible via the Discovery Folder. | Project Links on Project Management Folder Overview |
| Discovery Readout | ClickUp Doc | Delivered and acknowledged by Customer PO/Sponsor; reflects the selected Requests and/or business process areas; includes traceability to Design-ready Stories; next step to Design is explicit. | Project Links on Project Management Folder Overview |

## 4. Enforcement

### 4.a. Actions

#### 4.a.i Gate Enforcement
- Halt progression to the next phase until every test passes
- Escalate if blocked > 48 hours

#### 4.a.ii Ongoing Phase Enforcement
Follow **Appendix B: Ongoing Enforcement**.

#### 4.a.iii Discovery‑Specific Enforcement
- **Lock Discovery scope + agenda**: confirm the selected Requests and/or business process areas and workshop objectives before sessions
- **Timebox Discovery**: focus on outcomes, scope boundaries, and acceptance criteria (Design‑ready depth)
- **Traceability discipline**: every Request/Requirement discussed results in either (a) a Design‑ready ClickUp Story or (b) an explicit defer/reject decision captured in RAIDD Log
- **Capacity checkpoint before commitments**: validate planned work fits weekly hours/person plan; if not, submit a RAIDD Decision and (if Customer expectations must change) submit a Change Request

### 4.b. Meetings

#### Internal Meetings

| Meeting | Purpose | Cadence | Attendees |
|---------|---------|---------|-----------|
| Daily Pod Standup | Review ClickUp work-in-flight, blockers, dependencies, and decisions needed; enforce daily hygiene. | Daily (15 min) | Pod (EM, SA, delivery team members as assigned) |
| Discovery Prep / Synthesis | Consolidate workshop inputs into outcomes, scope boundaries, and Design-ready stories; identify gaps and decisions needed. | As needed during Discovery | EM, SA, pod leads as needed |

#### Customer Meetings

| Meeting | Purpose | Cadence | Attendees |
|---------|---------|---------|-----------|
| Discovery Workshops | Elicit requirements at decision-quality depth for priority Requests; capture constraints, dependencies, and acceptance criteria. | As needed | Customer PO + SMEs, EM, SA |
| Weekly Touchpoint | Confirm priorities for next increment, review RAIDD/decisions, confirm capacity forecast (G/Y/R), and drive next actions. | Weekly | Customer PO, SMEs as needed, EM, SA |
| Increment Demo | Show progress in the system of record; confirm alignment and readiness for Design decisions. | As needed / cadence used | Customer stakeholders as needed, EM, SA |

Follow **Appendix C: Meeting Standards**.

### 4.c. Gotchas & Fixes

| Gotcha | Why it blocks the gate | Fix (EM actions) |
|--------|------------------------|------------------|
| PO time / decision rights aren't real | Without a real PO, priorities, acceptance, and decisions stall—Discovery can't converge. | Confirm decision rights + PO time in writing; escalate immediately if insufficient. |
| Backlog without acceptance criteria | You can't prove "done," control scope, or run UAT/acceptance cleanly. | Rewrite Stories with testable AC (Given/When/Then); reject Stories without AC. |
| Discovery notes scattered across tools | The record of truth becomes unreliable; decisions and requirements drift. | Drive for docs + ClickUp for work/RAIDD/decisions; link everything; summarize into NotebookLM. |
| Scope creep via "quick asks" | Uncontrolled work breaks forecasting and Customer trust. | Submit a Change Request; assess impact; decide formally (PO/SteerCo). |
| Too detailed, too early | Analysis spiral delays Design and confuses what "ready" means. | Keep backlog at Design‑ready depth; defer micro‑tasks until Design/Build. |
| Commitments ignore capacity | Hours bank gets overrun and target dates slip when work is committed without an hours/person check. | Validate next increment against Capacity & Burndown Tracker; re‑sequence to fit; log a RAIDD Decision; submit a Change Request if expectations must change. |
