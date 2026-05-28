# Requirements ClickUp Import

**ClickUp Page ID:** 8cqa3a2-170257  
**Parent:** General PM Templates (8cqa3a2-148957)

## Template

Google Sheet: https://docs.google.com/spreadsheets/d/1xIYoms7moU9YXbRsAWRrweQV2tViTcVEnHZIiA0WsMo/edit?gid=1266751852#gid=1266751852

## Instructions

Use this checklist every time you duplicate the Google Sheet template to set up your ClickUp import for success.

---

## 1) Duplicate the template
1. In Google Drive, right-click the template Google Sheet.
2. Select **Make a copy**.
3. Rename the copied file for the team (example: **Great Day - Requirements ClickUp Import - 04.15.26**).

## 2) Update the template for a correct ClickUp import

1. **Do not change Row 1 headers, spelling, or column order (ClickUp mapping depends on this).**
   - The template is **21 columns wide (A–U)** with **headers in Row 1** and **import rows in Rows 2–158** _(each row = 1 Requirement record)_.
   - **There are no formulas anywhere in the sheet** (nothing auto-calculates).

2. **Know what NOT to edit before you start.**
   - **Row 1:** headers only — do not edit.
   - **Unused rows:** leave blank (recommended) or delete (safe as long as Row 1 remains).
   - **Default values pre-filled on each data row (leave unless intentionally changing):**
     - **R (Status):** `BACKLOG`
     - **S (Status Detail):** `Needs Review`
     - **T (Task Type):** `Requirement`
     - **U (Tags):** `requirement, clickup import`

3. **Use dropdowns where enforced (do not free-type).**
   - **A — Salesforce Cloud (dropdown):** `Account Management, Analytics, App, Commerce, Education, Experience, Field Service, Financial Services, Health, IoT, Life Sciences, Manufacturing, Marketing, Non-Profit, Revenue, Sales, Service`
   - **R — Status (dropdown):** `BACKLOG, DISCOVERY, TO DO, DEVELOPMENT, QA, UAT, DEPLOYMENT, COMPLETED`
   - **S — Status Detail (dropdown):** `Actions Completed, Blocked, Deployed, Dismissed, FAIL, Feedback Pending, In Progress, Needs Assigned, Needs Grooming, Needs Prioritizing, Needs Review, Needs Time Estimate, On Hold, Preparation, Ready, Scheduled, SUCCESS, Validated`
   - **T — Task Type (dropdown):** `Change Log, RAIDD Log, Backlog, Requirement, User Story`

4. **Create one row per Requirement (starting on Row 2).**
   - Each populated row becomes one ClickUp Requirement record.
   - Only fill the rows you intend to import.

5. **Fill "identity + context" first (Columns A–G).**
   - **A — Salesforce Cloud:** select from dropdown.
   - **B — Account (Customer):** enter the Customer account name.
   - **C — Harvest Project Name:** enter the Harvest project label used for time tracking.
   - **D — Requirement Title:** enter the requirement name/title _(typically maps to ClickUp Task Name)_.
   - **E — Requirement Description:** enter full requirement detail (scope + acceptance criteria + notes needed for build).
   - **F — Internal Notes:** Cirrius-only notes (approach, assumptions, risks, dependencies).
   - **G — Customer Notes:** Customer-facing notes (what they need to know/decide/confirm).

6. **Fill effort fields next (Columns H–Q) using numeric values only.**
   - **H — Total Hours** _(manual entry)_
   - **I — DEV Hours** _(manual entry)_
   - **J — DISC Hours** _(manual entry)_
   - **K — QA Hours** _(manual entry)_
   - **L — UAT Hours** _(manual entry)_
   - **M — DEP Hours** _(manual entry)_
   - **N — POST DEP Hours** _(manual entry)_
   - **O — TRAIN Hours** _(manual entry)_
   - **P — PM Hours** _(manual entry)_
   - **Q — CM Hours** _(manual entry)_
   - **Important:** since there are **no formulas**, you must manually ensure your totals follow your rule (example: **H = sum of I–Q**).
   - Use numbers like `0`, `1`, `1.5` (avoid `TBD`/text in hours columns).

7. **Keep or intentionally change workflow defaults (Columns R–S).**
   - Defaults: **R = BACKLOG**, **S = Needs Review**
   - If you change them, select from dropdown values only.

8. **Confirm Task Type + Tags (Columns T–U).**
   - **T — Task Type:** keep `Requirement` unless you intentionally want a different type.
   - **U — Tags:** keep `requirement, clickup import` or append comma-separated tags.

9. **Pre-import row check (do this for every populated row).**
   - **D (Requirement Title)** is populated.
   - Dropdown columns **A, R, S, T** contain only allowed dropdown values.
   - Hour fields **H–Q** are numeric and aligned to your estimating rule.
   - Row 1 headers and column order are unchanged.

10. **Export the completed tab as CSV for import.**
    - Export/download the duplicated, completed sheet as **CSV**.

11. **Import into the correct ClickUp Requirements list and map columns by header.**
    - ClickUp list → right click or "+" button → Imports → Spreadsheet files
    - Map **D (Requirement Title)** → **Task Name**.
    - Map remaining columns to their corresponding **custom fields**.

12. **Post-import validation (spot check at least 5–10 records).**
    - Titles match **Requirement Title**.
    - Dropdown fields imported as selections (not plain text).
    - Hours landed in the correct fields and totals align to your rule.
    - Status/Status Detail and tags are correct.
