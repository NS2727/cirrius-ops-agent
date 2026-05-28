# BVA Builder Skill — Setup Guide

A Claude Code skill for building, refining, and mapping Business Value Assessments (BVAs) for Salesforce implementation engagements.

## What It Does

The BVA Builder is a 7-phase workflow that creates a structured BVA in Google Sheets:

1. **Intake** — Read SOW, existing BVA, transcripts/notes
2. **Structure Draft** — Build EP → Goal → Objective hierarchy
3. **Capabilities & Metrics** — Populate Salesforce capabilities and success metrics
4. **SOW Mapping** — Map every capability to SOW line items with hour reconciliation
5. **Quality Checks** — 7 automated checks (redundancy, scope gaps, metric quality, etc.)
6. **SF Formulas** — Draft Salesforce formula field syntax for each metric
7. **Golden Metrics** — Select 1 executive dashboard KPI per goal

## Prerequisites

- **Claude Code** with skills support
- **Google Workspace `gws` CLI** — required for all sheet operations (`cirrius-google list` must show at least one connected account)

## Installation

1. Copy this entire `bva-builder/` directory to your agent's `.claude/skills/bva-builder/`
2. Open `SKILL.md` and set `USER_EMAIL` to your Google Workspace email address
3. That's it — the skill triggers on phrases like "build a BVA", "refine BVA", "map BVA to SOW", etc.

## Directory Structure

```
bva-builder/
├── SKILL.md                           # Main skill definition (7-phase workflow)
├── README.md                          # This file
└── references/
    ├── bva-schema.md                  # Hierarchy structure, column layouts, tab schemas
    ├── industry-checklists.md         # Must-have objectives/metrics by vertical
    ├── sf-formula-patterns.md         # Salesforce formula templates by metric type
    ├── quality-checks.md              # Detailed quality check procedures
    └── bob-wes-example.md             # Real completed BVA (Bob's/WES engagement)
```

## Usage

Tell your agent any of:

| Command | What Happens |
|---------|-------------|
| "build a BVA for [client]" | Full 7-phase build |
| "refine BVA" / "scrub BVA" | Targeted refinement of existing BVA |
| "map BVA to SOW" | SOW mapping + coverage checks only |
| "check BVA" / "BVA gaps" | Quality checks only |
| "golden metrics" | Executive KPI selection only |
| "draft SF formulas" | Salesforce formula drafting only |

The agent will ask you for:
1. Spreadsheet ID (existing BVA sheet or create new)
2. SOW/Scope document (spreadsheet ID, Google Doc ID, or local file path)
3. Client name and industry vertical
4. Any transcripts or meeting notes (optional)

## Key Technical Notes

- **Google Sheet is the source of truth** — no JSON intermediaries, all work via MCP
- **Blank separator rows** between goal sections are expected — the agent reads before writing to avoid off-by-one errors
- **Merged cells** can't be created via MCP — the agent writes to top-left cells and notes where you need to merge manually
- **Sheet writes** use `value_input_option="RAW"` for literal strings
- **Formatting** is applied after data population

## Customization

- **Add industry verticals:** Edit `references/industry-checklists.md` following the existing format
- **Add SF formula patterns:** Edit `references/sf-formula-patterns.md`
- **Modify quality checks:** Edit `references/quality-checks.md` (severity levels, thresholds)

## Origin

Contributed by Jonathan Cooper (jonathan.cooper@cirriussolutions.com) from the Malik agent system. Adapted for [AGENT_NAME] on 2026-02-26.
