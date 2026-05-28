# Change Log ClickUp Import

**ClickUp Page ID:** 8cqa3a2-170217  
**Parent:** General PM Templates (8cqa3a2-148957)

## Template

Google Sheet: https://docs.google.com/spreadsheets/d/1n81BVcQ6YCUNrIm-vYG9OAmo1WUXmS74MGyUbsMz7KY/edit?gid=1266751852#gid=1266751852

## Instructions

Use this checklist every time you duplicate the Google Sheet template to set up your ClickUp import for success.

---

## 1) Duplicate the template
1. In Google Drive, right-click the template Google Sheet.
2. Select **Make a copy**.
3. Rename the copied file for the team (example: **Great Day - Change Log ClickUp Import - 04.15.26**).

## 2) Update the template for a correct ClickUp import

1. **Duplicate the tab first (never edit the master).**
   - Duplicate the sheet named `DUPLICATE THIS SHEET - ClickUp`.
   - Rename the duplicated tab to match your import batch (example: `2026-02-26 - UAT Fixes Batch 01`).

2. **Do not change Row 1 headers or column order.**
   - Keep all headers exactly as-is.
   - Keep the same column order (A–Q).
   - Do not add/remove/rename columns.

3. **Pick the rows you'll use for this batch (1 row = 1 Change Log record).**
   - Fill only the rows you intend to import.
   - Leave unused rows blank (recommended) or delete unused rows.

4. **Fill the core fields first (Columns A–F) for each row you plan to import.**
   - **A — Date Performed:** enter the date the change occurred (use a real date value).
   - **B — Owner:** enter the responsible person (use consistent naming, e.g., `First Last`).
   - **C — Change Type:** select from the dropdown only.
   - **D — Change Name:** short, unique title for the change (this is typically the task name).
   - **E — Change Description:** clear description of what changed, why, and impact.
   - **F — REQUIRED Link to Related ClickUp Record:** paste the full ClickUp URL this change ties back to (required for every import row).

5. **If the record represents a metadata/config/dev change, set Metadata fields (Columns G–I).**
   - **G — Metadata Change:** set to `TRUE` when applicable; otherwise leave `FALSE`.
   - If **G = TRUE**, populate:
     - **H — Metadata Category:** select from dropdown (e.g., Flow, Validation Rule, Permission Set).
     - **I — Metadata Detail:** specify the exact asset changed (example: `Flow: Lead_Assignment_v3`).

6. **If it relates to a Salesforce object/field, fill Object fields (Columns J–K).**
   - **J — Object:** friendly label (example: `Opportunity`, `Case`).
   - **K — API Name:** exact API name (example: `Opportunity`, `My_Object__c`, `My_Field__c`).
   - If not applicable, leave J and K blank.

7. **Set Environment + Deployment trace fields when applicable (Columns L–M).**
   - **L — Environment:** select from dropdown (Production / Sandbox type / Outside SF).
   - **M — Deployment Detail:** select from dropdown (example: `Ready for Package`, `Deployed to UAT`, `Manual`).
   - If not deployment-related, leave M blank unless your internal standard requires a value.

8. **Leave Status defaults unless you intentionally want different workflow states (Columns N–O).**
   - Defaults are typically:
     - **N — Status:** `NEW`
     - **O — Status Detail:** `Needs Review`
   - If you change these, only use dropdown values.

9. **Leave Task Type as `Change Log` unless you are intentionally importing a different record type (Column P).**
   - Default: `Change Log`
   - Only change if you are deliberately importing other task types supported by the template.

10. **Keep the default Tags or append additional tags (Column Q).**
    - Default tags: `change log, clickup import`
    - Add tags as comma-separated values (example: `change log, clickup import, uat, hotfix`).

11. **Run a pre-import row check (do this for every row you plan to import).**
    - **F (REQUIRED Link…) is populated** with a valid ClickUp URL.
    - **Dropdown fields contain only allowed values** (no free-typed values).
    - **A is a valid date value** (not text like "today").
    - **G is exactly `TRUE` or `FALSE`** (not Yes/No).
    - **D (Change Name) is populated** (strongly recommended for clean ClickUp records).

12. **Export to CSV for import.**
    - Download/export the completed sheet as **CSV** (cleanest format for ClickUp import).

13. **Import into the correct ClickUp Change Log list and map columns by header.**
    - ClickUp list → right click or "+" button → Imports → Spreadsheet files
    - Map **Change Name** to **Task Name** (or the list's title field).
    - Map all other columns to their corresponding **custom fields** in the Change Log list.

14. **Post-import validation (spot check 5–10 records).**
    - Confirm URLs in **F** open the intended related records.
    - Confirm dropdown fields imported as select values (not plain text).
    - Confirm Status/Status Detail landed correctly.
    - Confirm tags are applied as expected.
