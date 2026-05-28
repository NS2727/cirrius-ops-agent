# /memory-curate

Audit and prune the Memory Bank: detect mis-homed entries, apply decay rules, and roll up theme clusters.
Alias: `/dream`

## When to Use

- Monthly (1st of month) for routine hygiene
- After completing a major project (entries may have aged out)
- When Memory Bank feels noisy or redundant
- When [USER_NAME] says "curate memory", "prune memory bank", or "dream"
- On-demand anytime you want to review MB health

## INPUT

1. **Memory Bank:** `10_Command Center/[AGENT_NAME] Memory Bank.md` (source of truth)
2. **People Index:** `40_Resources/People/` (file list for person-name matching)
3. **COP Slugs:** `20_Projects/COP - *.md` + `30_Areas/*/COP - *.md` (for project-slug matching)

## PROCESS

### 0. Detect Mode

Check if running non-interactively (`CIRRIUS_NON_INTERACTIVE=1`). If non-interactive: run read-only audit, format report, stop. If interactive: proceed to Phase 1.

### Phase 1: Mis-Home Audit

Run `audit.py --mode mishome` to scan all MB sections for entries that reference specific projects (by COP slug) or people (by name from `40_Resources/People/` index). Present each candidate with its proposed destination. User confirms per entry: **yes** (move + archive), **skip**, or **edit destination**.

### Phase 2: Decay Audit

Run `audit.py --mode decay` to apply per-section rules:

| Section | Rule | Threshold |
|---------|------|-----------|
| Friction Points Observed | Keyword-match against Implemented Improvements | resolved → archive |
| Feature Gap Ideas | Contains `resolved_at:` marker | resolved → archive |
| Pending Recommendations | Entry date older than N months | default 3 months |
| Implemented Improvements | Entry date older than N months | default 6 months |
| User Preferences / Workflow Patterns | Contains "supersedes", "replaces", "updated:" | superseded → archive |

Thresholds configurable via MB frontmatter: `decay_pending_months`, `decay_implemented_months`.

Present each candidate. User confirms: **archive**, **skip**, or (for Pending Recommendations) **convert to Agent Task**.

### Phase 3: Theme Rollup

Run `audit.py --mode cluster` to detect clusters of ≥ 5 entries sharing ≥ 25% keyword overlap (Jaccard similarity, single-linkage). Present each cluster with top keywords and proposed rollup summary. User confirms: **yes** (replace entries with rollup, archive originals), **skip**, or **edit summary**.

### Phase 4: Archive

Collect all confirmed removals/moves from Phases 1–3. Write to `70_Archive/Memory_Bank/{YYYY-MM}.md` (append with `---` separator if file exists). Update `last_curated` in MB frontmatter.

## OUTPUT

1. **Pruned Memory Bank** — mis-homed and decayed entries removed; theme rollups applied
2. **Archive file** — `70_Archive/Memory_Bank/{YYYY-MM}.md` with all removed/moved entries
3. **Curate Summary** — counts per phase, archive path

## Summary Format

```
**Memory Curate Complete**

🔍 **Phase 1 — Mis-Home Audit:**
- [X] entries reviewed, [Y] moved, [Z] skipped

⏳ **Phase 2 — Decay Audit:**
- [X] candidates reviewed, [Y] archived, [Z] skipped

🧵 **Phase 3 — Theme Rollup:**
- [X] clusters found, [Y] rolled up, [Z] skipped

🗄️ **Archived:** 70_Archive/Memory_Bank/{YYYY-MM}.md
✅ last_curated updated to {date}
```

## Notes

- Operates ON Memory Bank, not on incoming signal (that's `/memory-compact`)
- Interactive by default; scheduled runs are report-only
- All removed entries are archived, never deleted
- Decay thresholds configurable via MB frontmatter: `decay_pending_months`, `decay_implemented_months`
- Theme clustering uses keyword-overlap heuristic (Jaccard); ML-based clustering deferred to v2

## See Also

See [memory-curate SKILL.md](./../skills/memory-curate/SKILL.md) for full execution detail.
