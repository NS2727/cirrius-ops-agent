# Session Logging Convention

Shared logging protocol used by all skills that create, modify, or complete work. This document is the canonical source for session-logging format, types, and rules.

**Log file location:** `50_Log/Session Scratch/session-scratch.md`

---

## Purpose

Session logging provides cross-session continuity, memory compaction input, and friction tracking. Every skill that produces output or completes a task must log to session-scratch as a final step.

---

## Format

```
[YYYY-MM-DD HH:MM] [TYPE] (Actor) Description | Optional context
```

- **Date/time:** ISO format, 24-hour clock, local timezone
- **Type:** One of the types below
- **Actor:** `[AGENT_NAME]` or `[USER_NAME]`
- **Description:** Brief, specific action or observation
- **Context:** Optional — add when the description alone is ambiguous

---

## Types

| Type | When to Use |
|------|-------------|
| `ACTION` | Task completed, file created/modified |
| `DECISION` | Decision made by [USER_NAME] or [AGENT_NAME] |
| `PREFERENCE` | User preference learned |
| `FRICTION` | 3+ steps that could be 1 with better tooling |
| `PATTERN` | Same request 2+ times across sessions |
| `GAP` | Had to use workaround or couldn't complete |
| `IDEA` | New skill, command, MCP, or workflow idea |

---

## Examples

```
[2026-02-04 10:15] ACTION ([AGENT_NAME]) Created: 20_Projects/COP - New Project.md
[2026-02-04 10:30] DECISION ([USER_NAME]) Selected Google Workspace MCP over separate servers
[2026-02-04 14:30] PREFERENCE [USER_NAME] wants standup to exclude personal/family items
[2026-02-04 16:00] FRICTION Calendar lookup required 5 screenshots | Google Workspace MCP would fix
```

---

## Do-Not-Log Rules

- Read operations (unless leading to a decision)
- Minor edits within a larger task (log task completion instead)
- Items already logged this session
- Minor inconveniences, one-off edge cases, routine operations

---

## Skill Integration

Skills reference this convention instead of duplicating the logging block inline. In your SKILL.md, replace any inline session-logging instructions with:

1. A convention reference linking to this file
2. A skill-specific ACTION template showing the exact log line the skill should produce

**Example integration in a SKILL.md:**

```markdown
Log per [session-logging convention](./../_conventions/session-logging.md).

**Skill-specific ACTION template:**
- `[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: {output_file_path}`
```

For skills that produce multiple logged outputs (e.g., file creation + publish), list each ACTION template on its own line.

---

## Guardrails

- Log **immediately after** the action, not batched at the end of a session
- Use the exact format string — do not improvise variations
- Every skill that creates, modifies, or completes work **must** log as a final step
- The session-scratch file is append-only during a session; never truncate or rewrite prior entries
