# BVA Schema Reference

## Hierarchy

```
Executive Priority (3-4)
  └── Strategic Goal (5-8 total, 2-3 per EP)
        └── Operational Objective (2-5 per goal, 20-30 total)
              ├── Capabilities (what Salesforce features enable this)
              ├── Success Metrics (how we measure)
              ├── SF Formula / Report Logic (how to implement the metric)
              └── Golden Metric (1 per goal — executive dashboard KPI)
```

### Naming Conventions

- **Executive Priorities:** Short noun phrases. E.g., "Enterprise Continuity & Operational Alignment"
- **Strategic Goals:** Verb-led, specific. E.g., "Modernize & unify the enterprise platform and data"
- **Operational Objectives:** Action-oriented, measurable. E.g., "Reduce quote cycle time from request to proposal"
- **Capabilities:** Salesforce feature names. E.g., "Field Service configuration (work types, territories, skills)"
- **Success Metrics:** "% of X that Y" or "Time to Z" format. Be specific.

### ID Convention

Goals get letter IDs (A, B, C...), objectives get letter+number (A1, A2, B1...). Use these as reference codes throughout mapping tabs.

---

## Standard Sheet Tabs

### Tab 1: "WORKING BVA - Full v{version}"

The main BVA hierarchy table.

| Column | Header | Content |
|--------|--------|---------|
| A | Executive Priority | EP name (merged cells spanning all goals under it) |
| B | Strategic Goal | Goal name (merged cells spanning all objectives under it) |
| C | Operational Objective | One objective per row |
| D | Obj ID | Reference code: A1, A2, B1, etc. |
| E | Phase | "Phase 1" or "Roadmap" |
| F | Golden Metric | 1 per goal section (merged cells) — metric name + rationale |
| G | (spacer) | |
| H | Evidence | "Transcript p3", "SOW line 12", or "Inferred" |
| I | (spacer) | |
| J | Cirrius & Salesforce Enabled Capabilities | Capabilities that deliver this objective |
| K | Salesforce Success Metric | How to measure success |
| L | Example SF Formula / Report Logic | Salesforce formula syntax or report description |

**Layout rules:**
- Merged cells for EP (column A) and Goal (column B) span their child rows
- Blank separator row between each goal section
- Goal letter (A, B, C...) typically appears in the first row of each goal section
- Column F golden metric content goes in the first row of each goal section's merge range

### Tab 2: "Working BVA ↔ SOW Mapping v{version}"

Maps BVA capabilities to SOW line items.

| Column | Header | Content |
|--------|--------|---------|
| A | # | Sequential row number |
| B | BVA Capability (De-duplicated) | Capability name (unique across goals) |
| C | BVA Goals | Which goals reference this capability (e.g., "A, C, D") |
| D | SOW Line Item | Exact SOW line item name |
| E | SOW Hours | Hours allocated to that SOW item |
| F | Multi-Obj? | "Yes" if capability serves 2+ goals |
| G | (spacer) | |
| H | Shared SOW? | Auto-calculated: "Yes (N)" if SOW item appears in multiple rows |
| I | Notes | Context, risk flags, scope notes |

**Below the mapping table (summary section):**
- Row N+2: "Total Unique SOW Hours" with SUMPRODUCT formula
- Rows N+4 to N+8: Hours by Executive Priority
- Row N+10: Orphan SOW items (in SOW but not in BVA)
- Row N+12: Capabilities without dedicated SOW items
- Row N+14: Key findings / risk flags

**Key formulas:**

Unique hours total (avoids double-counting shared SOW items):
```
=SUMPRODUCT((MATCH(D3:D{last},D3:D{last},0)=SEQUENCE(ROWS(D3:D{last})))*E3:E{last})
```

Shared SOW auto-flag (column H):
```
=ARRAYFORMULA(IF(D3:D{last}="","",IF(COUNTIF($D$3:$D${last},D3:D{last})>1,"Yes ("&COUNTIF($D$3:$D${last},D3:D{last})&")","")))
```

### Tab 3: "SOW Scope"

Reverse view: one row per SOW line item showing which BVA objectives and capabilities it serves.

| Column | Header | Content |
|--------|--------|---------|
| A | SOW Line Item | From SOW/scope document |
| B | BVA Objectives | Comma-separated objective IDs (e.g., "A1, A3, D2") |
| C | BVA Capabilities | Capabilities this SOW item enables |
| D | SOW Hours | Hours for this line item |
| E | Status | "Included" / "Optional" / "Out of Scope" |

### Tab 4: "Coverage Report"

Quality check results from Phase 4.

| Column | Header | Content |
|--------|--------|---------|
| A | Check Type | Redundancy / Scope / Coverage / Industry / Metric Quality / Structure |
| B | Severity | HIGH / MEDIUM / LOW |
| C | Finding | Description of the issue |
| D | Recommendation | Suggested fix |
| E | Status | Open / Resolved |

---

## Formatting Standards

- **Header row:** Bold, white text on #4472C4 blue background, frozen
- **EP merged cells:** Bold, larger font, light gray background
- **Goal merged cells:** Bold, slightly darker background
- **Golden Metric cells:** Bold, light green background (#E2EFDA)
- **Separator rows:** Empty, standard height
- **Phase "Roadmap" cells:** Italic, light orange background
- **HIGH severity:** Red text or red background in Coverage Report

---

## Blank Separator Row Warning

BVA sheets use blank rows between goal sections for visual separation. This is the #1 source of off-by-one errors when writing data programmatically.

**Before writing any batch of data:**
1. Read column B (Goal) and column C (Objective) for the target range
2. Confirm which rows have content and which are blank separators
3. Write only to rows that have corresponding content
4. Never assume rows are contiguous across goal sections
