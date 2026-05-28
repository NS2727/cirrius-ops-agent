# Relevance Check — Prompt Specification

Reference document for vault-prune's LLM relevance check (Step 3). This is NOT a convention — it's a skill-specific reference loaded by vault-prune during execution.

---

## Purpose

Determine whether a candidate file past its retention window is still relevant to active work. This is a semantic check — not string matching. A file may reference active work indirectly (e.g., a daily note mentioning a client name that maps to an active COP).

## Inputs

| Input | Source | Format |
|-------|--------|--------|
| Candidate file content | The file being evaluated | Markdown text (truncated to first 2000 chars if large) |
| Active project COPs | `20_Projects/COP - *.md` | List of `{name}: {description from frontmatter}` |
| Active area COPs | `30_Areas/*/COP - *.md` | List of `{name}: {description from frontmatter}` |
| Open tasks | `Inbox Tasks.md` | List of open task titles |
| Top-3 priorities | Daily note or Memory Bank frontmatter | List of priority items (if available) |

## Output

```yaml
relevant: true | false
reason: "One sentence explaining the verdict"
```

## Prompt Template

```
You are evaluating whether a vault file is still relevant to active work.

CANDIDATE FILE ({surface}, {age_days} days old):
---
{file_content_truncated}
---

ACTIVE CONTEXT:
Projects: {cop_names_and_descriptions}
Areas: {area_cop_names_and_descriptions}
Open tasks: {task_titles}
Inbox tasks: {inbox_task_titles}
Current priorities: {top3_items}

QUESTION: Does this file's content connect to any of the active projects, areas, tasks, or priorities listed above?

CONNECTION means: the file references, supports, informs, or is downstream of active work. This includes indirect references (e.g., a client name, a project codename, a technology being evaluated for an active project).

NOT CONNECTED means: the file's content is self-contained historical record with no bearing on current active work — decisions already captured in COPs, completed tasks, or expired context.

Respond with exactly:
relevant: true OR relevant: false
reason: <one sentence>
```

## Caching

- Hash the candidate file content (SHA-256 of first 2000 chars)
- Cache verdict per hash for the duration of the vault-prune session
- If the same content hash appears again (e.g., re-run), return cached verdict without LLM call
- Cache is session-scoped — not persisted across runs

## Edge Cases

| Scenario | Verdict |
|----------|---------|
| File is empty or contains only frontmatter | `not_relevant` — no signal to evaluate |
| File references a COP that no longer exists | `not_relevant` — orphaned reference |
| File mentions a person name but no active project | `not_relevant` — person references alone don't constitute active work connection |
| File contains a decision not yet in any COP | `relevant` — flag for promotion to canonical home |
| Active context is empty (no COPs, no tasks) | Skip relevance check entirely; keep all files (vault is not initialized enough to prune safely) |

## Guardrails

- Never mark a file as `not_relevant` if the active context is empty — absence of context is not evidence of irrelevance
- Err toward `relevant` when uncertain — false negatives (archiving something needed) are worse than false positives (keeping something stale)
- The relevance check is advisory — in `--interactive` mode, [USER_NAME] makes the final call per file
