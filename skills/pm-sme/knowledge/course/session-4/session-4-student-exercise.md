# PM SME - Course Session 4 Student Exercise

## Learning Objectives

By the end of this ≤ 30 minute exercise, you (acting as the **Engagement Manager / Project Manager**) will be able to:

- Apply the **Dev‑phase Definition of Done (DoD)** for User Stories exiting Development and entering `UAT`.
- Run the **Dev → UAT gate tests** using only the **approved PM process fields and lists in ClickUp**.
- Decide, for each Story, whether it **passes or fails** the Dev → UAT gate based on **evidence**, not opinions.
- Strengthen governance by updating **EM/PM‑owned fields and artifacts**, including:
  - `Status` → `UAT` only when DoD is actually met
  - Tester assignment and due date
  - `Acceptance Criteria` fulfillment (backed by Testing evidence)
  - `QA Passed` and `Test Script` usage with the Testing Workbook
  - RAIDD entries with clear **Owner** and **Next Action**
  - Change Log entries and Story links
  - Change Request status and Customer approval details
- Treat missing configuration, lists, or evidence as **governance gaps** to be surfaced (e.g., via RAIDD), not silently ignored.

> **Template callout:** This exercise reinforces the artifacts and controls described in **Session 4** and **Appendix A – Artifact Catalog**, **Appendix B – Ongoing Enforcement**, and **Appendix D – Naming & Storage Standards**.

---

## Format & Timing (≤ 30 minutes total)

All work is **hands‑on in ClickUp** and completed by each **individual student acting as the EM/PM**.

- **5 minutes – Self‑guided scenario read + workspace check** — Open your existing training space/folder and locate the standard PM lists and fields.
- **15–18 minutes – EM/PM governance work** — Run Dev → UAT gate tests on four Stories and update EM/PM‑owned fields, RAIDD, Change Log links, and Change Requests.
- **5–7 minutes – Class share‑outs (optional)** — Selected students walk through which Stories passed/failed and which RAIDD / CR updates they made.

---

## Scenario (EM/PM Lens)

You are the **Engagement Manager / Project Manager** on a Salesforce implementation in **Development (Part 1 / Build + Internal QA)**.

You have been working in your **individual training ClickUp space/folder** across earlier PM SME sessions (for example, `PM SME Training – [Your Name]`). The delivery pod (BA, consultants, devs, testers) has already been:

- Writing user stories and acceptance criteria
- Executing internal QA and some UAT
- Logging environment changes and some RAIDD entries

You want to move **four User Stories** into **`UAT`** before Friday to keep the Customer on track for UAT start.

For this exercise, you act purely as the **EM/PM gatekeeper**, not as BA or Developer:

- Assume **story text, AC, test scripts, and configs already exist**, and that your four candidate Stories have already passed the **Session 3 gate / Definition of Ready**. You are not re‑doing Design or DoR in this exercise; you are strictly enforcing **Dev‑phase DoD** and the **Dev → UAT gate tests** from Session 4.
- Your responsibility is to verify that **evidence and governance signals** meet the **Dev → UAT Definition of Done** and **gate tests** from Session 4.
- Where they do **not**, you:
  - **Fail the gate** (keep the Story in Development)
  - Update **Status and other EM/PM‑owned fields** to reflect reality
  - Log or update **RAIDD** entries
  - Confirm or call for **Change Log** and **Change Requests** as needed

You will work only inside your **existing training space/folder**, using the standard PM structure already present:

- Story / Sprint list (User Stories)
- Change Log list
- RAIDD list
- Change Requests list
- Testing / QA evidence — the **Testing Workbook (Google Sheet in the Project Documentation Folder, linked from Project Links)** and any supporting testing/QA tasks or comments linked back to the Story.

> You are **not** allowed to create new lists or custom fields. If something is missing from your configuration, treat it as a **governance gap to surface**, not something you "fix" by changing the setup.

---

## ClickUp Setup & Student Tasks

> This exercise assumes each student already has an individual training space/folder wired to the **approved PM process** (standard lists + custom fields). Students **must not create new lists or custom fields**. If a required list or field appears to be missing, treat that as a **PM governance issue** to be surfaced (e.g., via RAIDD), not a configuration task to fix.

### Step 1: Locate your existing PM lists

In your existing training Folder (for example `PM SME Training – [Your Name]`), locate the **standard PM lists** you've been using in earlier sessions. Names may vary slightly, but they should map to:

1. **Story / Sprint list** — where your **User Stories** live (e.g., current sprint or project backlog list).
2. **Change Log** — list used to track environment changes.
3. **RAIDD** — list used to track Risks, Assumptions, Issues, Dependencies, and Decisions.
4. **Change Requests** — list used to track formal CRs.
5. **Testing / QA evidence** — the **Testing Workbook (Google Sheet in the Project Documentation Folder, linked from Project Links)** and any supporting testing/QA tasks or comments linked back to the Story.

**If any of these lists are missing in your training space:**
- Do **not** create a new list.
- Capture this as a **governance gap**, for example by noting: "Missing [Change Log] list in project structure — cannot fully run gate tests," and be prepared to discuss how you would log this as a RAIDD risk/issue in a real engagement.

### Step 2: Select four candidate Stories (no new Story creation)

Working as the **Engagement Manager / Project Manager**:

1. In your existing **Story / Sprint list**, identify **four existing User Stories** that are candidates to move from **Development** into **`UAT`** this week.
   - If your instructor has pre‑flagged or labeled four Stories for Session 4, use those.
   - Otherwise, choose four that currently appear "done" or nearly done in Development based on Status and history.
   - Do **not** create new Story tasks for this exercise.
2. For each of the four Stories, work only with the **existing PM process fields and links**, focusing on those emphasized in Session 4:
   - **On the Story:**
     - `Status` (especially whether it is set to `UAT` or still in a Development status)
     - **Assignee** (who is currently responsible — especially tester for UAT)
     - **Due date** (when UAT is expected to be completed)
     - `Acceptance Criteria` (are they clear, specific, and testable?)
     - `QA Passed` (or equivalent QA result field)
     - `Test Script` (or equivalent field linking to the Testing Workbook / test cases)
     - Links from the Story to: Testing Workbook (test cases / results), QA Evidence (e.g., comments, attachments), RAIDD entries, Change Log entries, and any related Change Request.

### Step 3: Run the Dev → UAT gate tests (per Story)

For each of your four Stories, run the Dev → UAT gate tests from Session 4 using only existing fields and artifacts.

**Gate Test Checklist (apply to each Story):**

1. **Status & Assignment**
   - Is `Status` correctly set based on actual work completed?
   - If the Story is being proposed for UAT, is `Status` set to `UAT` only when evidence supports it?
   - Is there a clear **tester** assigned and a realistic **Due date** for UAT completion?

2. **Acceptance Criteria (AC)**
   - Are the `Acceptance Criteria` clear, specific, and testable?
   - Can you see from the Testing evidence that each AC has been exercised and passed?

3. **QA Passed & Testing Evidence**
   - Does the `QA Passed` field accurately reflect internal QA results?
   - Can you find supporting **QA evidence** (e.g., comments, attachments, Testing Workbook entries) that justify `QA Passed = true`?
   - Is the **Testing Workbook** referenced (via `Test Script` or link) and consistent with what the Story claims?

4. **Change Log Coverage**
   - If the Story required an environment change (e.g., deployment to Dev/UAT), is there a corresponding **Change Log** entry?
   - Is that Change Log entry clearly **linked back to the Story**?

5. **RAIDD Coverage**
   - Are any material **Risks, Assumptions, Issues, Dependencies, or Decisions** associated with this Story reflected in the **RAIDD** list?
   - Do those RAIDD entries have a clear **Owner** and **Next Action**?

6. **Change Requests (if applicable)**
   - If the Story introduced a **scope/schedule/budget** change, is there a corresponding **Change Request**?
   - Is the Change Request clearly **linked to the Story**? In an appropriate **Status**? Documenting **Customer approval details**?

> **Outcome per Story:** After applying the gate tests, you must decide whether the Story **passes** (can be in `UAT`) or **fails** (must remain in Development) based on evidence.

### Step 4: Update EM/PM‑owned fields and artifacts

Based on your gate test for each Story:

**If the Story FAILS the Dev → UAT gate:**
- Update **Status** so it is **not** represented as ready for UAT.
- Ensure there is at least one **RAIDD** entry capturing the reason it failed, with a clear **Type**, named **Owner**, and concrete **Next Action**.
- Confirm whether a **Change Request** is required. If so, ensure there is an appropriate CR record and its **Status** and **Customer approval details** reflect reality.

**If the Story PASSES the Dev → UAT gate:**
- Confirm `Status` is appropriately set to **`UAT`** and that a **tester** and **Due date** are set.
- Double‑check that `QA Passed`, `Test Script`, Testing Workbook links, and QA evidence are present and consistent.
- Confirm that relevant **Change Log** entries exist and are traceable back to the Story.
- Confirm that any applicable RAIDD items and Change Requests are present and up‑to‑date.

**Across all four Stories, ensure you have:**
- At least one **RAIDD Risk or Issue** capturing any structural/governance gaps you discovered.
- Updated fields so that **anyone running the gate later** can see, at a glance, why each Story did or did not pass Dev → UAT.

---

## Reflection & Class Discussion (Optional)

If time allows, be prepared to share:

1. **Which Stories passed vs. failed** your Dev → UAT gate, and **why**.
2. **Top 1–2 governance gaps** you discovered (e.g., missing Change Log entries, weak QA evidence, no RAIDD coverage, missing Change Request, misaligned Status).
3. **How you recorded those gaps** using existing EM/PM tools (fields, RAIDD, Change Requests) without changing configuration.
4. **One example of transient communication** that you would convert into a **RAIDD entry or Change Request** based on what you saw.
5. **One specific action** you would take as EM/PM on a real engagement this week to tighten Dev → UAT gate enforcement using these same patterns.
