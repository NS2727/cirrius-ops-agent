# PM SME - Course Appendix B: Ongoing Enforcement

## Purpose

Make delivery predictable by enforcing system-of-record discipline, decision hygiene, and daily visibility.

---

## Non‑negotiables (EM-owned)

### System of Record Discipline

- **ClickUp** is the delivery execution record of truth for: Stories, owners/dates, statuses, RAIDD, Decisions, Change Requests, Environment Change Log links.
- **Google Drive** is the artifact storage record of truth (docs, decks, recordings, evidence).
- **Internal Communication Channel (Slack)** is for real-time comms only; outcomes must be logged in ClickUp where required.
- **NotebookLM** is an accelerator only (not a system of record).
- **Salesforce Service Contract Record** is the engagement anchor record (internal) with **two root links only**: Project Management Folder (ClickUp) and Project Documentation Folder (Drive).

### Testing/UAT Discipline

All Stories must have at least one **Test Script per End User scenario**, and each Test Script must be stored in the **Testing Workbook (Google Sheet)**. Each Story must include a link to its corresponding Test Script(s) in the Testing Workbook (Google Sheet).

EMs are accountable for verifying that every Story has the correct Testing Workbook (Google Sheet) linkage as part of ongoing enforcement, not just at phase gates.

Testing sign-off and UAT coverage require that all Stories demonstrate this linkage and coverage; this standard is enforced continuously.

### Daily Controls

- ClickUp hygiene updated **daily** (statuses, owners, due dates, comments reflect reality).
- Time entries logged **daily** via ClickUp ↔ Harvest integration.
- EM reviews **RAIDD daily** (Risks/Issues/Dependencies/Decisions views).

### Decision Hygiene

- Decisions are captured via **RAIDD Log Intake** (what, who, when, why).
- Decision checkpoints (pause gates) end with an explicit Go/No‑Go outcome and next steps.

### Change Control

- Customer-requested scope/timeline/budget expectation changes are logged as **Change Requests** (formal approval workflow).
- Environment/org changes (config/dev/fixes) are logged in the **Environment Change Log (Org Change Log)** (may be labeled "Change Log").
- No untracked work and no untracked changes.

### Capacity Discipline (Service Contract Hours Bank)

- Maintain a weekly hours/person plan + burn forecast (Green/Yellow/Red).
- Update the Capacity Burndown **weekly**; reconcile plan vs actual (Harvest).
- If Yellow/Red or over-commitment: log a RAIDD **Decision within 24 hours** and submit a Change Request if Customer expectations must change.
- Ensure the Capacity Burndown link stays in ClickUp **Project Links**.

### POLP Access Discipline

- Share artifacts and project workspaces using Principle of Least Privilege (POLP).
- Validate access with at least one Customer stakeholder and one internal stakeholder.
