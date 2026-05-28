---
type: cop
domain: project
status: active
area: "{{area}}"
primary_role: "{{role}}"
created: "{{date}}"
last_updated: "{{date}}"
updated_by: "{{[USER_NAME_LOWER]|[AGENT_NAME_LOWER]}}"
review_cycle: weekly
priority: "{{high|medium|low}}"
due: "{{due_date}}"
tags: []
_ai:
  created_by: "{{human|[AGENT_NAME_LOWER]}}"
---

# COP: {{Project Name}}

## Conclusions & Recommendations

{{[AGENT_NAME]'s synthesized assessment of project status. Updated after each review cycle or significant change. Should answer: Are we on track? What should we do next? What's the biggest risk right now?}}

> **Last assessed:** {{date}} by {{[USER_NAME_LOWER]|[AGENT_NAME_LOWER]}}
> **Overall status:** {{green|amber|red}}
> **Recommendation:** {{actionable next step}}

## Mission

{{One sentence. Who is doing what, by when, and why. Should pass the "can [AGENT_NAME] evaluate any action against this?" test.}}

## End State

What does "done" look like? Concrete, observable conditions that define mission success.

- [ ] {{Observable condition 1}}
- [ ] {{Observable condition 2}}
- [ ] {{Observable condition 3}}

## Critical Tasks

The 3-5 things that MUST happen for mission success. These are essential tasks (epics), not individual work items.

| # | Critical Task | Owner | Status | Target Date | Notes |
|---|--------------|-------|--------|-------------|-------|
| 1 | {{task}} | {{owner}} | {{not-started\|in-progress\|blocked\|complete}} | {{date}} | {{notes}} |

## Decision Points

Upcoming dates requiring decisions or where external dependencies land.

| Date | Decision/Event | Impact If Missed | Owner |
|------|---------------|-----------------|-------|
| {{date}} | {{description}} | {{consequence}} | {{owner}} |

## Running Estimate

### Facts
Verified, ground-truth information relevant to this project.
- {{fact}}

### Assumptions
Believed true but not yet confirmed. Each assumption carries associated risk.
- {{assumption}} → *If wrong: {{impact}}*

### Constraints
Non-negotiables. Things we MUST do or CANNOT do regardless of how the project evolves.
- {{constraint}}

### Capabilities
Resources, skills, tools, and advantages available to this project.
- {{capability}}

### Limitations
Gaps, weaknesses, and things we currently cannot do.
- {{limitation}}

## RFIs

Open questions that need answers to reduce uncertainty. RFIs can be worked by [USER_NAME] or assigned to [AGENT_NAME].

| ID | Question | Owner | Method | Status | Resolution |
|----|----------|-------|--------|--------|------------|
| RFI-001 | {{question}} | {{[USER_NAME_LOWER]\|[AGENT_NAME_LOWER]}} | {{how to find answer}} | {{open\|in-progress\|resolved}} | {{answer if resolved}} |

## Dependencies

Links to other COPs this project affects or depends on.

| Direction | COP | Nature of Dependency |
|-----------|-----|---------------------|
| depends-on | [[COP - {{Name}}]] | {{description}} |
| affects | [[COP - {{Name}}]] | {{description}} |

## Tasks

Active work items for this project. Tasks assigned to [AGENT_NAME] are copied to [[[AGENT_NAME] Tasks]].

### Active
- [ ] {{task description}} #role/{{role}} 📅 {{due date}}

### Completed
- [x] {{task description}} ✅ {{completion date}}

## Resources & Links

- {{internal reference or external link}}

## Situation Log

Reverse chronological. Brief updates that change the picture. Timestamped entries from either [USER_NAME] or [AGENT_NAME].

### {{date}}
- {{update}} — *{{[USER_NAME_LOWER]|[AGENT_NAME_LOWER]}}*
