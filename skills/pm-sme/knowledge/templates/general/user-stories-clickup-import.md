# User Stories ClickUp Import

**ClickUp Page ID:** 8cqa3a2-170277  
**Parent:** General PM Templates (8cqa3a2-148957)

## Template

Google Sheet: https://docs.google.com/spreadsheets/d/1kOchNTbeZqRdbhi7lfHXpFY8zXL38a-n2xodzjYZhZ8/edit?gid=1266751852#gid=1266751852

## Instructions

Use this checklist every time you duplicate the Google Sheet template to set up your ClickUp import for success.

---

## 1) Duplicate the template
1. In Google Drive, right-click the template Google Sheet.
2. Select **Make a copy**.
3. Rename the copied file for the team (example: **Great Day - User Stories ClickUp Import - 04.15.26**).

## 2) Update the template for a correct ClickUp import

1. **Do not change Row 1 headers, spelling, colors, or column order (ClickUp mapping depends on this).**
   - Template layout is **15 columns (A–O)**.
   - **Row 1 = headers**; **Rows 2–158 = import rows** _(each row becomes 1 User Story record in ClickUp)_.
   - Column **H** header is **red** and labeled **REQUIRED Acceptance Criteria (Given, When, Then)** → treat Column **H** as required for every imported row.

2. **Understand what's under the hood so you don't break the import.**
   - **There are no formulas anywhere in the sheet** (nothing auto-calculates; everything is manual entry).
   - Several columns use **data validation dropdowns** (you must select allowed values; do not free-type in those fields).
   - Some defaults are **pre-filled on every row** (leave them unless you intentionally want to change them).

3. **Keep (or intentionally change) the default values pre-filled on every data row.**
   - **L (Status):** `BACKLOG`
   - **M (Status Detail):** `Needs Review`
   - **N (Task Type):** `User Story`
   - **O (Tags):** `user story, clickup import`

4. **Use dropdowns where enforced (do not free-type).**
   - **A — Salesforce Cloud (dropdown):** `Account Management, Analytics, App, Commerce, Education, Experience, Field Service, Financial Services, Health, IoT, Life Sciences, Manufacturing, Marketing, Non-Profit, Revenue, Sales, Service`
   - **L — Status (dropdown):** `BACKLOG, DISCOVERY, TO DO, DEVELOPMENT, QA, UAT, DEPLOYMENT, COMPLETED`
   - **M — Status Detail (dropdown):** `Actions Completed, Blocked, Deployed, Dismissed, FAIL, Feedback Pending, In Progress, Needs Assigned, Needs Grooming, Needs Prioritizing, Needs Review, Needs Time Estimate, On Hold, Preparation, Ready, Scheduled, SUCCESS, Validated`
   - **N — Task Type (dropdown):** `Change Log, RAIDD Log, Backlog, Requirement, User Story`

5. **Create one row per User Story (starting on Row 2).**
   - Each populated row = one User Story record created in ClickUp.
   - Fill only the rows you intend to import; leave the rest blank or delete unused rows.

6. **Fill context fields first (Columns A–C).**
   - **A — Salesforce Cloud:** select from dropdown.
   - **B — Account (Customer):** enter the Customer account name.
   - **C — Harvest Project Name:** enter the Harvest project label used for time tracking.

7. **Fill the User Story content next (Columns D–H).**
   - **D — User Story Title:** short, unique title _(typically maps to ClickUp Task Name)_.
   - **E — As A (Persona):** the persona (example: `Service Agent`, `Sales Manager`).
   - **F — I Need / Want (Goal):** what the persona needs.
   - **G — So That (Reason):** why they need it (value statement).
   - **H — REQUIRED Acceptance Criteria (Given, When, Then):** must be populated for every imported row.
     - Use clear GWT format. Example: `Given <context>, When <action>, Then <expected result>`

8. **Add internal vs Customer notes (Columns I–J).**
   - **I — Internal Notes:** Cirrius-only notes (approach, assumptions, risks, dependencies).
   - **J — Customer Notes:** Customer-facing notes (decisions needed, clarifications, communications).

9. **Add testing reference (Column K) if applicable.**
   - **K — Test Script Link:** paste a URL to the test script (Google Doc/Sheet, Drive link, etc.).

10. **Keep or intentionally change workflow values (Columns L–M).**
    - Defaults are **L = BACKLOG** and **M = Needs Review**.
    - If you change them, **only use dropdown values**.

11. **Confirm Task Type + Tags (Columns N–O).**
    - **N — Task Type:** keep `User Story` unless you intentionally want a different type.
    - **O — Tags:** keep `user story, clickup import` or append additional comma-separated tags.

12. **Pre-import row check (do this for every populated row).**
    - **D (User Story Title)** is populated.
    - **H (REQUIRED Acceptance Criteria)** is populated.
    - Dropdown fields **A, L, M, N** contain only allowed values.
    - Headers in Row 1 and column order A–O are unchanged.

13. **Export the completed tab as CSV for ClickUp import.**
    - Export/download the completed sheet as **CSV**.

14. **Import into the correct ClickUp User Stories list and map columns by header.**
    - ClickUp list → right click or "+" button → Imports → Spreadsheet files
    - Map **D (User Story Title)** → **Task Name**.
    - Map remaining columns to their corresponding **custom fields**.

15. **Post-import validation (spot check at least 5–10 records).**
    - Confirm Task Names match **User Story Title**.
    - Confirm **Acceptance Criteria** imported correctly and is readable in ClickUp.
    - Confirm dropdown fields imported as select values (not plain text).
    - Confirm Status/Status Detail, Task Type, and Tags are correct.
