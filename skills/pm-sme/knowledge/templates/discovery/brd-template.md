# Business Requirements Document (BRD) Template

**ClickUp Page ID:** 8cqa3a2-188737  
**Parent:** Discovery Templates (8cqa3a2-129397)

---

# [Customer] - [Project] – Business Requirements Document (BRD)

## 1. Purpose & Systems of Record

**1.1 Purpose**  
Document and agree the **business requirements** for [Customer Name]'s Salesforce program across all stakeholder groups (e.g., marketing, call center, sales ops), forming the baseline for subsequent Solution Design and build. This BRD is a **gated, sign-off artifact**; Solution Design (SDD) does **not** begin until this document is approved.

**1.2 Systems of Record (Traceability Spot #1)**
- **Signed SOW / Project Line Items** – Source of funded scope and phases; see **SOW: [Engagement Name] – Statement of Work** (Project Line Item column).
- **Business Value Assessment (BVA)** – Source of **Executive Priority, Strategic Goal, and Operational Objective** definitions and IDs.
- **ClickUp** – Discovery sessions, requirement/backlog items, RAIDD, Decision log, and the Discovery/Requirements gate task.
- **Google Drive / ClickUp Docs** – This BRD and supporting discovery/readout materials.
- **Salesforce** – Implemented solution once requirements are designed and built.

---

## 2. Engagement Context & Scope

- **Engagement / Project Name:**
- **Objectives (from SOW / charter):**
- **In-scope business areas:** (e.g., Marketing, Call Center, Sales Ops, Finance)
- **Out of scope (for this phase / increment):**
- **Related artifacts:**
  - Discovery Readout: [link]
  - SOW / Service Contract: [link]
  - Governance Map: [link]

---

## 3. Stakeholders & Governance

- **Stakeholder groups represented in this BRD:** (Marketing, Call Center, Sales Ops, etc.)
- **Key stakeholders and roles:** (Business owner, process owner, SMEs)
- **How requirements were gathered:** (interviews, workshops, ride-alongs, existing docs)
- _Optional:_ embedded ClickUp view listing discovery sessions or stakeholders.

---

## 4. Business Objectives & Success Metrics (Traceability Spot #3 – BVA Fields)

Tie BRD objectives directly back to the BVA.

**Table 4-A – Objectives & BVA Linkage**

| Obj ID | Executive Priority (BVA) | Strategic Goal (BVA) | Operational Objective ID (BVA) | Operational Objective (BVA) | BRD Objective Summary | Primary Stakeholders | KPI / Success Measure | Target |
|--------|--------------------------|----------------------|-------------------------------|----------------------------|----------------------|---------------------|----------------------|--------|
| OBJ-1 | [Exec Priority from BVA] | [Strategic Goal from BVA] | [A1] | [Operational Objective text] | [Short BRD objective wording] | Marketing, Sales Ops | [KPI] | [Target] |

Add one row per objective you're carrying into the BRD.

---

## 5. Traceability to SOW & BVA (Traceability Spot #2 – Overview)

### 5.1 SOW Project Line Items → BRD Coverage

**Table 5-A – SOW → BRD Mapping**

| Project Line Item (SOW) | Phase (SOW) | Included in This BRD? | Primary BRD Section(s) | Notes |
|-------------------------|-------------|----------------------|------------------------|-------|
| [e.g., Account Structure Configuration] | Phase One | ✔ | 7.1 Marketing – BR-M-001–BR-M-00X | Covers account/contact model, brand separation, address-based ID |
| [e.g., Security, Visibility, and Sharing] | Phase One | ✔ | 7.2 Call Center, 7.3 Sales Ops; SDD §8 Security & Access | Shared lineage with Security & Access Design in SDD |
| [e.g., Reports/Dashboards Enablement] | Phase One | ✔ | 7.4 Analytics & Reporting – BR-R-001–BR-R-00X | KPIs & success metrics from BVA |

### 5.2 BVA Objectives → BRD Requirements

**Table 5-B – BVA → BRD Mapping**

| Executive Priority (BVA) | Strategic Goal (BVA) | Operational Objective ID (BVA) | Operational Objective (BVA) | Related BRD Objective(s) | Related Requirement IDs |
|--------------------------|----------------------|-------------------------------|----------------------------|--------------------------|------------------------|
| [e.g., Enterprise Platform Consolidation & Operational Control] | [Unify 8 CRMs into a single Salesforce platform with full brand separation] | A1 | Configure account/contact structures supporting address-based identification and brand ownership | OBJ-1 | BR-M-001, BR-M-002 |

This section gives execs a one-page view from **SOW row → BRD sections → BVA line**.

---

## 6. Requirements Overview & ClickUp Mapping

- **Summary of requirement volume:** (e.g., 75 requirements across 4 domains)
- **How requirements map to ClickUp items:** (e.g., each BRD requirement has a matching ClickUp requirement/story ID in a `Business Requirements` list).
- **Embedded views:** [Embed] `All Business Requirements` list/view from ClickUp here using `/`.

---

## 7. Detailed Business Requirements by Domain
_(Traceability Spot #3 – Row-Level SOW/BVA Fields)_

Use one sub-section per stakeholder group / domain (Marketing, Call Center, Sales Ops, etc.). Each requirement row carries its SOW/BVA lineage.

### 7.1 [Domain Name – e.g., Marketing]

**Table 7-A – Business Requirements (Marketing)**

| BR-ID | Requirement Statement | Priority (MoSCoW) | Source (Session / SME) | Acceptance Criteria (Business) | Project Line Item(s) (SOW) | Executive Priority (BVA) | Strategic Goal (BVA) | Operational Objective ID(s) (BVA) |
|-------|-----------------------|--------------------|------------------------|-------------------------------|---------------------------|--------------------------|----------------------|----------------------------------|
| BR-M-001 | Marketing needs to segment leads by source and campaign to run targeted nurture journeys. | Must | MKT-WS-1 | Able to create dynamic segments by source & campaign with no IT support. | [e.g., Lead Process Automation] | [Exec Priority from BVA] | [Strategic Goal from BVA] | [A1] |

_You can replace this table with, or supplement it by, an embedded ClickUp list view filtered to this domain, as long as those fields exist as columns in ClickUp._

### 7.2 [Domain Name – e.g., Call Center]

_(Same table structure as 7.1.)_

### 7.3 [Domain Name – e.g., Sales Ops]

_(Same table structure. Add additional domain subsections as needed.)_

---

## 8. Assumptions & Constraints

- **Assumptions:**
  - [List key business/technical assumptions]
- **Constraints:**
  - [Regulatory, time, budget, system constraints]

_Consider linking to RAIDD items in ClickUp where assumptions or constraints are already tracked._

---

## 9. Non-Functional Requirements

Capture performance, availability, scalability, supportability, and compliance expectations that materially affect design.

- Performance & throughput requirements
- Availability/DR expectations
- Data retention & compliance
- Support & admin model

---

## 10. RAIDD & Key Decisions Summary

- **Top risks/assumptions/issues/dependencies** affecting scope of this BRD.
- **Key decisions made during requirements** (with links to ClickUp decision/RAIDD items).
- [Embed] `RAIDD – Requirements Phase` view from ClickUp.

---

## 11. Acceptance & Sign-Off

> By signing below, [Customer Name] confirms acceptance of this Business Requirements Document (BRD), including the mapping to the funded **Project Line Items** in the signed SOW and the **Executive Priorities, Strategic Goals, and Operational Objectives** defined in the Business Value Assessment (BVA), as the basis for subsequent Solution Design and build.

**Customer ([Customer Name])**  
Name: ________________________________  
Title: _________________________________  
Date: _________________________________  
Signature: ____________________________

**Cirrius Solutions**  
Name: ________________________________  
Title: _________________________________  
Date: _________________________________  
Signature: ____________________________
