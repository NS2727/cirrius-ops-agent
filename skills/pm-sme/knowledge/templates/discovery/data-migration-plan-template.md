# Data Migration Plan Template

**ClickUp Page ID:** 8cqa3a2-188817  
**Parent:** Discovery Templates (8cqa3a2-129397)

---

# [Customer] - [Project] – Data Migration Plan

## 1. Purpose & Systems of Record

**1.1 Purpose**  
Describe how this plan will move data from legacy systems into the target Salesforce org(s), including **field mappings, transformation & cleansing rules, migration sequence, validation, and rollback.** State explicitly that **Customer sign-off on this plan is required before any production data is moved.**

**1.2 Systems of Record & Related Artifacts**
- **Signed SOW / Project Line Items** – scope anchor for data migration line item.
- **Business Value Assessment (BVA)** – where retention/availability expectations come from.
- **Current State Assessment (CSA)** – source systems, interfaces, key pain points.
- **BRD** – which business requirements depend on migrated data.
- **SDD** – target object/field design & security model this plan depends on.
- **ClickUp** – migration epics/stories, RAIDD, decisions, cutover tasks.
- **Google Sheets** – detailed mapping & rule catalog (referenced from this plan).

---

## 2. Scope, Assumptions, and Constraints

**2.1 In-Scope Systems & Data Domains**
- Legacy source systems (name each CRM/DB/app).
- Target Salesforce org(s) and any downstream systems that consume migrated data.

**2.2 In-Scope vs Out-of-Scope Data**
- Objects/entities in scope (Accounts, Contacts, Cases, Opportunities, etc.).
- History/activities/attachments in or out of scope, with rationale.
- Time horizon (e.g., "last 3 years of Cases").

**2.3 Assumptions & Constraints**
- Environment strategy (sandboxes, partial/full copies).
- Data freezes / blackout windows.
- Third-party participation (Customer, Workato, other vendors).

---

## 3. Roles & Governance (RACI)

- **Responsible:** Data Migration Lead, Tech Lead(s).
- **Accountable:** Cirrius Engagement Manager.
- **Consulted:** Customer data owners/SMEs, Security, Compliance.
- **Informed:** SteerCo, Project Team, affected delivery pods.

_(Optional: small RACI table.)_

---

## 4. Source-to-Target Field Mapping

**4.1 Mapping Approach**
- One central **Google Sheet** (e.g., `[Customer] – Data Migration Mapping – v0.1`).
- Objects grouped by domain (Accounts/Contacts, Cases, Activities, etc.).
- Every target field is either mapped from a source field, derived, defaulted, or intentionally left blank.

**4.2 Mapping Workbook Structure**

Main columns:
- `Source System`
- `Source Object / Table`
- `Source Field`
- `Data Type`
- `Target Org`
- `Target Object`
- `Target Field`
- `Transform Rule ID` (links to Section 5)
- `Default / Derivation`
- `Required?`
- `Notes / Open Questions`

_In the doc, show a 3–5 row sample table and then link to the live Sheet._

---

## 5. Transformation & Data Cleansing Rules

**5.1 Rule Catalog**  
Define a catalog of rules with IDs (managed in a Sheet, but summarized here):

- `RULE-001 – Trim whitespace, normalize casing for Names`
- `RULE-010 – Standardize Country & State using ISO codes`
- `RULE-020 – Dedupe Accounts by [criteria]`
- `RULE-030 – Map legacy status codes to new picklist values`

**5.2 Cleansing Approach**
- What cleansed **in source** vs **in staging** vs **on load**.
- Thresholds (e.g., when to drop, when to send to an exception queue).
- Responsibilities: who fixes bad data (Customer vs Cirrius).

**5.3 Exception Handling**
- How unmapped or invalid records are captured (error files, exception queues).
- How/when they're reviewed and remediated.

---

## 6. Migration Strategy & Sequence

**6.1 Environments & Passes**
- Dev / QA sandbox loads for early validation.
- UAT environment loads.
- Production dress rehearsal (optional) and final cutover.

**6.2 Wave Plan**

| Wave | Environment | Scope (Objects / Data Sets) | Type (Prototype / Test / Full) | Approx. Date | Notes |
|------|-------------|----------------------------|-------------------------------|--------------|-------|
| 1 | Sandbox | Accounts, subset of Contacts | Prototype | | |
| 2 | UAT | Accounts, Contacts, Cases (subset) | Test | | |
| 3 | Prod | Full scope per SOW | Cutover | | |

**6.3 Cutover Strategy**
- Freeze windows, dual-entry periods (if any), and communication points.
- Who issues Go/No-Go at each step.

---

## 7. Validation & Reconciliation

Explain **how you'll prove the data is correct**:
- Record counts by object (source vs target).
- Control totals (e.g., revenue sums, case counts) where applicable.
- Spot-check samples with business SMEs.
- Link to **UAT test cases** that explicitly verify migrated data.

| Check Type | Scope | Owner | Tool | Pass Criteria |
|------------|-------|-------|------|--------------|
| Row count reconciliation | Accounts | Data Migration Lead | SQL/Reports | ±1% variance max |

---

## 8. Rollback & Contingency Plan

Spell out **what happens if a migration goes wrong**:
- Pre-migration backups / export strategy.
- Conditions that trigger rollback (e.g., >X% load failures, critical data quality issues).
- Exact technical steps to roll back (per environment).
- Communication plan if rollback is invoked.

---

## 9. Risks, Dependencies, and RAIDD Linkage

Summarize top migration risks and dependencies, then point back to ClickUp:
- Data quality risk per source.
- Environment readiness and refresh timing.
- Third-party/interface coordination.

> All detailed risks, assumptions, issues, dependencies, and decisions related to data migration are tracked in ClickUp RAIDD view: `[link]`.

---

## 10. Acceptance & Sign-Off

> By signing below, [Customer Name] confirms acceptance of this Data Migration Plan, including the defined source-to-target mappings, transformation and cleansing rules, migration sequence, validation approach, and rollback plan, as the basis for all non-production and production data movement. **No production data will be migrated until this plan is approved.**

**[Customer Name] Data Owner / PM** — Signature / Date  
**[Customer Name] Executive Sponsor** — Signature / Date  
**Cirrius Engagement Manager** — Signature / Date  
**Cirrius Technical / Data Migration Lead** — Signature / Date
