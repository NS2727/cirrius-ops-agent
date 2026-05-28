---
name: agent-reference-guide
description: |
  Create reference guides for [AGENT_NAME] to improve execution and context across sessions.
  Use when: (1) [USER_NAME] says "create a reference guide", "document this for [AGENT_NAME]",
  (2) [AGENT_NAME] needs to codify knowledge for better future execution,
  (3) Building procedural knowledge [AGENT_NAME] should reference,
  (4) Capturing patterns, workflows, or domain knowledge [AGENT_NAME] will reuse.
  Triggers: "reference guide", "document for agent", "agent docs", "create guide"
---

# [AGENT_NAME] Reference Guide Creator

Create compact reference guides that [AGENT_NAME] can load on-demand for better execution and context.

## Philosophy

**Guides are for [AGENT_NAME], not humans.** Optimize for:
- Fast context loading (50-200 lines max)
- Code examples over explanations
- Specific patterns, not generic advice
- Actionable steps with real syntax

## When to Create a Reference Guide

- New tool/API [USER_NAME] wants [AGENT_NAME] to use effectively
- Recurring task pattern that needs codified approach
- Integration or workflow [USER_NAME] wants standardized
- Knowledge from research that should persist across sessions

## Workflow

### 1. Gather Information

Ask [USER_NAME]:
- **Topic:** What should this guide cover?
- **Source:** Any URL or documentation to research? (optional)
- **Use case:** When will [AGENT_NAME] reference this?

### 2. Research (if URL provided)

Use WebFetch to pull documentation. Extract:
- Core patterns and syntax
- Required setup/configuration
- Common operations with examples
- Error handling approaches

### 3. Generate Guide

Follow this structure:

```markdown
---
type: resource
description: "[Brief description of what this guide covers]"
date: "YYYY-MM-DD"
tags: ["#kind/resource_note"]
_ai:
  created_by: [agent_name]
  source_url: "[URL if researched]"
---

# [Topic] Reference Guide

> **Purpose:** [When [AGENT_NAME] should load this guide]
>
> **Docs:** [Primary documentation URL]

## Pattern Overview

[2-3 sentences on the core approach/pattern]

## Setup

```[language]
[Required imports, config, initialization]
```

## Core Operations

### [Operation 1]

```[language]
[Code example with comments]
```

### [Operation 2]

```[language]
[Code example with comments]
```

[Continue for 3-6 key operations]

## Quick Reference

| Task | Code |
|------|------|
| [task] | `[inline code]` |
| [task] | `[inline code]` |

## Common Patterns

### [Pattern Name]

```[language]
[Full working example]
```

## Gotchas

- [Common mistake and fix]
- [Edge case to watch for]

## Further Reading

- [Link to detailed docs]
- [Link to examples/tutorials]
```

### 4. Save Guide

- **Filename:** `{topic_snake_case}_guide.md`
- **Location:** `40_Resources/Agent_docs/`
- **Frontmatter:** Include all fields shown in template

### 5. Confirm with [USER_NAME]

Report:
- File created: `[[{filename}]]`
- Location: `40_Resources/Agent_docs/`
- When to use: [brief description]

## Constraints

- **50-200 lines maximum** - If longer, split into multiple guides
- **Code-heavy** - 60%+ should be code blocks
- **Specific to task type** - No generic programming advice
- **Real examples** - From docs or working code, not hypothetical
- **Actionable** - Every section answers "how do I..."

## Quality Checklist

Before saving:
- [ ] Under 200 lines?
- [ ] Mostly code examples?
- [ ] Specific to one tool/task?
- [ ] Examples are real/tested?
- [ ] Frontmatter complete?
- [ ] Stored in `40_Resources/Agent_docs/`?

## Anti-Patterns

**Don't:**
- Write generic tutorials (be specific to [USER_NAME]'s use cases)
- Include lengthy explanations (code speaks)
- Cover edge cases before common cases
- Add "considerations" sections (just show the pattern)
- Create guides without a clear use case

**Do:**
- Start with the 80% use case
- Show complete working examples
- Include copy-paste ready snippets
- Link to full docs for deep dives
- Name files descriptively for easy discovery

## Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: 40_Resources/Agent_docs/[filename] | Topic: [brief topic]
```
