# Governance Map Template

**ClickUp Page ID:** 8cqa3a2-144597  
**Parent:** Pre-Kickoff Templates (8cqa3a2-129377)

## Template

Lucid Chart: https://lucid.app/lucidchart/44223fcf-5e51-45a5-afb9-5bdbf97b0675/edit?viewport_loc=-8834%2C-3280%2C12126%2C8793%2C0_0&invitationId=inv_7f48fdba-b1fe-4108-b4ae-f6a7e90677fc

## Instructions (SOP)

> **Scope**: These steps update the Lucid Governance Map template for a specific Customer + engagement. This is a **diagram**, not a spreadsheet — there are **no formulas**. "Relationships" in this artifact are the **connectors/arrows** between shapes and the **cross-references** to systems of record (Salesforce, ClickUp, Drive, etc.).

---

## 1) Before you edit (do this first)

1. **Duplicate the Lucid template** (File → Duplicate) and rename the file: **`Customer – Project – Governance Map`**
2. Confirm the engagement model: this template assumes **Service Contract delivery** (scope comes from **Customer Requests** accepted/queued in **ClickUp**, not from SOW).
3. Open the **ClickUp Project Folder → Overview** and verify **Project Links** exists (this is the single evidence location referenced throughout).

---

## 2) Template structure (what you are editing)

The template is a **single-page, landscape diagram** with:
- **Frame 1**: Systems of Record (Rules)
- **Frame 2**: Cadence & Ceremonies
- **Frame 3**: Decision Checkpoints (Pause Gates) — 7-gate ladder
- **Frame 4**: Decision Logging Path (ClickUp)
- **Frame 5**: Escalation Pathway
- Optional thin footer strip: Who decides what (micro-summary)

**Do not change connectors/arrows** unless you are intentionally changing process flow.

---

## 3) Global replacements (update the placeholders once)

1. Update title text blocks wherever they appear:
   - Replace **`[Customer]`** with the Customer's legal/operating name.
   - Replace **`[Project]`** with the engagement name used in ClickUp/Salesforce.
2. Standardize the naming to match Cirrius conventions:
   - Use **Customer(s)** (never "Client(s)").
   - Use **decision checkpoint (pause gate)** language.
   - Use **Project Management Folder** = ClickUp Project Folder.
   - Use **Project Documentation Folder** = Google Drive folder.

---

## 4) Frame-by-frame update steps

### Frame 1 — Systems of Record (Rules)
1. **Salesforce line**: ensure it reads **Service Contract Record**.
2. **Root links rule** (must remain true): confirm the diagram says the Service Contract Record contains **two root links only**:
   - **Project Management Folder (ClickUp)**
   - **Project Documentation Folder (Google Drive)**
3. **ClickUp/Drive/Slack/Harvest/NotebookLM**: update only if your engagement deviates.
4. In the callout box: verify it matches your operating standard — evidence is discoverable via **Project Links on the ClickUp Project Overview**.

### Frame 2 — Cadence & Ceremonies
1. Update **meeting names and timeboxes** to match the actual plan:
   - Daily Pod Standup (time + days)
   - Weekly Internal Prep (if used)
   - Weekly Touchpoint (time + day)
   - Monthly SteerCo (time + cadence)
2. Add **calendar specificity** in-line (example: "Weekly Touchpoint (Tues 11:00–11:45 ET)").
3. If your Customer uses different governance terms (e.g., "Executive Steering"), update the label but keep the function.

### Frame 3 — Decision Checkpoints (Pause Gates)
1. For each of the **7 gate boxes**, update the **Owners** line to the real named roles for this engagement (EM, SA, Customer PO/Sponsor, Customer SMEs).
2. Keep the **gate sequence** intact unless the Delivery Director explicitly approves a deviation.
3. Update the **Evidence** lines to match your actual controls/links. Recommended format: "Evidence: [Artifact/Control] (linked in ClickUp Project Links)"
4. Minimum evidence expectations per gate (do not remove; adjust names only):
   - Pre-Kickoff: Project Links complete; RACI Matrix; Capacity & Burndown Tracker baseline
   - Backlog Ready: prioritized stories + acceptance criteria; RAIDD current
   - Design Ready: design decisions logged in RAIDD; build-ready stories; Change Request logged for expectation changes
   - Internal QA Exit: DoD evidence; Environment Change Log current
   - UAT Exit: UAT subtasks passed + Evidence Pack; issues logged in RAIDD
   - Go/No-Go: Runbook + Cutover + Go/No-Go checklist; RAIDD decision recorded
   - Hypercare Exit: exit criteria met; post-release readout delivered; residual work converted to backlog/CR
5. Update the "Stop-the-line" callout only if your escalation SLA differs (default: **blocked > 48 hours**).

### Frame 4 — Decision Logging Path (ClickUp)
1. Confirm the diagram's flow matches how you will actually operate: Discussion → Decision captured via **RAIDD Log Intake** → routes to Decisions view → linked to Stories/CRs/Runbook → communicated via Slack/email with link to ClickUp record.
2. Replace any ambiguous wording with your exact form/list names: "RAIDD Log Intake" (form), "RAIDD Log" (list), "Decisions view" (view name).
3. Ensure the callout remains explicit: **"If it isn't in ClickUp, it didn't happen."**

### Frame 5 — Escalation Pathway
1. Update escalation roles if titles differ, but keep the chain: **Pod Leadership (EM + SA) → Delivery Director → COO**
2. Review trigger bullets (keep realistic to the engagement):
   - Blocked >48 hours
   - Decision overdue
   - Capacity forecast Yellow/Red
   - Scope/timeline expectation conflict
   - Material schedule/budget risk
3. Ensure the timing rule remains: **Yellow/Red or over-commitment → RAIDD Decision within 24 hours**.

### Footer strip — Who decides what
1. Replace "Customer PO/Sponsor" with the Customer's actual roles if needed.
2. Confirm responsibilities remain aligned:
   - Customer owns priorities/acceptance/expectation changes
   - EM owns governance/controls/reporting/decision hygiene/capacity discipline
   - SA owns technical direction/quality/readiness
   - Customer SMEs own UAT execution + evidence

---

## 5) Required project-specific values to insert (checklist)

Populate these in a small text box near the title block:
- Customer name
- Project name
- EM name
- SA name
- Customer PO/Sponsor name
- Weekly Touchpoint day/time
- SteerCo cadence (if used)
- Time zone

---

## 6) Link discipline (how this diagram "functions" operationally)

1. Treat this governance map as a **routing artifact**. It "works" only if the linked system of record is correct.
2. Validate the **two Service Contract root links** are correct and clickable: Project Management Folder (ClickUp) and Project Documentation Folder (Google Drive).
3. Validate **Project Links on ClickUp Overview** contains (at minimum):
   - Slack channel
   - Service Contract Record
   - Harvest Project Budget
   - Drive Project Documentation Folder
   - RACI Matrix
   - Governance Map (this Lucid link)
   - Capacity & Burndown Tracker
   - RAIDD Log + RAIDD Log Intake
   - Change Requests list + form
   - Environment Change Log list + intake (if used)

---

## 7) Final QA + export steps

1. Run a "60-second navigation test": can a Customer stakeholder find **Project Links** in ClickUp and open the top 5 artifacts in under 60 seconds?
2. Confirm no text is clipped.
3. Export for distribution:
   - Export PDF
   - Store in the **Project Documentation Folder**
   - Link the PDF (and Lucid source link) in **ClickUp Project Links**
