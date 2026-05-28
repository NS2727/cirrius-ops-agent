# RACI Matrix Template

**ClickUp Page ID:** 8cqa3a2-143957  
**Parent:** Pre-Kickoff Templates (8cqa3a2-129377)

## Template

Google Sheet: https://docs.google.com/spreadsheets/d/1QDKqrY0aj6eo-QPO_WdPecUdpM0sDDt2YTPJ8XiSqLc/edit?gid=1620077145#gid=1620077145

## How to Complete

Follow these steps to customize the `[Project] - RACI Matrix` for a specific project:

1. **Duplicate the template file (do not edit the master).**
   - In Google Drive, right-click the RACI template → **Make a copy**.
   - Rename using the project naming convention (example): **`[Customer] - [Project] - RACI Matrix - YYYY Q#`**.
   - Move the copy into the project's Drive folder.

2. **Open the copied sheet and confirm you're on the correct tab.**
   - Worksheet name in the template: **`Project - RACI Matrix`**.
   - Confirm you are editing the copied version (not the master).

3. **Update the Project name (title area).**
   - Locate the title cell at the top-left (header band).
   - Replace the placeholder **`[Project]`** with the actual **Project Name**.
   - Keep the header band layout intact.

4. **Update the Customer logo area (header band).**
   - Locate the top-right header area where the placeholder **`[Customer Logo]`** appears.
   - Insert via **Insert → Image → Image in cell** (or "over cells" per your team standard).
   - Keep the logo inside the header band.

5. **Understand the sheet structure before editing content.**
   - **Row 3** = column headers
     - **A3:** `Requirement / Work Item`
     - **B3–F3:** Cirrius role headers (internal delivery roles)
     - **G3–L3:** Customer/other role headers (external or shared roles)
   - **Rows 4–15** = working RACI grid (default work-item rows).
   - **Rows 16–20** = RACI definitions/legend (reference only).

6. **Update role headers (Row 3) to match this project's stakeholder titles.**
   - Edit **B3:L3** to reflect actual project roles/titles.
   - Maintain readability: use line breaks in headers where needed (Ctrl+Enter / Cmd+Enter in Google Sheets).
   - Keep the internal vs Customer grouping intact.

7. **Populate the work items list (Column A).**
   - Replace placeholders with your project's work items in **A4:A15** (one item per row).
   - Use short, clear work-item names.
   - Keep the legend rows (16–20) untouched.

8. **Use the RACI dropdowns correctly (assignment cells).**
   - The assignment area is **B4:L15**.
   - Enter values **only** via the dropdown to maintain consistency:
     - `Responsible`
     - `Accountable`
     - `Consulted`
     - `Informed`

9. **Correct the dropdown typo in Column G (do this immediately in your copy).**
   - In the template, **G4:G15** uses a misspelled dropdown value: **`Reponsible`** (missing "s").
   - Fix it so reporting/filters remain consistent:
     - Select **G4:G15** → **Data → Data validation**
     - Update the list to exactly: **Responsible, Accountable, Consulted, Informed**
   - Spot-check that **B4:F15** and **H4:L15** also use the correct list.

10. **If you need more (or fewer) work-item rows, extend the matrix safely.**
    - **Add rows:** Insert new rows **between rows 15 and 16** (so the legend stays at the bottom).
    - **After inserting rows, extend the dropdown validation ranges** to include the new rows (columns B through L).
    - **Preserve the vertical thick borders** that frame the role blocks.
    - **If you remove rows:** Ensure the validation ranges don't point to deleted rows.

11. **Preserve the visual grouping borders (critical for readability).**
    - The matrix uses thick borders consistently across the working rows (4–15):
      - **Column B cells** have a **thick left border** (left edge of Cirrius role block).
      - **Column F cells** have a **thick right border** (right edge of Cirrius role block).
      - **Column G cells** have a **thick left border** (left edge of Customer/other role block).
      - **Column L cells** have a **thick right border** (right edge of Customer/other role block).
    - If you add/remove/reorder role columns, **reapply these thick borders to the new "block edges"**.

12. **If you add or remove role columns, update both headers and validations.**
    - Insert/delete columns as needed (typically within B–L).
    - Copy formatting from an existing role column.
    - Update Data validation ranges so every assignment cell has the same list: **Responsible / Accountable / Consulted / Informed**.
    - Recreate the thick border split between internal vs Customer role groups.

13. **Do not add formulas — there are none in this template.**
    - The sheet "functions" through **data validation dropdowns**, **formatting**, and **freeze behavior**.

14. **Confirm the freeze behavior is still correct after edits.**
    - Keep **Column A** frozen while you scroll horizontally through roles.
    - In Google Sheets: **View → Freeze → 1 column**.

15. **Final QA before you share/use it in the project.**
    - Spot-check 2–3 work-item rows to confirm every RACI cell shows the dropdown.
    - Confirm no typos in role headers and the **Column G dropdown** is corrected.
    - Confirm the legend (Rows 16–20) remains intact and readable.
