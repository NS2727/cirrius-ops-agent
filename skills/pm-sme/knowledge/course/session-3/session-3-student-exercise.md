# PM SME - Course Session 3 Student Exercise

## Discovery (Part 2 / Design – Solution Approved & Build‑Ready)

_This exercise is EM‑only: students practice **design checkpoints, DoR enforcement, and RAIDD hygiene** without doing SA/BA/consultant execution work._

---

## 1. Scenario

You are the Engagement Manager for a **Sales Cloud + Service Cloud rollout** for a mid‑market Customer. Discovery Part 1 is complete:

- High‑level outcomes and scope are aligned.
- Initial backlog of epics/Stories exists from the Backlog Intake form.
- A draft Governance Map and RAIDD Log are already in place.

You are now in **Discovery Part 2 / Design**. Over the last two weeks:
- The SA and BA have run several **design working sessions** with Customer SMEs.
- A draft **Solution Design Doc (Lucid)** exists, but only some business processes are fully fleshed out.
- Decisions about case routing, account ownership, and entitlement modeling have all been discussed — in Slack and in design meetings — but not consistently logged in RAIDD.
- Several Stories have quietly been moved toward **"Ready for Dev"** without clear links back to the design or a named UAT owner.

You have a **design checkpoint** meeting with the Customer's Product Owner and key decision‑makers tomorrow. You have 30 minutes now to get the design and backlog into a governable, evidence‑backed state.

---

## 2. Mini Mock Dataset

### 2.1 Solution Design Summary (Excerpt)

**Customer context:** Northwind Solar — Salesforce Sales Cloud + basic Service Cloud for a single business unit

**Primary outcomes:**
- Shorten lead-to-opportunity cycle time
- Improve case visibility and handoffs
- Standardize account and contact data quality

**Key design decisions (excerpt):**
- **D-201 – Lead management model:** Single global Lead record type with two Sales Paths (Inbound, Outbound). Tradeoff: Simpler reporting and conversion, but less per-team customization.
- **D-202 – Case assignment:** Skill-based routing by product line, using queues. Tradeoff: More admin complexity in routing rules; fewer manual handoffs.
- **D-203 – Account hierarchy:** Use Salesforce standard Parent Account field. Tradeoff: Requires consistent data entry; simpler than custom hierarchy model.

### 2.2 RAIDD Decisions Slice (Excerpt)

| ID | Type | Title | Linked artifacts | Owner | Notes |
|----|------|-------|-----------------|-------|-------|
| D-201 | Decision | Lead management model | Solution Design §2.1 (Lead Model) | EM-Alpha | Story link missing |
| D-202 | Decision | Case routing approach | Solution Design §2.2 (Routing), Story S-103 | (blank) | Decision exists but no named owner |
| D-203 | Decision | Account hierarchy approach | (blank) | EM-Alpha | Should link to Story S-105 + Design §3.1 |
| D-204 | Decision | Defer advanced entitlement automation to Phase 2 | Story S-110 | (blank) | Not clearly connected back to Solution Design |

### 2.3 Backlog / Project Plan Snapshot (Excerpt)

| Story ID | Title | Status | Linked Solution Design ref | Linked RAIDD ID | Testing Workbook Test ID | UAT Passed |
|----------|-------|--------|---------------------------|-----------------|--------------------------|------------|
| S-101 | Configure Lead record type and paths | In Refinement | (blank) | D-201 | (blank) | (blank) |
| S-102 | Standardize Account hierarchy using Parent field | Ready for Dev | Design §3.1 | (blank) | T-01 | (blank) |
| S-103 | Implement skill-based Case routing | TO DO | Design §2.2 | D-202 | (blank) | (blank) |
| S-104 | Create basic Case queues | TO DO | (blank) | (blank) | T-02 | (blank) |
| S-105 | Migrate legacy Account hierarchies | In Progress | (blank) | (blank) | (blank) | (blank) |
| S-110 | Phase 1 entitlement rules (limited scope) | In Refinement | Design §4.1 | D-204 | (blank) | (blank) |

### 2.4 Transient Comms Snippets

- **Slack – SA → EM:** "We agreed with the Product Owner in yesterday's design call that we'll defer advanced entitlement automation to Phase 2 and just cover basics in Phase 1. I put a quick note on Story S-110 but haven't touched RAIDD yet."
- **Email – Customer PO → EM:** "One more thing: our Support lead really wants to include entitlement tracking in Phase 1 if it doesn't blow up the timeline. Can we discuss what that would look like in the rollout?"
- **Meeting note excerpt:** "Decision (verbally agreed): use Parent Account hierarchy for Northwind corporate vs. regional entities. Risk: legacy hierarchies are messy and may require additional cleanup in Phase 1. No RAIDD entries captured yet."

---

## 3. Student Tasks (30 minutes)

1. **Tighten the Solution Design Doc decision trail** — Identify at least 3 material design tradeoffs and ensure each has a corresponding RAIDD Decision with: clear decision statement, rationale, owner, status, and links.

2. **Enforce DoR on the sample Stories** — For each Story in 2.3, determine whether it meets DoR (all 7 bullets from §4.a). For Stories that don't, identify what's missing.

3. **Route changed expectations through Change Request** — From scenario prompts, identify at least one example of new or changed Customer expectations and draft a short Change Request summary.

4. **Convert transient comms into evidence** — From the 2.4 snippets, pick 2 examples and outline the RAIDD entry you would create (title + description + owner + link back to design or Story).

---

## 4. Deliverables

By the end of 30 minutes, be prepared to present:
1. **Updated decision trail** — 3 RAIDD Decision entries with links
2. **DoR enforcement summary** — which Stories pass/fail and why
3. **Change Request summary** — 1–2 paragraphs on the change request you'd raise
4. **RAIDD entries from transient comms** — 2 entries from the snippets
