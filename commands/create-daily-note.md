---
description: "Generate today's daily note from template"
---

# /create-daily-note

Generate a daily note from template for the specified date.

## Target Date: $ARGUMENTS

If no date provided, use today's date.

## Context (INPUT)

**Daily Note Template:** `plugin/skills/daily-note/template.md`
**Daily Note Location:** `50_Log/Daily Notes/`

**Naming Convention:** `YYYY-MM-DD - Daily Note.md`

## Process (PROCESS)

1. **Determine the target date**
   - If `$ARGUMENTS` contains a date (YYYY-MM-DD format), use that date
   - If `$ARGUMENTS` is empty or "today", use today's date
   - If `$ARGUMENTS` is "tomorrow", use tomorrow's date

2. **Check if daily note already exists**
   - Look for `50_Log/Daily Notes/{date} - Daily Note.md`
   - If it exists, notify user and stop

3. **Read the Daily Note Template**
   - Read `plugin/skills/daily-note/template.md`
   - Replace all template variables:
     - `{{date:YYYY-MM-DD}}` → target date
     - `{{date+7d:YYYY-MM-DD}}` → target date + 7 days

4. **Create the Daily Note**
   - Write to `50_Log/Daily Notes/{YYYY-MM-DD} - Daily Note.md`

5. **Surface COP Alerts**
   - Scan all COP frontmatter for Decision Points due today or tomorrow
   - Check for red/amber status COPs
   - Check for open RFIs assigned to [USER_NAME]
   - If any alerts found, add them to today's daily note under `## 📝 Notes / Log`:
     ```
     **COP Alerts:**
     - [COP Name]: Decision Point due [date] — [description]
     - [COP Name]: [red/amber] status — [top recommendation]
     ```

## Output Format (OUTPUT)

Report completion:

```
**Daily Note Created**

Date: {YYYY-MM-DD}
File: `50_Log/Daily Notes/{YYYY-MM-DD} - Daily Note.md`

Ready for your day.
```

If note already existed:
```
**Note Already Exists**

`50_Log/Daily Notes/{date} - Daily Note.md` already exists. No changes made.
```
