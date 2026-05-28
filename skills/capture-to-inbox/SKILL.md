---
name: capture-to-inbox
description: |
  Fast capture of tasks and thoughts to [USER_NAME]'s Inbox Tasks without template overhead.
  Use when: (1) [USER_NAME] says "capture this", "quick note", "add to inbox",
  (2) [USER_NAME] says "remind me to...", "I need to...", "don't let me forget...",
  (3) [USER_NAME] provides a freeform task without specifying a destination.
triggers: ["capture this", "quick note", "add to inbox", "remind me to", "don't let me forget", "I need to"]
---

# Capture to Inbox

Fast capture of tasks and thoughts to [USER_NAME]'s Inbox Tasks without template overhead.

## Triggers

Use this skill when:
- User says "capture this", "quick note", "add to inbox"
- User says "remind me to...", "I need to...", "don't let me forget..."
- User provides a freeform task without specifying a destination

## Context

**Target File:** `00_INBOX/Inbox Tasks.md`

**Task Format:** `- [ ] {task description} 📅 {due date if mentioned} {tags if relevant}`

**Available Tags:**
- `#10min` — quick task
- `#top3` — high priority
- `#role/[your_role]`, `#role/[role_2]`, etc. — role context

**Areas (for context detection):**
Read Area IDs from `10_Command Center/Vault Index.md` at runtime for context detection.

## Process

1. **Parse the input**
   - Extract the core task/thought
   - Detect any mentioned due date (today, tomorrow, Friday, specific date)
   - Detect any area/role context
   - Detect urgency indicators (ASAP, urgent, quick)

2. **Format the task**
   - Start with `- [ ]`
   - Keep description concise but complete
   - Add `📅 YYYY-MM-DD` if due date mentioned or implied
   - Add `#10min` if user indicates it's quick
   - Add `#top3` if user indicates high priority
   - Add role tag only if explicitly relevant

3. **Append to Inbox Tasks**
   - Add the new task after the `---` separator line (after the tip)
   - Place at the TOP of the task list (newest first)
   - Preserve existing tasks

4. **Confirm capture**

## Examples

**Input:** "Capture: call mom about birthday"
**Output:** `- [ ] Call mom about birthday`

**Input:** "Quick note - need to review the SOW by Friday"
**Output:** `- [ ] Review SOW 📅 2026-02-07`

**Input:** "Remind me to send invoice to client, it's urgent"
**Output:** `- [ ] Send invoice to client #top3`

**Input:** "Don't let me forget - 10 min task - email John about meeting"
**Output:** `- [ ] Email John about meeting #10min`

## Output Format

After capturing, respond briefly:

```
✅ Captured to Inbox: "{task summary}"
```

If due date was added:
```
✅ Captured to Inbox: "{task summary}" (due {date})
```

Keep confirmation to one line — this is meant to be fast.

## Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Captured to inbox: [task summary]
```
