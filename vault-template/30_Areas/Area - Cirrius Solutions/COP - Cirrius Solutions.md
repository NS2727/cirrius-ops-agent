---
type: cop
domain: area
status: active
primary_role: "${CIRRIUS_ROLE_TAG}"
created: "{{date}}"
last_updated: "{{date}}"
updated_by: "${AGENT_NAME_LOWERCASE}"
review_cycle: weekly
tags:
  - "#role/${CIRRIUS_ROLE_TAG}"
_ai:
  created_by: "${AGENT_NAME_LOWERCASE}"
---

# COP: Cirrius Solutions

## Mission

Manage and optimize Cirrius Solutions consulting delivery across all active engagements. Ensure delivery health, client satisfaction, and team utilization remain within target thresholds. Serve as ${AGENT_NAME}'s primary lens for engagement management — surfacing risks early, tracking commitments, and maintaining situational awareness across the Cirrius portfolio.

## Desired Steady State

The conditions that indicate this area is healthy and well-managed. These are ongoing, not completion criteria.

- All active engagements have current COPs with weekly situation log entries
- Delivery milestones are on track with no unresolved blockers older than 5 business days
- Client satisfaction (CSAT) scores remain at or above target threshold
- Team utilization is balanced — no sustained over- or under-allocation
- RAIDD logs are current and reviewed at each engagement cadence

## Rhythms & Habits

Regular cadences that maintain this area's health.

- **Weekly:** Weekly engagement status reports, team utilization review, RAIDD log triage
- **Biweekly:** Client retrospectives, delivery health check across all engagements
- **Monthly:** Portfolio review — milestone adherence, budget burn, forecast accuracy
- **Quarterly:** Client satisfaction survey, engagement profitability analysis, process improvement review

## Key People

| Person | Role/Relationship | Notes |
|--------|-------------------|-------|
| ${USER_NAME} | Engagement Manager | Primary owner of delivery outcomes |
| ${AGENT_NAME} | Agentic Coworker | Maintains COPs, surfaces risks, prepares status artifacts |

## Key Metrics

Quantitative indicators of area health. Updated at review cadence.

| Metric | Current | Target | Trend | As Of |
|--------|---------|--------|-------|-------|
| Team Utilization (%) | — | 75-85% | — | — |
| Client Satisfaction (CSAT) | — | ≥ 4.5/5 | — | — |
| Milestone Adherence (%) | — | ≥ 90% | — | — |
| Open RAIDD Items | — | < 10 across portfolio | — | — |
| Budget Burn vs. Plan (%) | — | 95-105% | — | — |

## Conclusions & Recommendations

{{${AGENT_NAME}'s synthesized assessment of area health. Should answer: Is this area in steady state? What needs attention? Any emerging risks?}}

> **Last assessed:** — by ${AGENT_NAME_LOWERCASE}
> **Overall health:** {{green|amber|red}}
> **Recommendation:** {{actionable next step}}

## Current Priorities

The 3-5 things that need attention right now. These rotate as the area evolves.

| # | Priority | Owner | Status | Notes |
|---|----------|-------|--------|-------|
| 1 | {{priority}} | {{owner}} | {{status}} | {{notes}} |

## Decision Points

| Date | Decision/Event | Impact If Missed | Owner |
|------|---------------|-----------------|-------|
| {{date}} | {{description}} | {{consequence}} | {{owner}} |

## Running Estimate

### Facts
- Cirrius Solutions delivers Salesforce, Anthropic, and OpenAI implementation projects
- Each engagement has its own COP under 20_Projects/

### Assumptions
- Engagement COPs are kept current by ${AGENT_NAME} and ${USER_NAME} → *If wrong: delivery risks go undetected until client escalation*
- Standard cadences (weekly status, biweekly retros) are sufficient for engagement oversight → *If wrong: increase cadence for at-risk engagements*

### Constraints
- ${USER_NAME} is the sole delivery owner — ${AGENT_NAME} supports but does not make client-facing commitments
- All client-visible artifacts require ${USER_NAME} review before distribution

### Capabilities
- ${AGENT_NAME} can synthesize status from ClickUp, Google Calendar, and vault COPs
- Automated weekly status report generation via weekly-status-report skill

### Limitations
- ${AGENT_NAME} cannot attend client meetings directly — depends on meeting notes and transcripts for context

## RFIs

| ID | Question | Owner | Method | Status | Resolution |
|----|----------|-------|--------|--------|------------|
| RFI-001 | {{question}} | {{[USER_NAME_LOWER]\|${AGENT_NAME_LOWERCASE}}} | {{method}} | {{open\|in-progress\|resolved}} | {{answer}} |

## Dependencies

| Direction | COP | Nature of Dependency |
|-----------|-----|---------------------|
| affects | [[COP - {{Engagement Name}}]] | Delivery health of individual engagements rolls up to this area |

## Tasks

### Active
- [ ] {{task}} #role/${CIRRIUS_ROLE_TAG} 📅 {{due date}}

### Completed
- [x] {{task}} ✅ {{completion date}}

## Resources & Links

- [[Vault SOPs]] — Operating procedures and conventions
- [[My Mission Document]] — ${USER_NAME}'s mission and values alignment

## Situation Log

### {{date}}
- {{update}} — *${AGENT_NAME_LOWERCASE}*
