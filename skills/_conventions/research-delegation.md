# Research Delegation

Delegating multi-source research to Scout keeps primary context clear for generation and reduces per-session token consumption.

## When to Delegate

Delegate to Scout when a skill step requires reading from multiple sources (vault + ClickUp + Drive + Calendar, or any combination of 3+) before the skill can synthesize or act.

**Delegate:**
- Multi-source context pulls (COP + ClickUp + Drive + Calendar in one step)
- Vault sweeps across many notes or COP files
- People research (Gmail + Slack + vault people note)
- Pattern/precedent searches across past engagements

**Keep inline (do NOT delegate):**
- Single-file reads where the path is already known
- Steps that interleave reading with interactive user decisions
- Steps where the skill author needs the raw content for template injection

## Skills to Update Opportunistically

The following skills perform multi-source loads that should move to Scout the next time these skills are edited. **Do NOT refactor now** — adopt Scout incrementally.

| Skill | Research Step | Sources | Scout Pattern |
|-------|--------------|---------|---------------|
| `pre-read` | Step 3: Survey Data | COP + ClickUp + Drive + Calendar + Harvest | Pattern 2 (Engagement Context Pull) |
| `meeting-insights` | Step 0 + Step 6: Engagement + related meeting lookup | COP + Drive + ClickUp | Pattern 2 + Pattern 3 (Meeting Prep) |
| `weekly-status-report` | Context gathering | Harvest + ClickUp + Drive + COP sweep | Pattern 2 (Engagement Context Pull) |
| `interaction-mapper` | Phase 1: People Discovery | ClickUp + Gmail + Slack + vault | Pattern 4 (People Research) |
| `cop-manager` | assess workflow: cross-COP read | Multiple COPs across vault | Pattern 1 (Vault Sweep) |

## Invocation Template

When a skill delegates to Scout, use this pattern:

```
Task(subagent_type="scout", prompt="""
  [Research pattern name]: [what to find]

  Engagement: {slug}                         # if engagement-scoped
  Vault root: {vault_root}                   # always pass this
  User email: [CIRRIUS_EMAIL]                # for MCP calls

  Return compressed findings under 400 words with:
  - Specific citations (file paths, Drive URLs, ClickUp task IDs)
  - Assumptions and gaps called out
""")
```

The skill then uses Scout's output for synthesis — it does NOT re-run the same queries.

## Guardrails

- **Do not pass raw content to Scout** — pass slugs, paths, and queries; let Scout fetch
- **Do not run Scout's searches again** in primary context after Scout returns
- **Do not use Scout for execution** — Scout reads; the primary skill writes
- **One Scout call per research phase** — do not chain multiple Scout calls for the same engagement context; a single engagement context pull covers all sources
