# Phase State Detection

> **For the executing agent:** Check this before starting any phase. The sheet is the state machine — read it to determine what's done and resume from there.

## Phase Completion Signals

| Phase | What to Check | Complete Signal | Partial Signal | Action |
|-------|---------------|-----------------|----------------|--------|
| 0 (Setup) | Does `Sheet ID` exist in `references/inputs.md`? | Has a value → skip | Empty → run setup | Create sheet, populate headers |
| 1 (People) | `read_sheet_values(range="People!A2:F2")` | Non-empty → show count, ask user | Empty → run full discovery | Populate People tab |
| 2 (Email) | Compare names in `Email Log!A:A` vs `People!A:A` | All People names present in Email Log | Missing names → process those only | Pull emails for missing people |
| 3 (Slack) | Compare names in `Slack Log!A:A` vs `People!A:A` (where Slack ID exists) | All names with Slack IDs present in Slack Log | Missing names → process those only | Pull Slack msgs for missing people |
| 4 (Synthesis) | Compare names in `Interaction Profiles!A:A` vs `People!A:A` | All People names present in Profiles | Missing names → synthesize those only | Run sub-agent synthesis for missing |
| 5 (Vault) | Glob `40_Resources/People/Person - *.md` vs `Interaction Profiles!A:A` | All profiled people have notes with populated Interaction Profile | Missing or unpopulated notes | Create/update notes for missing |

## Resume Decision Tree

```
User invokes /interaction-mapper-run or "run interaction mapper"
  |
  +-- Does Sheet ID exist in inputs.md?
  |     No  --> Run Phase 0 (setup), then continue to Phase 1
  |     Yes --> Read sheet state
  |
  +-- People tab empty?
  |     Yes --> Run Phase 1
  |     No  --> Report: "{N} people found. Skip to Phase 2?"
  |             If user says re-run --> Run Phase 1
  |
  +-- Email Log missing names from People tab?
  |     Yes --> Run Phase 2 for missing names only
  |     No  --> Skip to Phase 3 check
  |
  +-- Slack Log missing names (that have Slack IDs)?
  |     Yes --> Run Phase 3 for missing names only
  |     No  --> Skip to Phase 4 check
  |
  +-- Interaction Profiles missing names?
  |     Yes --> Run Phase 4 for missing names only
  |     No  --> Skip to Phase 5 check
  |
  +-- Vault notes missing or Interaction Profile section not populated?
  |     Yes --> Run Phase 5 for those people
  |     No  --> All done. Report summary.
```

## Phase Boundaries

- **Phase 0 + Phase 1** can usually run together (setup is fast).
- **Phases 2-3** are the longest (API calls per person). Prefer stopping at tier boundaries rather than mid-tier.
- **Phase 4** depends on Phases 2-3 being complete. Do not start Phase 4 until both Email Log and Slack Log are fully populated.
- **Phase 5** depends on Phase 4. Do not start until Interaction Profiles tab is complete.

## Context Window Warning

This skill is designed to survive context compaction. Each phase writes to the sheet as it goes — data is durable. If context runs out mid-session:

1. Re-invoke the skill in a new session
2. The agent reads the sheet and detects where things left off
3. Processing resumes automatically from the last incomplete point

Prefer stopping at a tier boundary (after the sheet write) rather than mid-tier. Partial tier data is harder to resume than a clean tier boundary.
