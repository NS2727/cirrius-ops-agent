# Vault Integration — COP and Task Updates (Steps 11a–11e)

> **Skip condition:** Do not run vault integration for recurring internal standups. Action items and RAIDD items surfaced in standups belong to the engagement they reference — route them to the appropriate engagement COP in a separate targeted pass, not as standup outputs.

After the DOCX is built (and optionally uploaded/posted), integrate meeting outcomes into the vault. **Present all proposed changes for user confirmation before writing.**

## 11a. Resolve target COP

Read `engagement.cop_name` from the loaded engagement config. If empty, ask the user which COP to route to or whether to skip this step.

## 11b. Read existing COP tasks — de-duplication pre-check

Before drafting proposed task additions, read the existing active task list from the target COP:

1. Grep the COP file for `### Active` to locate the section header line number.
2. Read from that line through the next `###` or `## ` heading to extract all open (`- [ ]`) tasks.
3. Build a working list of existing task descriptions (strip Obsidian syntax down to the core description).

Use this list in Step 11c to flag overlap. **Semantic match criteria for tasks:**
- Same assignee AND overlapping subject matter
- A broader existing task that encompasses the new item also counts as a match
- Different wording is fine — match on meaning, not exact text

## 11c. Parse content JSON and draft updates

From the content JSON (`/tmp/meeting_insights_content.json`), map extracted data to COP sections:

| Content JSON field | COP section | What to write |
|-------------------|-------------|---------------|
| `decisions` | Running Estimate > Facts | Each locked decision as a dated fact |
| `raidd` (type: Risk) | Running Estimate > Facts or Constraints | Risks as constraints or flagged facts |
| `raidd` (type: Assumption) | Running Estimate > Assumptions | Each assumption with "If wrong" impact |
| `raidd` (type: Dependency) | Running Estimate > Constraints or Dependencies | Cross-COP or external dependencies |
| `raidd` (type: Issue) | Running Estimate > Constraints | Active issues as constraints |
| `raidd` (type: Decision) | Running Estimate > Facts | Decisions as dated facts |
| `action_items` (user's) | Tasks > Active + Inbox Tasks | User's items in both COP tasks and Inbox Tasks |
| `action_items` (others') | Tasks > Active | As follow-up trackers (e.g., "Follow up: Emily to...") |
| `open_questions` | RFIs | New RFIs with sequential IDs, owner, status: open |

## 11d. Present proposed changes

Display a clear summary of all planned writes, organized by target. **Always include the overlap check before the task list:**

```
**Vault Integration — {COP name}**

**Inbox Tasks** (user's action items):
- [ ] {action item 1} 📅 {due}

**COP — Facts** (new):
- {fact 1}

**COP — Assumptions** (new):
- {assumption} > *If wrong: {impact}*

**COP — Tasks — overlap check:**
⚠️ "{proposed task}" overlaps with existing: "{existing task}" > SKIP, MERGE, or ADD as-is?
✅ "{proposed task}" — no overlap found

**COP — RFIs** (new):
- RFI-XXX-NNN: {question} — {owner}

Confirm to apply these updates?
```

> **Overlap resolution rules:** If user doesn't respond to a flagged overlap, default to SKIP. If user says MERGE, update the existing task description.

## 11e. Apply on confirmation

Once confirmed:
1. Read the target COP file
2. Write all updates to the appropriate sections (all are direct-write per COP permissions)
3. Update COP frontmatter: `last_updated` and `updated_by: {{agent.name}}`
4. Add user's action items to the COP's Active tasks section
5. Add situation log entry citing the meeting as source
6. Log to session scratch
