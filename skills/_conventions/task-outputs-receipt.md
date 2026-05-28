# Task Outputs Receipt Convention

Shared receipt protocol for skills that produce artifacts in external systems (Drive, GitHub Pages, Google Workspace). Every such skill MUST leave a discovery receipt in `00_INBOX/[AGENT_NAME] Task Outputs/` so [USER_NAME] can find every artifact from Obsidian without remembering which tool produced it.

**Receipt folder:** `00_INBOX/[AGENT_NAME] Task Outputs/`

---

## Purpose

The vault is the UI. When a skill publishes a deliverable to Drive, Pages, or Slides, the artifact lives outside Obsidian. Without a receipt, [USER_NAME] must remember which tool produced what and where it went. Receipts close this gap — one folder, every artifact, always discoverable.

---

## Scope

**Applies to:** Skills that produce artifacts in external systems (Drive, Pages, Slides, Sheets). These skills write the canonical artifact externally and leave a receipt in Task Outputs.

**Does NOT apply to:** Skills that write directly to vault PARA folders (daily-note, standup, meeting-notes). Those outputs are already discoverable in Obsidian — no receipt needed.

---

## Format

```
File: 00_INBOX/[AGENT_NAME] Task Outputs/Receipt - {Skill Display Name} - {YYYY-MM-DD}.md
```

### Receipt Template

```markdown
---
type: task_output_receipt
skill: {skill-name}
date: "YYYY-MM-DD"
artifact_url: "{canonical artifact URL}"
---

# Receipt: {Skill Display Name} — {YYYY-MM-DD HH:MM}

**Artifact:** [{display name}]({url})
**Produced by:** [AGENT_NAME]
**Engagement:** {engagement name, if applicable}

{1-2 sentence summary of what was produced}
```

---

## Types

| Field | Description |
|-------|-------------|
| `skill` | Skill slug (e.g., `weekly-status-report`) |
| `date` | ISO date of artifact creation |
| `artifact_url` | Canonical URL (Drive link, Pages URL, Slides URL) |

---

## Examples

```
00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Weekly Status Report - 2026-04-23.md
00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Pre-Read - 2026-04-21.md
00_INBOX/[AGENT_NAME] Task Outputs/Receipt - BVA Builder - 2026-04-18.md
```

---

## Archive Lifecycle

Receipts are archived to `70_Archive/Archived [AGENT_NAME] Task Outputs/` by inbox-triage when [USER_NAME] reviews and checks off the associated task. Each receipt preserves the artifact link for long-term reference.

---

## Skill Integration

Skills reference this convention instead of duplicating the receipt block inline. In your SKILL.md, add:

1. A convention reference linking to this file
2. A skill-specific receipt template showing the exact file name and artifact URL variable

**Example integration in a SKILL.md:**

```markdown
Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - {Skill Display Name} - {YYYY-MM-DD}.md`
- **Artifact URL:** {the Drive link / Pages URL / Slides URL produced in the previous step}
```

For skills that produce multiple artifacts in one run, write one receipt per artifact or combine into a single receipt with multiple artifact links.

---

## Guardrails

- Write the receipt **immediately after** the artifact is created, not batched at the end
- Use the exact filename format — do not improvise variations
- If artifact creation fails, do NOT write a receipt
- Receipt overwrites are acceptable if the same skill runs twice in one day — last run wins
- The receipt is a discovery pointer only; it does not replace the canonical artifact
