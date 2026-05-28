# Fractional Pod Closeout

**ClickUp Page ID:** 8cqa3a2-133197  
**Parent:** Support Templates (8cqa3a2-129457)

## Template

Google Doc: https://docs.google.com/document/d/1JpYnUq3XxWaCpUyDEkFmTreiAzapo99AOucN8vHl-UE/edit?tab=t.0

## Instructions (SOP)

### Purpose
Create a complete, auditable closeout record that delivers **commercial closure** (billing/invoicing/payment) and **delivery closure** (accepted work, open items, known issues, handoff, access/data actions) for a Fractional Pod SOW term through the **Closeout Effective Date**.

### When to Use
Use this SOP when a Fractional Pod SOW term is ending (expiration or termination) or when the customer requests formal closeout.

### Owners and Accountability
- **Engagement Manager (EM):** Primary owner; financial reconciliation; client signoff process; final doc assembly.
- **Solution Architect (SA):** Delivery evidence; release/deployment log; known issues; technical handoff content.
- **Senior Consultant (if assigned):** Prepares exports; validates backlog statuses; drafts Appendices D/F/G.
- **Escalation Path:** Pod Leadership → Project Delivery Director → COO.

### Inputs / Systems of Record
- **ClickUp:** Shared backlog + exports
- **Google Drive:** Project folder, closeout doc, exports
- **Slack / Email:** Approval evidence links
- **Salesforce:** Engagement record notes + final closeout attachment pointer
- **Invoices/Payments:** Finance system / invoice PDFs

---

## Procedure (Do in this order)

### 1) Set closeout dates and scope boundaries (EM)
1. Confirm **Closeout Effective Date** (last date services are accepted/closed through) and **Closeout Date** (signature date).
2. Confirm SOW Term dates and list any **approved Change Orders** in Section 1.

**Output:** Section 1 fully populated.

---

### 2) Populate Engagement Summary (EM + SA)
1. Fill Section 2 with sponsor/POC/EM/SA.
2. Add Salesforce instance links and explicitly list environments (Prod + named sandboxes).

**Tip:** Be explicit in "Salesforce Environments" (Prod + each sandbox name).

---

### 3) Commercial Closeout (EM)

#### 3.1 Billing Summary
1. Pull invoice list and payment status for the SOW term through the Closeout Effective Date.
2. Complete Billing Summary lines (Monthly Fee totals, Additional Hours/Overage totals, payments, credits, outstanding).
3. If there is a balance due, confirm it matches supporting invoice documentation.

#### Appendix A (Invoice Register)
1. Create a ClickUp table (or Google Sheet) invoice register.
2. Paste/link it into Appendix A.
3. Include **Overage approval references** for any Additional Hours (Overage).

#### 3.3 Disputed Amounts
- If any dispute exists, list invoice numbers and amounts.
- If none, enter **"None."**

**Output:** Section 3 completed + Appendix A ready.

---

### 4) Delivery Evidence & Scope Closeout (SA owns; EM reviews)

#### Appendix B — Work Item Acceptance Report (from ClickUp)
1. In ClickUp, filter Work Items: Status = **Done/Accepted** and Closed/Completed date **≤ Closeout Effective Date**.
2. Export as table (CSV) or create a "snapshot view" link.
3. Ensure columns include: Work Item ID/link, title, acceptance date, and acceptance evidence/reference.

#### Appendix C — Release / Deployment Log
1. Compile deployments/releases through Closeout Effective Date.
2. Include customer approval references for production deployments where applicable.

#### Appendix D — Work Items In Progress at Closeout
1. Filter ClickUp for non-complete items (In Progress/Blocked/In Review/etc.).
2. For each item, assign a **Disposition** (Stop / Transfer / New SOW / Change Order) and a **Next Action/Owner**.

#### Appendix E — Known Issues Accepted
1. List known issues the customer accepts "as-is" at closeout.
2. Ensure there's an explicit **Customer Acceptance Reference** (ticket comment/email/Slack link).

#### Appendix F — Backlogged / Deferred Work Items
1. Snapshot remaining backlog items not accepted/delivered through Closeout Effective Date.
2. Add reason deferred + recommended disposition.

**Output:** Appendices B–F complete; links/exports inserted.

---

### 5) Handoff + Access/Data Closeout (EM owns; SA supports)

#### Appendix G — Handoff List
Create a handoff list (table export or doc) that includes:
- Architecture/design docs, configuration notes, release notes
- Admin/runbook items; monitoring/alerts handoff (if applicable)
- Training recordings/materials
- "Where everything lives" (links)

#### Section 6 — Documentation, Data, and Access
1. Confirm Google Drive folder, ClickUp link, Slack channel link.
2. Set **Final Access Date & Time**.
3. Confirm whether the customer requests any return/destruction of Confidential Info (Section 6.3).

**Output:** Section 5.2 and Section 6 complete + Appendix G complete.

---

### 6) Final QA + Signature Flow (EM)
1. Confirm Sections 4.3/4.4/4.5 align to appendices (no missing appendix).
2. Confirm all **Report Link** and **Export/Snapshot Date** fields are filled in each appendix.
3. Send closeout for customer signature (PDF or Google Doc signature workflow per client norm).
4. After signature:
   - Save signed PDF in Drive (Closeout folder)
   - Post link in internal Slack channel
   - Attach link/summary to Salesforce engagement record

---

## Completion Criteria
- Signed Closeout on file (or written customer approval captured per engagement).
- Appendices A–G populated with working links/exports.
- Final Access Date executed (access revoked per plan).
- Any final invoice issued and tracked (or disputes documented).
