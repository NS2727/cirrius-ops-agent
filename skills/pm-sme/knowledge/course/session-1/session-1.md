# PM SME - Course Session 1

## Course Overview

### Purpose
Train Cirrius Engagement Managers (EMs) in mission-critical PM controls that keep Salesforce engagements on the rails.

- `SME-I` This course, with that purpose.
- `SME-II` Advanced course, available 2026 Q3. Focus will be delivery quality tracking, advanced ClickUp use, agentic PM, and restoring challenged projects to health.

### Session Map (7 sessions)
1. **Overview (Pre‑Kickoff)** — stand up engagement fundamentals
2. **Discovery (Part 1)** — outcomes/scope/backlog ready
3. **Discovery (Part 2 / Design)** — solution approved & build‑ready
4. **Development (Part 1)** — Build + internal QA; Change Log control
5. **Development (Part 2)** — UAT + release readiness; evidence/Go‑No‑Go pack
6. **Deployment** — cutover/go‑no‑go decision; validation evidence
7. **Post‑Deployment** — hypercare controls, exit readiness, post‑release readout

### General Callouts
- **"Customers", not "Clients":** contract language is "Customer", so we follow that for clarity.
- **"Workspace", not "task manager":** ClickUp is a fully-featured space for working as a team, not just a tool for tracking tasks.
  - `Records, not "tasks":` Though ClickUp calls them "tasks" by default, each item is more like a "record" in Salesforce.
  - `Consolidation and integration:` We are intentionally consolidating disparate tools into a single workspace.
  - `We don't work out of Slack:` Slack is for comms only. We work out of ClickUp.

---

# Session 1: Pre-Kickoff

_Simple is scalable | Documentation drives delivery | Consistency creates trust_

## 1. Phase: Pre-Kickoff

Pre-Kickoff ensures the engagement is stood up to Cirrius Project Delivery (PD) standards, with scope, governance, and execution scaffolding in place before work begins.

Why this matters: getting PD scaffolding right up front reduces downstream thrash, keeps Customer outcomes traceable, and gives leadership confidence that the project is under control from day one.

## 2. Artifacts

_Approved, templatized artifacts ensure documentation is professional and consistent._

1. Slack
2. Service Contract Record (Salesforce)
3. Project Budget (Harvest)
4. Project Documentation Folder (Google Drive)
   - Project Charter (March 2026)
   - Governance Map
   - RACI Matrix
   - Capacity & Burndown Tracker
   - Kickoff Deck (March 2026)
5. Project Management Folder (ClickUp)
6. NotebookLM

## 3. Gate

_Gate tests ensure process and documentation are trustworthy._

### 3.a. Inputs
- Signed Statement of Work (SOW)
- Active Service Contract Record
- Primary Customer stakeholders and roles

### 3.b. Gate Tests

| Artifact | Tool | Pass Criteria (Gate Bar) | Evidence Location |
|----------|------|--------------------------|-------------------|
| Slack | Slack | Channels exist; internal + Customer clearly labeled; ClickUp Overview link pinned | Main project channel link on ClickUp Project Overview |
| Service Contract Record | Salesforce | Created from approved template; record active; commercials captured; two root links only: Project Management Folder + Project Documentation Folder | Service Contract link on ClickUp Project Overview |
| Project Budget | Harvest | Created from approved template; budget structure aligned to commercials; roles/rates configured; ready for daily time entry + forecasting | Harvest project link on ClickUp Project Overview |
| Project Documentation Folder | Google Drive | Created from approved template; POLP verified; required sub-items exist and are accessible | Main project folder link on ClickUp Project Overview |
| → Project Charter (March 2026) | Google Docs | Created from approved template; goals + in-scope service-contract intake model documented; governance + decision logging summarized; link discipline stated | Google Doc link on ClickUp Project Overview |
| → RACI Matrix | Google Sheets | Created from approved template; Cirrius pod + Customer roles defined; covers core delivery controls | Google Sheet link on ClickUp Project Overview |
| → Governance Map | Lucid | Created from approved template; cadence + escalation documented; decision logging path referenced | Lucid chart link on ClickUp Project Overview |
| → Capacity & Burndown Tracker | Google Sheets | Created from approved template; weekly hours/person baseline populated; hours bank reflected; forecast field present (G/Y/R); ready for weekly updates | Google Sheet link on ClickUp Project Overview |
| → Kickoff Deck (March 2026) | Google Slides | Created from approved template; ready to deliver: objectives, working agreements, systems of record, governance/cadence | Google Slides link on ClickUp Project Overview |
| Project Management Folder | ClickUp | Created from approved template; Overview complete; Project Links complete; required lists/forms exist and are usable | Main project folder link on ClickUp Project Overview |
| NotebookLM | NotebookLM | Project created; seeded with core sources + root links; clearly labeled | NotebookLM link on ClickUp Project Overview |

### 3.c. Outputs
- All Pass: All tests must pass to trigger the next (Discovery) PD phase
- Any Fail: Stop, fix, and escalate if blocked > 48 hours

## 4. Enforcement

### 4.a. Actions

#### 4.a.i Gate Enforcement
- Halt progression to the next PD phase until every test passes
- Escalate if blocked > 48 hours

#### 4.a.ii Ongoing Phase Enforcement
Follow **Appendix B: Ongoing Enforcement**.

### 4.b. Meetings

#### Internal Meetings

| Meeting | Purpose | Cadence | Attendees |
|---------|---------|---------|-----------|
| Sales → Pod Handoff | Transfer context and expectations from Sales to delivery Pod; confirm commercials, initial requests, risks, and Customer stakeholders. | One-time (pre‑kickoff) | Sales Lead, EM, SA (pod leadership) |
| Pod Project Kickoff | Align the Pod on delivery approach, roles, controls (Project Links, RAIDD, change control), and first increment plan before Customer kickoff. | One-time (pre‑kickoff) | EM, SA, delivery team members as assigned |
| Daily Pod Standup | Review ClickUp work-in-flight, blockers, dependencies, and decisions needed; enforce daily hygiene and control visibility. | Daily (15 min) | Pod (EM, SA, delivery team members as assigned) |

#### Customer Meetings

| Meeting | Purpose | Cadence | Attendees |
|---------|---------|---------|-----------|
| Customer Project Kickoff | Align Customer stakeholders on objectives, commercials (hours bank), systems of record, governance/cadence, and request intake → ClickUp workflow. | One-time (pre‑kickoff) | Customer Sponsor/PO, Customer SMEs (as needed), EM, SA |
| Weekly Touchpoint | Review progress in ClickUp, confirm priorities for the next increment, review RAIDD, confirm capacity forecast (G/Y/R), and drive decisions/next steps. | Weekly (30–60 min) | Customer PO, key Customer SMEs (as needed), EM, SA |
| Monthly SteerCo | Review KPIs/outcomes, burn vs hours bank, major risks/issues, change requests/decisions, and escalation items. | Monthly (30–60 min, as needed) | Customer Sponsor/execs, Customer PO, EM, SA (Delivery Director as needed) |

Follow **Appendix C: Meeting Standards**.

### 4.c. Gotchas & Fixes

| Gotcha | Why it blocks the gate | Fix (EM actions) |
|--------|------------------------|------------------|
| Slack channels not labeled or missing | Teams can't find or use the right channel; project comms are fragmented or lost | Review Slack workspace; create and properly label channels; pin ClickUp Project Overview link |
| Service Contract record incomplete or missing required links | Commercials, scope, or contacts unclear; project folder/doc links not discoverable | Update record using approved template; add Project Management & Documentation Folder links |
| Project Budget not aligned to commercials or missing roles/rates | Budget cannot be tracked or forecasted; time entry and reporting blocked | Update Harvest project to match commercials; configure roles/rates; verify template use |
| Project Documentation Folder not POLP-verified or missing sub-items | Access issues; required docs not present; audit trail incomplete | Review Google Drive permissions; confirm all required subfolders/files exist |
| Project Charter missing intake model or governance summary | Intake process unclear; decision logging path not established | Update Charter doc to capture intake model, governance, and decision logging summary |
| RACI Matrix missing roles or not aligned to controls | Responsibility confusion; core delivery controls not enforceable | Update RACI to include all Cirrius pod & Customer roles; ensure coverage of delivery controls |
| Governance Map missing cadence or escalation path | Escalations and decisions can't be made efficiently; meetings lack structure | Update map to include cadence, escalation, and decision path references |
| Capacity & Burndown Tracker missing forecast or hours baseline | Can't track or forecast team capacity; resourcing issues go unseen | Populate weekly hours/person; ensure forecast (G/Y/R) and hours bank fields are present |
| Kickoff Deck not ready or missing objectives, governance, or systems of record | Kickoff can't align team; project controls not reinforced | Update deck to include all required sections; verify with template |
| Project Management Folder incomplete or missing lists/forms | Project controls can't be executed or evidenced; key links/forms not available | Update ClickUp folder; ensure all lists/forms/templates present and usable |
| NotebookLM not seeded with sources or not labeled | Knowledge management is fragmented; reference material not accessible | Seed NotebookLM with core sources and root links; verify labeling and access |
