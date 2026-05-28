---
type: cop
domain: area
status: active
primary_role: "{{role}}"
created: "{{date}}"
last_updated: "{{date}}"
updated_by: "{{[USER_NAME_LOWER]|[AGENT_NAME_LOWER]}}"
review_cycle: weekly
tags: []
_ai:
  created_by: "{{human|[AGENT_NAME_LOWER]}}"
---

# COP: {{Area Name}}

## Conclusions & Recommendations

{{[AGENT_NAME]'s synthesized assessment of area health. Should answer: Is this area in steady state? What needs attention? Any emerging risks?}}

> **Last assessed:** {{date}} by {{[USER_NAME_LOWER]|[AGENT_NAME_LOWER]}}
> **Overall health:** {{green|amber|red}}
> **Recommendation:** {{actionable next step}}

## Mission

{{Ongoing purpose of this area. Why does this domain exist in [USER_NAME]'s life and what does good management look like?}}

## Desired Steady State

The conditions that indicate this area is healthy and well-managed. These are ongoing, not completion criteria.

- {{Condition 1}}
- {{Condition 2}}
- {{Condition 3}}

## Rhythms & Habits

Regular cadences that maintain this area's health.

- **Weekly:** {{weekly rhythms}}
- **Monthly:** {{monthly rhythms}}
- **Yearly:** {{yearly rhythms}}

## Key People

| Person | Role/Relationship | Notes |
|--------|-------------------|-------|
| {{name}} | {{role}} | {{context}} |

## Key Metrics

Quantitative indicators of area health. Updated at review cadence.

| Metric | Current | Target | Trend | As Of |
|--------|---------|--------|-------|-------|
| {{metric}} | {{value}} | {{target}} | {{trend}} | {{date}} |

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
- {{fact}}

### Assumptions
- {{assumption}} → *If wrong: {{impact}}*

### Constraints
- {{constraint}}

### Capabilities
- {{capability}}

### Limitations
- {{limitation}}

## RFIs

| ID | Question | Owner | Method | Status | Resolution |
|----|----------|-------|--------|--------|------------|
| RFI-001 | {{question}} | {{[USER_NAME_LOWER]\|[AGENT_NAME_LOWER]}} | {{method}} | {{open\|in-progress\|resolved}} | {{answer}} |

## Dependencies

| Direction | COP | Nature of Dependency |
|-----------|-----|---------------------|
| depends-on | [[COP - {{Name}}]] | {{description}} |
| affects | [[COP - {{Name}}]] | {{description}} |

## Tasks

### Active
- [ ] {{task}} #role/{{role}} 📅 {{due date}}

### Completed
- [x] {{task}} ✅ {{completion date}}

## Resources & Links

- {{internal reference or external link}}

## Situation Log

### {{date}}
- {{update}} — *{{[USER_NAME_LOWER]|[AGENT_NAME_LOWER]}}*
