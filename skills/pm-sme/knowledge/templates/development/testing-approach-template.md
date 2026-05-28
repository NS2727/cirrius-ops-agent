# Testing Approach Template

**ClickUp Page ID:** 8cqa3a2-169737  
**Parent:** Development Templates (8cqa3a2-129417)

---

# [Project] – Testing Approach

## 1. Purpose & Objectives
- Confirm how Cirrius and [Customer] will validate that the solution works as designed.
- Align on who is responsible for which testing activities.
- Define clear criteria to move from **build → UAT → go-live**.

## 2. Scope of Testing

**In scope:**
- [Key business processes / user journeys]
- [Core objects / features]
- [Integrations / reports]

**Out of scope (for this phase):**
- [Items explicitly excluded or deferred]

## 3. How Testing Will Work

**Testing levels**
- **Internal QA (Cirrius):** Unit, configuration, and system testing before UAT.
- **UAT (Customer):** Business users validate that the solution meets approved Solution Design.

**Tools & tracking**
- **Testing Workbook (Google Sheet):** Contains test scenarios, steps, and results.
- **ClickUp UAT List:** Tracks defects and enhancements.
- **RAIDD Log:** Captures testing-related Risks, Issues, and Decisions.

**Key roles**
- **Cirrius:** Engagement Manager, Solution Architect / Pod Lead, Consultant(s).
- **Customer:** UAT Lead, UAT Testers / SMEs, Executive Sponsor (for sign-off).

## 4. Environments & Test Data

| Environment | Purpose | Notes |
|-------------|---------|-------|
| Dev / QA | Internal QA | [Refresh cadence, data strategy] |
| UAT | Customer UAT | [Data set, masking, who can access] |
| Prod | Go-live only | No testing except agreed smoke tests |

## 5. Defects & Changes

- Log all UAT findings in **ClickUp** with severity and business impact.
- Review and triage defects on an agreed cadence: [e.g., 2x per week].
- Material scope changes follow the **Change Request** process and are recorded in the RAIDD log.

## 6. Acceptance & Sign-Off

- **UAT entry criteria:** e.g., core stories built, internal QA complete, UAT data ready.
- **UAT exit criteria:** e.g., no open Sev 1 defects without an agreed plan/waiver.
- **Approval:** [Named Customer Sponsor] confirms readiness to deploy based on the above.

## 7. Approvals

| Name | Role | Date | Team |
|------|------|------|------|
| | | | |
| | | | |
| | | | |
| | | | |

---

> A customer-specific PDF copy of this doc once approved should live in the **Project Documentation Folder** in Google Drive, linked from the **Project Links** in the Overview of the ClickUp Project Management Folder.
