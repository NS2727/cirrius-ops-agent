# Attach DOCX to ClickUp Meeting Task (Step 15)

Read `engagement.clickup.meetings_list_id` from the engagement config. If the meeting title matches an engagement with a ClickUp mapping:

## 15a. Find the matching meeting task

Search the Meetings list for a task matching today's meeting:
```
clickup_search:
  keywords: '<MEETING_NAME>'
  filters:
    asset_types: ['task']
    location:
      subcategories: ['<engagement.clickup.meetings_list_id>']
    due_date_from: '<TODAY>'
    due_date_to: '<TODAY>'
```

If no exact match, try a broader search with just the meeting name keywords. If still no match, ask the user whether to skip or provide the task ID.

## 15b. Attach the Meeting Insights DOCX

Construct a direct download URL from the Drive file ID (from Step 6). Do NOT use the shareable/edit URL — ClickUp cannot fetch from `docs.google.com/document/d/.../edit` links.

```
clickup_attach_task_file:
  task_id: '<matched task ID>'
  file_url: 'https://drive.google.com/uc?export=download&id=<drive_file_id>'
  file_name: 'Meeting Insights - {Client} {Meeting Type} - {YYYY-MM-DD}.docx'
```

The `drive_file_id` is the ID returned by `create_drive_file` in Step 6 (not the full URL).

## 15c. Skip conditions

- If `engagement.clickup.meetings_list_id` is empty -> skip silently
- If the ClickUp search finds no matching task -> notify user and skip
- Do not block the rest of the workflow if ClickUp attachment fails
