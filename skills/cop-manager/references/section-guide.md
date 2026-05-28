# COP Section Guide

Reference for writing effective COP content. Each section has a specific purpose — respect the boundaries.

---

## Mission

**One sentence.** Who is doing what, by when (if project), and why.

**Test:** Can [AGENT_NAME] evaluate any proposed action against this statement and determine if it advances the mission?

**Good:** "[USER_NAME] (as [CIRRIUS_ROLE]) will [achieve specific outcome] by [deadline], [establishing/enabling specific impact]."

**Bad:** "Make the AI Agent Lab successful." (Too vague — can't evaluate actions against it)

**Bad:** "Complete all tasks related to the AI Agent Lab project including training, architecture, internal builds, collateral, and customer acquisition." (That's a task list, not a mission)

---

## End State (Project COP)

Observable conditions that define "done." Use checkboxes — these get checked off as conditions are met.

**Good:**
- [ ] Signed SOW with first paying customer
- [ ] Sustainable gross margin documented for Q2 funding
- [ ] Repeatable agent development blueprint documented
- [ ] Pipeline of 3+ qualified opportunities established

**Bad:**
- [ ] Project completed successfully (Not observable)
- [ ] Stakeholders are happy (Not measurable)

---

## Desired Steady State (Area COP)

Ongoing conditions indicating health. These are never "done" — they're maintained.

**Good:**
- Revenue above $8M ARR with growth trajectory
- Employee retention above 90%
- Weekly 1-on-1s with all direct reports current

**Bad:**
- Business is doing well (Not specific)
- Clients are satisfied (Not measurable)

---

## Conclusions & Recommendations

**Lead with the answer, not the homework.** If 2+4+3=9, give the commander 9 — not 2, 4, and 3.

Format:
```
> **Last assessed:** 2026-02-06 by [AGENT_NAME_LOWER]
> **Overall status:** amber
> **Recommendation:** Schedule Q1 pipeline review with [stakeholder] by Feb 15. Two milestones are overdue and need revised timelines.
```

Then 2-3 sentences of synthesis explaining WHY.

**Good:** "[Project name] is at amber status. M1 and M2 are both overdue. However, the internal build is progressing well and could recover the timeline if M3 completes by [date]. The primary risk is [specific risk] — recommend [specific action] in parallel with [current work]."

**Bad:** "Here are the current statuses: M1 is overdue. M2 is overdue. M3 is in progress. M4 hasn't started. M5 hasn't started." (That's data, not synthesis)

---

## Critical Tasks / Current Priorities

**3-5 items maximum.** These are essential tasks (epics), not individual work items.

**Critical Task test:** If this doesn't happen, can the mission still succeed? If yes, it's not critical.

**Current Priority test:** Is this one of the top things needing attention right NOW in this area?

Use the table format with Owner, Status, Target Date, and Notes columns.

---

## Running Estimate

### Facts
Ground-truth, verified information. Things you KNOW to be true.
- "[Specific verifiable data point about your organization]"
- "[Technical fact about your systems or tools]"

### Assumptions
Believed true but NOT verified. Always include the risk.
- "Claude Agent SDK will remain stable through Q2 2026" → *If wrong: Architecture rework needed, 2-3 week delay*
- "Target clients will have budget authority for AI pilots" → *If wrong: Need to escalate to C-suite or find different targets*

### Constraints
Non-negotiables. MUST do or CANNOT do.
- "Must use Cirrius GitHub org for all repos"
- "Budget capped at $X for Q1"
- "Cannot share customer data outside approved systems"

### Capabilities
Resources, tools, people, advantages available.
- "Team includes 3 developers with Claude SDK experience"
- "Existing Salesforce Connected App with required scopes"

### Limitations
What you currently CANNOT do. Gaps and weaknesses.
- "No dedicated QA resource for agent testing"
- "No Google Workspace MCP — calendar access requires Chrome plugin"

---

## RFIs

**RFI ID Convention:** `RFI-{COP-shortname}-{NNN}`

Examples:
- `RFI-AILAB-001` for AI Agent Lab COP
- `RFI-CIRR-001` for Cirrius Area COP
- `RFI-[AREA]-001` for other Area COPs

**Method field:** How to find the answer. Be specific.
- "Web research on Salesforce API rate limits"
- "Ask [person] during next 1-on-1"
- "Review QuickBooks API docs at developer.intuit.com"
- "Check Harvest API for budget endpoint"

**Status values:** open | in-progress | resolved

---

## Decision Points

Calendar-forward items that require a decision or represent an external dependency landing.

Include: **Impact If Missed** — forces thinking about consequences, not just dates.

**Good:**
| 2026-03-01 | Go/no-go on customer pilot pricing | Delays M5 by 2+ weeks; compressed Q1 close | [USER_NAME] |

**Bad:**
| March | Decide stuff | Bad | [USER_NAME] |

---

## Dependencies

Cross-COP links. Every dependency should be bidirectional: if COP-A depends on COP-B, COP-B should show it affects COP-A.

| Direction | COP | Nature of Dependency |
|-----------|-----|---------------------|
| depends-on | [[COP - Cirrius Ops Agent 2026]] | AI Agent Lab demo relies on Ops Agent as proof of capability |
| affects | [[COP - Cirrius]] | First customer revenue impacts area-level financials |

---

## Rhythms & Habits (Area COP Only)

Regular cadences that maintain area health. Helps [AGENT_NAME] check whether [USER_NAME] is maintaining their commitments.

**Good:**
- **Weekly:** 1-on-1s with direct reports, team standup
- **Monthly:** Client review calls, pipeline review with [leadership]
- **Yearly:** Annual planning offsite, compensation reviews

---

## Key People (Area COP Only)

People associated with this area. Use the table format with Person, Role/Relationship, and Notes.

This complements the People Registry in Vault Index — the COP version is area-scoped and includes context relevant to THIS area specifically.

---

## Resources & Links (Both COP Types)

Internal references (wiki-links) and external links relevant to this COP. Keep it curated — only items actively referenced.

**Good:**
- [[Cirrius Ops Agent 2026 - Quarterly Plan]]
- ClickUp API Docs: https://clickup.com/api
- RAISE Vision Document (draft): [[RAISE Vision 2026 - DRAFT SECTION UPDATES]]

---

## Situation Log

**Reverse chronological.** Most recent first.

**Format:**
```
### 2026-02-06
- Completed M1 training certification for all 3 developers — *[USER_NAME_LOWER]*
- PROPOSED: Update Assumption A3 — SDK stability confirmed through Q3 per Anthropic roadmap — *[AGENT_NAME_LOWER]*
- Assessment updated: status changed from red to amber based on M1 completion — *[AGENT_NAME_LOWER]*
```

**Keep last 90 days in the COP.** Archive older entries during quarterly cleanup.

**PROPOSED prefix:** Used when [AGENT_NAME] wants to change a "propose" section. [USER_NAME] reviews and approves.
