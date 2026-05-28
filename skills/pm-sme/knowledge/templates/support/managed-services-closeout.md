# Managed Services Closeout

**ClickUp Page ID:** 8cqa3a2-133177  
**Parent:** Support Templates (8cqa3a2-129457)

## Template

Google Doc: https://docs.google.com/document/d/1n3L9A5ibXwSPNa8n1tECJIEpRzEUW3XJkSXkSOW3Gis/edit?tab=t.0

## Instructions (SOP)

### Purpose
Create a complete, auditable closeout record that delivers **commercial closure** (billing/invoicing/payment) and **delivery closure** (completed/accepted Requests, open items, known issues, handoff, and access/data actions) for a Managed Services SOW term through the **Closeout Effective Date**.

### When to Use
Use this SOP when a Managed Services SOW term is ending (expiration or termination) or when the customer requests formal closeout.

### Owners and Accountability
- **Engagement Manager (EM):** Primary owner; financial reconciliation; client signoff process; final doc assembly.
- **Solution Architect (SA):** Delivery evidence; release/deployment log; known issues; technical handoff content.
- **Senior Consultant (if assigned):** Prepares exports; validates intake/backlog statuses; drafts Appendices D/F/G.
- **Escalation Path:** Pod Leadership → Project Delivery Director → COO.

### Inputs / Systems of Record
- **ClickUp:** Request intake/backlog + exports
- **Google Drive:** Project folder, closeout doc, exports
- **Slack / Email:** Estimate approval + release approval + acceptance evidence links
- **Salesforce:** Engagement record notes + final closeout attachment pointer
- **Invoices/Payments:** Finance system / invoice PDFs

---

## Procedure (Do in this order)

### 1) Set closeout dates and scope boundaries (EM)
1. Confirm **Closeout Effective Date** (date through which Services are accepted/closed) and **Closeout Date** (signature date).
2. Confirm SOW Term dates and list any **approved Change Orders** in Section 1.

**Output:** Section 1 fully populated.

---

### 2) Populate Engagement Summary (EM + SA)
1. Fill Section 2 with sponsor/POC/EM/SA.
2. Add Salesforce instance link and list environments explicitly (Prod + named sandboxes).
3. Confirm the Engagement Model line reflects Managed Services: capacity-based Monthly Allocation, monthly fee billed in advance, request-driven intake, estimation/approval, and delivery.

---

### 3) Commercial Closeout (EM)

#### 3.1 Billing Summary
1. Pull invoice list and payment status for the SOW term through the Closeout Effective Date.
2. Complete Billing Summary lines:
   - Monthly Allocation, Standard Rate, Monthly Fee
   - **Unplanned Maintenance Rate**
   - Totals for Monthly Fees, Additional Hours, Expenses (if applicable), Payments, Credits/Write-Offs, Outstanding Balance

#### 3.1.1 Monthly Allocation Treatment (No Rollover)
Confirm the clause remains aligned to the SOW: unused hours do not roll over unless otherwise agreed in writing.

#### Appendix A (Invoice Register)
1. Create a ClickUp table (or Google Sheet) invoice register.
2. Paste/link it into Appendix A.
3. Include **Additional Hours (Unplanned Maintenance) approval references** for any Additional Hours charges.

#### 3.3 Disputed Amounts
- If any dispute exists, list invoice numbers and amounts.
- If none, enter **"None."**

**Output:** Section 3 completed + Appendix A ready.

---

### 4) Delivery Evidence & Scope Closeout (SA owns; EM reviews)

#### Appendix B — Request Acceptance Report (from ClickUp)
1. In ClickUp, filter Requests: Status = **Done/Accepted** and Closed/Completed date **≤ Closeout Effective Date**.
2. Export as table (CSV) or create a date-stamped "snapshot view" link.
3. Ensure columns include:
   - Request ID/link, Request Type, Status
   - **Estimate Approved? + approval reference** (where estimates are used)
   - Acceptance Date + acceptance evidence/reference
   - **Production Release approval reference** (when Prod impacted)
   - Hours logged (Allocation) and Additional Hours logged (Approved)

#### Appendix C — Release / Deployment Log
1. Compile releases/deployments through Closeout Effective Date.
2. Ensure each release includes: environments impacted, Requests included, **Customer approval reference** for production deployments.

#### Appendix D — Requests In Progress at Closeout
1. Filter ClickUp for non-complete Requests (In Progress/Blocked/In Review/etc.).
2. For each Request, assign: Owner at Closeout, Disposition (Stop / Transfer / Continue under New SOW / Continue under Change Order), Next Action.

#### Appendix E — Known Issues Accepted at Closeout
1. List known issues the customer accepts "as-is" at closeout.
2. Ensure there's an explicit **Customer Acceptance Reference** (ticket comment/email/Slack link).

#### Appendix F — Backlogged / Deferred Requests
1. Snapshot Requests remaining in backlog not delivered/accepted through Closeout Effective Date.
2. Add reason deferred + recommended disposition.

**Output:** Appendices B–F complete; links/exports inserted.

---

### 5) Handoff + Intake Channel + Access/Data Closeout (EM owns; SA supports)

#### Appendix G — Handoff List
Create a handoff list (table export or doc) that includes:
- Key artifacts and links (design/config notes, release notes)
- Admin/runbook items; monitoring/alerts handoff (if applicable)
- Training/enablement materials
- Ownership (Customer vs Company) and transfer dates

#### 5.4 Request Intake Channel Closeout
1. Document the prior intake channel(s) (ClickUp form, email alias, Slack channel, etc.).
2. Confirm Company will not monitor/action new Requests after Closeout Effective Date unless otherwise agreed.
3. Confirm open Requests disposition is captured in **Appendix D** and intake ownership handoff is clear.

#### Section 6 — Documentation, Data, and Access
1. Confirm Drive folder, ClickUp link, Slack channel link.
2. Set **Final Access Date & Time**.
3. Confirm whether the customer requests return/destruction of Confidential Info (Section 6.3).

**Output:** Sections 5.2–5.4 and Section 6 complete + Appendix G complete.

---

### 6) Final QA + Signature Flow (EM)
1. Confirm Sections 4.3/4.4/4.5 align to appendices (no missing appendix).
2. Confirm all **Report Link** and **Export/Snapshot Date** fields are filled in each appendix.
3. Validate approvals are captured where required: estimate approval references (if applicable), production release approvals (if Prod impacted).
4. Send closeout for customer signature (PDF or Google Doc signature workflow per client norm).
5. After signature:
   - Save signed PDF in Drive (Closeout folder)
   - Post link in internal Slack channel
   - Attach link/summary to Salesforce engagement record

---

## Completion Criteria
- Signed Closeout on file (or written customer approval captured per engagement).
- Appendices A–G populated with working links/exports.
- Request intake channel ownership and monitoring responsibility clearly transitioned.
- Final Access Date executed (access revoked per plan).
- Any final invoice issued and tracked (or disputes documented).
