# Skill Conventions

Shared patterns extracted from multiple skills. Reference a convention instead of duplicating instructions inline.

## Convention Index

| Convention | Purpose | Skills that reference it |
|------------|---------|--------------------------|
| [html-report-pipeline.md](html-report-pipeline.md) | 6-step pipeline for branded HTML deliverables (gather → build → generate → publish → upload → log) | pre-read, meeting-insights, weekly-status-report |
| [engagements/](engagements/README.md) | Per-engagement config schema and resolution (`{slug}.json` → branding, IDs, routing) | pre-read, meeting-setup, meeting-insights, weekly-status-report, clickup-export, raidd-export, pages-publisher |
| [session-logging.md](session-logging.md) | Canonical session-scratch format: types, format string, do-not-log rules | All skills that create, modify, or complete work |
| [cop-context-loading.md](cop-context-loading.md) | Three COP loading protocols: A (mission context), B (engagement resolution), C (reference loading) | Protocol A: cop-manager, daily-note, inbox-triage, capture-to-inbox, vault-prune, memory-curate; Protocol B: pre-read, meeting-setup, meeting-insights, weekly-status-report, clickup-export, raidd-export; Protocol C: skill-creator, bva-builder, interaction-mapper |
| [vault-path-resolution.md](vault-path-resolution.md) | 3-step vault root detection: CWD check → `.vault-path` fallback → error | meeting-setup, obsidian-read-vault, skill-creator, interaction-mapper, vault-hygiene, vault-prune |
| [pagination.md](pagination.md) | Page-based iteration patterns for MCP tools (page-number, cursor, page-size) | clickup-export, meeting-setup, interaction-mapper, weekly-status-report, raidd-export |
| [personalization.md](personalization.md) | Runtime identity resolution: config schema, placeholder registry, resolution protocol | All skills using `[USER_NAME]`, `[AGENT_NAME]`, or role tokens |
| [research-delegation.md](research-delegation.md) | Scout delegation pattern: which skills should route multi-source research to Scout and how to invoke it | pre-read, meeting-insights, weekly-status-report, interaction-mapper, cop-manager |
| [task-outputs-receipt.md](task-outputs-receipt.md) | Receipt protocol for skills that produce artifacts in external systems (Drive, Pages, Slides) — one discovery pointer per artifact in `[AGENT_NAME] Task Outputs/` | bva-builder, cirrius-doc-generator, clickup-export, gslides-generator, meeting-insights, pre-read, raidd-export, weekly-status-report |
| [pulse-pipeline.md](pulse-pipeline.md) | Pipeline position, ownership boundary, and aggregate handoff contract for the four pulse skills (Meeting Insights, COP Refresh, Daily Note, Memory Compact) | cop-manager, daily-note, meeting-insights, memory-compact |

## When to Create a New Convention

**Create a convention** when a pattern repeats in **3 or more skills** with substantially identical instructions. Extract the shared steps into a convention file and replace inline blocks with a one-line reference.

**Keep inline** when:
- The pattern appears in only 1–2 skills
- The skill-specific variation is larger than the shared pattern
- The instructions are tightly coupled to the skill's unique workflow

## Convention File Structure

Follow the structure established by `html-report-pipeline.md`:

1. **Title** — `# Convention Name`
2. **Purpose** — One paragraph explaining what the convention covers and why it exists
3. **Protocol / Steps** — Numbered steps or named protocols with procedures
4. **Examples** — Concrete usage examples
5. **Guardrails** — What NOT to do, common mistakes, edge cases

No frontmatter — convention files are reference documents, not skills.

## Referencing a Convention from SKILL.md

Use a relative markdown link from the skill directory:

```markdown
Log per [session-logging convention](./../_conventions/session-logging.md).
```

Keep skill-specific details (e.g., the exact ACTION template or which fields to extract) as a brief note alongside the reference.
