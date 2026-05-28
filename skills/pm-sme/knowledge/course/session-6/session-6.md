# PM SME - Course Session 6: Deployment

## Controlled Cutover, Explicit Go/No-Go, and Evidence-Backed Production Validation

_Simple is scalable | Documentation drives delivery | Consistency creates trust_

---

## 1. Phase: Deployment

Deployment is the phase covering the controlled move from release-ready scope into the production environment, including the final **Go / No-Go decision**, execution of the deployment runbook, production validation, and immediate stabilization actions needed before the engagement moves into **Post-Deployment**.

**Why this matters:** A sloppy deployment can erase the trust built through Discovery, Design, Development, and UAT in a single evening.

- If the Customer's approval to deploy is informal or unclear, accountability breaks the moment something goes sideways.
- If the runbook is weak or incomplete, the team starts improvising in production.
- If production validation is not documented with evidence, the team cannot credibly prove that the released scope works as approved.
- If issues found during cutover are not governed visibly through RAIDD and linked records, the engagement loses control precisely when risk is highest.

This session hard-wires these EM behaviors:

1. **No deployment without explicit approval** — The team does not move release scope into production on a verbal "sounds good." There is an explicit, Customer-approved **Go / No-Go decision** and a discoverable evidence trail.
2. **No production change without a runbook** — The deployment is executed from a final, approved **Deployment Runbook** / cutover plan that defines steps, order, owners, timing, validation checks, and rollback path.
3. **No deployment is "done" without validation evidence** — Cirrius does not treat technical completion as business completion. A deployment is only complete when both Cirrius and the Customer validate the released scope and the evidence is stored and linked.
4. **No production issue stays informal** — If a deployment blocker, validation failure, or production defect appears, it is captured in the appropriate system of record immediately — not parked in Slack, memory, or side-texting.

**Systems-of-record this phase leans on:**
- **ClickUp:** release scope, RAIDD Log, Change Log, linked Stories, decision trail, deployment-related statuses/records.
- **Google Drive:** final Deployment Runbook, deployment evidence, Gearset validation/deployment documents, Go / No-Go approval artifact, release support documentation.

---

## 2. Artifacts

_Artifacts are how we prove the deployment was approved, executed in control, and validated in production — if it isn't discoverable from Project Links, it isn't real._

Session 6 assumes the **Session 5 UAT and release-readiness gate** has already passed. The deployment phase consumes that output and converts it into a production event with a defensible evidence trail.

### 2.a. Project Management Folder (ClickUp)

1. **Release Scope / Stories Ready for Deployment (ClickUp Records)**
   - The exact set of Stories / records approved to move into production for this release.
   - Each Story is already UAT-complete, linked to relevant test evidence, and clearly in-scope for this deployment window.
   - **Traceability:** Contract → Requirement / Request → Story → Test Script(s) → UAT evidence → deployment decision.

2. **RAIDD Log – Deployment Decisions / Risks / Issues / Dependencies (ClickUp Records)**
   - The governance trail for deployment-specific risks, blockers, approvals, deferrals, rollback decisions, and immediate post-deploy issues.
   - The final **Go / No-Go decision** is represented clearly in the RAIDD Log, with owner, date, rationale, and links to the relevant release artifacts.
   - Any issue discovered during cutover or validation is logged immediately and linked back to affected Stories.
   - **Traceability:** RAIDD Log → Story → deployment artifact(s) → contract scope.

3. **Change Log – Production Changes (ClickUp Records)**
   - Single source of truth for what was changed in the production environment, when, by whom, and why.
   - The Change Log is not optional during deployment. It is how Cirrius proves the actual production move matched the approved release scope.
   - **Traceability:** Change Log → Story → design / testing evidence → contract scope.

4. **Release / Deployment Status View Set (ClickUp Views)**
   - Curated ClickUp views that make release scope, linked risks/issues, and deployment status visible to the pod and leadership during the deployment event.
   - EM uses these views during readiness review, cutover execution, and immediate post-deploy validation to keep the whole event grounded in the workspace.

### 2.b. Project Documentation Folder (Google Drive)

1. **Deployment Runbook / Cutover Plan (Google Doc / Google Sheet)**
   - Final step-by-step deployment plan showing sequence, owners, times, validation checks, communications, and rollback path.
   - This is the operational spine of the deployment event.
   - At minimum it should show: deployment window, named owners, step order, dependencies / prerequisites, validation checkpoints, rollback trigger / path, and Customer communication points.

2. **Gearset Validation & Deployment Documents (Gearset exports / PDFs)**
   - Formal technical evidence of validation and deployment execution.
   - These artifacts show what was validated, what was deployed, whether the package succeeded, and what technical exceptions occurred.
   - Stored in Google Drive and linked back into ClickUp.

3. **Production Validation Evidence Pack (Google Drive files)**
   - Screenshots, testing notes, confirmation records, exports, or other evidence proving the deployed scope works in production as expected.
   - Includes both **Cirrius validation** and **Customer validation** where applicable.

4. **Go / No-Go Approval Artifact (Google Doc / PDF / DocuSign output)**
   - Formal Customer approval to proceed with deployment.
   - This is the gate artifact bridging Session 5 and Session 6. It must be stored in the Project Documentation Folder and linked from Project Links so the approval trail is discoverable and durable.

---

## 3. Gate

_The gate ensures the team is not merely eager to deploy, but actually ready to deploy in a controlled, defensible way._

### 3.a. Gate Inputs

- Session 5 gate passed (UAT complete and release-ready)
- Final release scope confirmed and clearly identified in ClickUp
- Customer **Go / No-Go approval** obtained
- Final Deployment Runbook / cutover plan completed and reviewed
- Deployment window confirmed
- Named Cirrius deployers and named Customer validators confirmed
- Rollback path defined
- RAIDD Log current, including any deployment-specific risks, dependencies, or conditions

### 3.b. Gate Tests

| Artifact | Tool | Pass criteria | Evidence location |
|----------|------|---------------|-------------------|
| Release Scope / Stories Ready for Deployment | ClickUp | Exact release scope is identifiable; all included Stories are deployment-ready, linked to evidence, and clearly distinguished from deferred scope. | ClickUp Project Management Folder views, discoverable from Project Links. |
| Go / No-Go Approval Artifact | Google Drive / DocuSign | Formal Customer approval exists for the planned release window and scope; decision authority is clear; approval is stored and linked. | Project Documentation Folder in Google Drive, linked from Project Links. |
| Deployment Runbook / Cutover Plan | Google Doc / Google Sheet | Runbook is final, step-by-step, owner-based, and includes validation and rollback path; no major deployment step depends on tribal knowledge. | Project Documentation Folder in Google Drive, linked from Project Links. |
| RAIDD Log | ClickUp | Deployment-specific risks/issues/decisions/dependencies are current, assigned, and linked to impacted Stories / artifacts; any conditions on the release are visible. | ClickUp `RAIDD Log` list and related views, discoverable from Project Links. |
| Change Log | ClickUp | Production-targeted changes for this release are prepared to be logged and traced; during execution, actual changes are recorded against the proper linked records. | ClickUp `Change Log` list, discoverable from Project Links. |
| Gearset Validation & Deployment Documents | Gearset / Google Drive | Validation artifacts exist for the deployment package and final deployment results are stored after execution. | Project Documentation Folder in Google Drive, linked from Project Links. |
| Production Validation Evidence Pack | Google Drive + ClickUp links | Internal and Customer validation checks are completed and evidenced; anything not validated is explicitly called out and governed. | Project Documentation Folder in Google Drive with links from ClickUp Stories / Project Links. |

### 3.c. Gate Outputs

- **All Pass:** Deployment is executed, validated, and evidenced; the engagement may move into **Session 7: Post-Deployment**.
- **Any Fail:** Stop, contain, and govern. If the issue occurs **before** deployment starts, do not deploy. If the issue occurs **during** deployment, execute the defined rollback / containment path, log the issue visibly, and escalate immediately when scope, schedule, Customer operations, or trust are materially at risk.

---

## 4. Enforcement

_Enforcement is how Deployment stays disciplined under pressure — especially when the clock, the Customer, or the pod wants to "just get it out."_

### 4.a. Definition of Done (DoD) for a Release Exiting Deployment (Ready for Post-Deployment)

A release is **"Done (Deployment)"** when **all** of the following are true:

1. **Explicit approval existed before cutover:** The Customer's Go / No-Go decision was formally captured and stored before production execution began.
2. **Runbook executed in control:** Deployment steps were executed from the approved runbook; any material deviation was logged and governed, not improvised quietly.
3. **Production changes are recorded:** The Change Log reflects what actually changed in production, by whom, when, and why.
4. **Technical validation passed:** Cirrius has confirmed the deployed solution is functioning as expected in production based on the planned validation checks.
5. **Customer validation occurred:** Named Customer validators have confirmed the released scope is accessible and behaving acceptably in production, or any exceptions are explicitly documented.
6. **Issues are visible and governed:** Any production issue, defect, dependency, or deferred item has been logged in RAIDD and/or the appropriate linked record, with owner and next action.
7. **Evidence trail is complete:** Runbook, approval artifact, Gearset deployment evidence, validation evidence, and linked ClickUp records are all discoverable from the systems of record.
8. **Support posture is clear:** The immediate post-deploy support window, named owners, and escalation path are explicitly communicated.

### 4.b. Actions (EM-Centric Enforcement)

- **Run a final cross-check before start time:** Confirm scope, approval, timing, deployers, validators, rollback path, and comms path before the first production step begins.
- **Use the workspace live during deployment:** The EM anchors the deployment event in ClickUp views and linked artifacts, not in memory or Slack fragments.
- **Log issues in real time:** If something breaks, stalls, or deviates, record it immediately in the proper place and relate it back to affected Stories / artifacts.
- **Hold the line on approval discipline:** If approval is unclear, stale, or conditional in a way not reflected in the evidence trail, the deployment does not start.
- **Treat production validation as part of the deployment, not an afterthought:** Internal confirmation alone is insufficient; the validation path for the Customer must already be defined and executed.
- **Close the loop with the Customer:** Send clear communications before deployment, at deployment start, at deployment completion, and when validation is complete / support window begins.

### 4.c. Meetings

#### Internal Meetings

| Meeting | Purpose | Cadence | Attendees | Outputs |
|---------|---------|---------|-----------|---------|
| Final Deployment Readiness Review | Confirm scope, approval, runbook, roles, timing, rollback, and open risks before production changes begin. | Once per release, before cutover | EM, SA, lead builder / deployer, key pod members, Delivery Director as needed | Final readiness confirmation; unresolved blockers surfaced in RAIDD; clear go / hold recommendation. |
| Deployment Command Center / Cutover Call | Execute the deployment runbook in a controlled way, track status live, and govern issues in real time. | During the deployment event | EM, deployer(s), SA, pod leads as needed | Live progress against the runbook; issues / decisions logged; start / completion timestamps captured; production status made visible. |
| Post-Deploy Internal Debrief | Confirm validation status, support posture, unresolved items, and what must carry into Post-Deployment. | Immediately after deployment or next business day | EM, SA, deployer(s), pod leads as needed | Agreed support plan; open items assigned; evidence trail checked for completeness. |

#### Customer Meetings

| Meeting | Purpose | Cadence | Attendees | Outputs |
|---------|---------|---------|-----------|---------|
| Customer Go / No-Go Meeting | Review the recommendation, release scope, risk posture, and deployment timing; secure explicit approval or hold. | Once per release, before cutover | Customer sponsor / PO / approver(s), EM, SA, Delivery Director as needed | Clear Go / No-Go decision; approval trail captured; any conditions documented visibly. |
| Deployment Window / Validation Call | Keep Customer stakeholders informed during the deployment event and coordinate production validation. | During deployment / immediately after as needed | Named Customer validators, EM, deployer / SA as needed | Customer informed of start / completion; validation activities confirmed; issues surfaced quickly. |
| Post-Deploy Status / Handoff Call | Confirm what was deployed, what was validated, what support window is active, and what remains open going into Post-Deployment. | Immediately after deployment or next business day | Customer PO / sponsor / validators, EM, SA | Shared understanding of deployment outcome; open support items and owners confirmed; transition into Post-Deployment clear. |

### 4.d. Gotchas & Fixes

| Gotcha | Why it blocks the gate | Fix (EM actions) |
|--------|------------------------|------------------|
| Go / No-Go is verbal only | If approval is challenged later, there is no durable evidence trail for who approved what and when. | Capture explicit approval in the formal artifact, store it in Drive, and link it from Project Links before deployment begins. |
| Runbook is too high-level or incomplete | The team starts improvising in production, which creates avoidable risk and inconsistent execution. | Force the runbook to be step-by-step, owner-based, timed, and validation-aware before start time. |
| Production steps happen outside the runbook | The record of truth diverges from what actually happened in production. | Pause, reconcile, and log the actual step / deviation immediately; do not allow shadow deployment work. |
| Customer validators are unavailable | Cirrius may finish technical deployment but still lack business confirmation that the release is usable. | Confirm named validators and timing before cutover; if validation cannot happen as required, do not pretend the release is fully complete. |
| Issues are discovered but handled informally | Slack or hallway problem-solving destroys traceability at the highest-risk moment of the project. | Log the issue in RAIDD and link it to impacted Stories / deployment artifacts before or while resolving it. |
| Rollback exists "in theory" only | If the release fails, the team loses time and trust trying to invent a response live. | Require rollback / containment steps in the runbook and review them during the readiness check. |
| Deployment is treated as complete without evidence | The team cannot prove what was deployed, what passed, or what was validated in production. | Store Gearset docs, validation evidence, and Customer confirmation in Drive and link them back into ClickUp before closing the phase. |
