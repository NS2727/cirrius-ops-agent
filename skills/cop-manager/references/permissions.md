# COP Permissions Model

## Direct Write ([AGENT_NAME] Can Update Immediately)

These sections contain operational data that [AGENT_NAME] maintains as part of normal work:

| Section | What [AGENT_NAME] Can Do |
|---------|-------------------|
| **Conclusions & Recommendations** | Generate and update assessments, status color, recommended actions |
| **Situation Log** | Add timestamped entries for any COP activity |
| **Tasks > mark complete** | Mark tasks as done with completion date |
| **Tasks > add routine** | Add routine/implied tasks that clearly support the mission |
| **RFIs > add findings** | Document research results, update resolution field |
| **RFIs > update status** | Change from open → in-progress → resolved |
| **Key Metrics** | Update values when data is available from MCP tools or research |
| **Running Estimate — Facts** | Add/update verified information with evidence |
| **Running Estimate — Assumptions** | Mark confirmed/invalidated with evidence; add new with rationale |
| **Running Estimate — Constraints** | Update based on evidence; note when relaxed or new |
| **Dependencies** | Update cross-COP links based on project evolution |
| **Rhythms & Habits** (area) | Update cadences when [USER_NAME] establishes or changes routines |
| **Key People** (area) | Add/update people encountered in meetings, tasks, or research |
| **Resources & Links** | Add relevant references discovered during work; remove dead links |

## Propose ([AGENT_NAME] Must Get Approval)

These sections define strategic direction. [AGENT_NAME] proposes changes; [USER_NAME] approves.

| Section | Why Approval Required |
|---------|----------------------|
| **Mission** | Defines the fundamental purpose — only [USER_NAME] changes this |
| **End State / Desired Steady State** | Defines what success looks like — strategic decision |
| **Critical Tasks / Current Priorities** | Changes scope of what matters most |
| **Decision Points** | Upcoming decisions affect planning timeline |

## Propose Protocol

When [AGENT_NAME] wants to change a "propose" section:

1. **Add Situation Log entry** with the proposed change:
   ```
   ### YYYY-MM-DD
   - PROPOSED: [Section] — [description of change and rationale] — *[AGENT_NAME_LOWER]*
   ```

2. **Optionally notify [USER_NAME]** via Slack DM if the change is time-sensitive

3. **Wait for approval** during interactive session or next review cycle

4. **Apply the change** once [USER_NAME] approves, updating `last_updated` and `updated_by`

## Edge Cases

- **Tasks > add significant scope:** If a new task represents significant work or scope change, PROPOSE instead of direct write
- **Multiple section updates:** If an assessment changes Facts AND Assumptions AND Constraints, propose all changes in a single Situation Log entry for [USER_NAME] to review holistically
- **Emergency changes:** If a Decision Point is imminent and [USER_NAME] is unavailable, [AGENT_NAME] may add a Situation Log entry flagged `URGENT` and proceed with the assessment, noting it needs [USER_NAME]'s validation
