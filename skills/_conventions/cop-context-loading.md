# COP Context Loading

Shared protocols for loading Common Operating Picture (COP) context. Skills reference a named protocol below instead of duplicating lookup instructions inline.

---

## Protocol A: Mission Context

**Purpose:** Load COP context to inform task execution — understand the mission, constraints, and assumptions before acting.

**Used by:** cop-manager, daily-note, inbox-triage, capture-to-inbox

### Procedure

1. Identify the relevant COP from the task's linked project or area
2. Read the COP file (e.g., `30_Areas/Area - {Name}/COP - {Name}.md` or `20_Projects/COP - {Name}.md`)
3. Extract context from these sections:
   - **Mission** — understand the purpose this work serves
   - **Constraints** — ensure execution won't violate constraints
   - **Assumptions** — note assumptions relevant to the work
   - **Limitations** — be aware of capability gaps that may affect execution

### Error Handling

- If no COP is linked to the task, ask [USER_NAME] which project/area this work belongs to
- If the COP file doesn't exist, proceed but note the gap to [USER_NAME]

### Example

```markdown
Read COP per [Protocol A](./../_conventions/cop-context-loading.md#protocol-a-mission-context).
Extract: Mission, Constraints for alignment check.
```

---

## Protocol B: Engagement Resolution

**Purpose:** Resolve an engagement slug to a config file, then extract routing fields (branding, IDs, channels) for skill execution.

**Used by:** pre-read, meeting-setup, meeting-insights, weekly-status-report, clickup-export, raidd-export

### Procedure

1. Determine the engagement slug from context (meeting title keywords, user input, or COP reference)
2. Read the engagement config: `{vault_root}/20_Projects/Engagements/{slug}.json`
3. Extract routing fields needed by the skill (varies per skill — see skill-specific notes)
4. If no engagement config matches, ask [USER_NAME] which engagement this belongs to

**Slug convention:** Derived from COP filename — lowercase, hyphens for spaces, drop "COP - " prefix. See [engagements/README.md](./engagements/README.md) for full schema.

**Cirrius defaults** (used when no engagement config is found):
- `primary_color`: `#1a365d` (Cirrius navy)
- `secondary_color`: `#e2a612` (Cirrius gold)

### Error Handling

- Missing config file → ask [USER_NAME] for the engagement slug or create a new config from `_TEMPLATE.json`
- Missing fields in config → fall back to Cirrius defaults for branding; error for required IDs (clickup, drive)

### Example

```markdown
Resolve engagement per [Protocol B](./../_conventions/cop-context-loading.md#protocol-b-engagement-resolution).
Extract: drive, slack, clickup, cop_name, branding colors/logo.
```

---

## Protocol C: Reference Loading

**Purpose:** Load skill-specific reference files from the skill's `references/` directory before execution begins.

**Used by:** skill-creator, bva-builder, interaction-mapper

### Procedure

1. Identify reference files listed in the skill's SKILL.md (typically under a "Reference Files" or "References" section)
2. Read each reference file from the skill's `references/` directory
3. Hold the loaded content in context for use during execution
4. Load lazily when possible — only read a reference file when its content is needed

### Error Handling

- If a reference file is missing, warn [USER_NAME] and proceed without it
- For large reference files (>10k words), use grep to find relevant sections instead of loading the full file

### Example

```markdown
Load references per [Protocol C](./../_conventions/cop-context-loading.md#protocol-c-reference-loading).
Files: `references/bva-schema.md`, `references/quality-checks.md`
```

---

## Skill Integration

Skills reference a named protocol instead of duplicating lookup instructions. In your SKILL.md, replace inline COP/engagement/reference loading blocks with:

1. A protocol reference linking to this file (with anchor)
2. Skill-specific details: which sections to extract, which fields to use

Keep skill-specific field lists and extraction notes alongside the protocol reference — the protocol defines the *procedure*, the skill defines *what to extract*.

---

## Guardrails

- Always load COP context **before** executing — never skip to save time
- Protocol B skills should also reference [engagements/README.md](./engagements/README.md) for the full config schema
- Do not modify COP files during context loading — loading is read-only
- If multiple protocols apply to a skill, reference each one separately
