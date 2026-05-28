# Team Utilization Tracker

**ClickUp Page ID:** 8cqa3a2-148977  
**Parent:** General PM Templates (8cqa3a2-148957)

## Template

Google Sheet: https://docs.google.com/spreadsheets/d/1rGfwynLGVCL5bWZdPusYROv35fixAmqSDyOWNSAGowU/edit?gid=1059593071#gid=1059593071

## Instructions

Use this checklist every time you duplicate the Google Sheet template so the Harvest sync works correctly.

**Important:** You are safe to ignore the "Add series to start..." message displayed on the gauge charts on the `MONTHLY` tab — do not attempt to fix / adjust them! The charts will automatically update and visualize correctly when data is populated in the sheet.

---

## 1) Duplicate the template
1. In Google Drive, right-click the template Google Sheet.
2. Select **Make a copy**.
3. Rename the copied file for the team (example: **Delta - Utilization Tracker**).

---

## 2) Update/confirm team member tabs

In the copied sheet, create or rename tabs using this exact pattern:
- **Harvest - [Name]**

Examples:
- `Harvest - William`
- `Harvest - Alex`

Rules:
- The tab name must start with **Harvest -**
- The name after the dash should match the person's **Harvest first name** (the script matches first name first).
- If a tab doesn't match a Harvest user, the script will skip it.

---

## 3) Confirm each team member tab has the correct column headers

Each `Harvest - <Name>` tab must have these headers in **row 1**, left-to-right:
1. Entry ID
2. Date
3. Hours
4. Billable
5. Project
6. Task
7. Notes
8. First Name
9. Last Name
10. External Reference URL

Notes:
- **Entry ID must be column A** (this is how duplicates are prevented).
- **Billable** must be immediately to the right of **Hours**, which matches the script.

---

## 4) Open the Apps Script attached to the copied sheet

1. In the copied Google Sheet, go to **Extensions → Apps Script**.
2. Confirm you see the script project with the functions:
   - `setHarvestCredentials()`
   - `installDailyTrigger()`
   - `runNightlyHarvestSync()`

---

## 5) Set Harvest credentials for THIS copy (required per duplicate)

The template script uses **Script Properties** for these keys:
- `HARVEST_ACCESS_TOKEN`
- `HARVEST_ACCOUNT_ID`
- `HARVEST_USER_AGENT`

In the template-ready version, you **do not** paste credentials into the code. Instead, you run `setHarvestCredentials()` and it will **prompt you** for the values.

### 5A) Run the credentials setup
1. In Apps Script, select **`setHarvestCredentials`** from the function dropdown.
2. Click **Run**.
3. Approve permissions if prompted.
4. When prompted, paste/enter:
   - **Harvest Personal Access Token**
   - **Harvest Account ID**
   - **User-Agent** (use an email or team label)
5. You should see a confirmation message that credentials were saved.

### 5B) Verify Script Properties were saved (optional but recommended)
1. In Apps Script, open **Project Settings** (gear icon).
2. Scroll to **Script properties**.
3. Confirm the values exist for `HARVEST_ACCESS_TOKEN`, `HARVEST_ACCOUNT_ID`, `HARVEST_USER_AGENT`.

---

## 6) Install the nightly trigger for THIS copy (required per duplicate)

Assume triggers do **not** carry over reliably from a duplicated sheet.

1. In Apps Script, select **`installDailyTrigger`** from the function dropdown.
2. Click **Run**.
3. Approve permissions if prompted.
4. Confirm the trigger exists:
   - Left sidebar → **Triggers** (clock icon)
   - You should see a trigger for **`runNightlyHarvestSync`** scheduled daily around **12:30am**.

Notes:
- Google time-based triggers are approximate (often within ~15 minutes of the target time).

---

## 7) Run a one-time manual sync to validate everything

1. In Apps Script, select **`runNightlyHarvestSync`**.
2. Click **Run**.
3. Go back to the Google Sheet and confirm:
   - Rows populate in each `Harvest - <Name>` tab
   - Column A has **Entry ID** values
   - Column D has **Billable** values
   - Data is sorted by **Date** (then Entry ID)

---

## 8) If something doesn't populate (quick troubleshooting)

Use Apps Script logs to see exactly what happened:
1. Apps Script → Left sidebar → **Executions**
2. Open the most recent run
3. Review logs/errors

Common causes:
- Tab name doesn't match a Harvest user's first name (example: `Harvest - Will` but Harvest user is `William`).
- Harvest token/account ID missing or invalid (often shows as a 401 `invalid_token`).
- The user has no time entries for the current year.

---

## What must be updated each time you duplicate

- **Team member tabs**: ensure correct names (`Harvest - <FirstName>`)
- **Credentials**: verify Script Properties exist; update if needed
- **Trigger**: run `installDailyTrigger()` in the copied sheet
- **Validation**: run `runNightlyHarvestSync()` once manually
