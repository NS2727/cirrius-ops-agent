---
name: bva-builder
description: |
  Build, refine, and map Business Value Assessments (BVAs) for Salesforce implementation engagements.
  A BVA links executive priorities to strategic goals, operational objectives, capabilities, success metrics,
  and SOW scope — proving every dollar of implementation spend serves a defined business outcome.

  Use when: (1) User says "build a BVA", "new BVA", "create BVA",
  (2) User wants to refine an existing BVA: "refine BVA", "scrub BVA", "improve objectives",
  (3) User wants to map BVA to SOW: "map BVA to SOW", "SOW mapping", "scope alignment",
  (4) User asks about BVA quality: "check BVA", "BVA gaps", "what's missing",
  (5) User wants SF formula drafts for metrics: "draft SF formulas", "metric formulas",
  (6) User wants golden metrics / executive dashboard KPIs: "golden metrics", "key metrics".

  Triggers: "bva", "build bva", "create bva", "refine bva", "scrub bva", "bva mapping",
  "sow mapping", "scope alignment", "bva quality", "golden metrics", "bva-build",
  "bva-refine", "bva-map"
---

# BVA Builder

Build and refine Business Value Assessments for Salesforce engagements. The BVA is the strategic backbone: it proves that every SOW line item serves a defined business outcome, gives the client executive-level justification, and gives the delivery team measurable success criteria.

**The Google Sheet is the source of truth.** No JSON intermediaries. All work happens via Google Workspace MCP (`read_sheet_values`, `modify_sheet_values`, `format_sheet_range`).

## Reference Files

Load references per [Protocol C](./../_conventions/cop-context-loading.md#protocol-c-reference-loading). Files:

- `references/bva-schema.md` — Hierarchy structure, standard column layouts, tab schemas
- `references/industry-checklists.md` — Must-have metrics/objectives by industry vertical
- `references/sf-formula-patterns.md` — Salesforce formula templates organized by metric type
- `references/quality-checks.md` — Detailed quality check procedures with examples
- `references/bob-wes-example.md` — Real BVA example: final structure, golden metrics, SOW mapping, lessons learned

## Constants

```
USER_EMAIL = [USER_EMAIL]
```

## Hard Constraints

- Sheet writes: use `value_input_option="RAW"` for literal strings
- Apply sheet formatting AFTER data population
- Merged cells: MCP can write content but cannot merge — note for the user to merge manually
- When writing to merged-cell regions, write to the TOP-LEFT cell of the merge range
- Tab naming convention: include version (e.g., "WORKING BVA - Full v0.4")
- Always preserve existing tabs — never delete or overwrite client-shared tabs

---

## Intent Router

| User says... | Workflow |
|-------------|----------|
| "build a BVA" / "new BVA" / "bva-build" | Full build: Phase 0 → 7 |
| "refine BVA" / "scrub BVA" / "bva-refine" | Targeted refinement: pick up at relevant phase |
| "map BVA to SOW" / "bva-map" | SOW Mapping: Phase 3 (+ Phase 4 quality checks) |
| "check BVA" / "BVA gaps" | Quality checks only: Phase 4 |
| "golden metrics" | Phase 6 only |
| "draft SF formulas" | Phase 5 only |

Before starting any workflow, ask the user for:
1. **Spreadsheet ID** — existing BVA sheet (or create new)
2. **SOW/Scope document** — spreadsheet ID, Google Doc ID, or local file path
3. **Client name and industry vertical** — for industry checklist selection
4. **Any transcripts or meeting notes** — optional evidence sources

---

## Workflow: `/bva-build` (Full Build)

### Phase 0: Intake

Read all provided inputs and catalog what we're working with.

#### Steps

1. **Read existing BVA sheet** (if provided):
   - `get_spreadsheet_info` to see all tabs
   - Read the main BVA tab: identify current hierarchy (EPs, Goals, Objectives)
   - Read any existing mapping tabs
   - Note the version and what's already populated

2. **Read SOW/Scope document:**
   - If spreadsheet: read line items, hours, in-scope vs optional flags
   - If Google Doc: use `get_doc_as_markdown`
   - If local file (PDF/other): use the Read tool to extract content
   - Catalog: total hours, number of line items, any hour decomposition formula

3. **Read transcripts/meeting notes** (if provided):
   - Extract key themes: pains, desired outcomes, constraints, metrics mentioned
   - Tag each extracted claim with source reference

4. **Report to user:**
   ```
   Intake complete.
   - BVA: [version, N goals, N objectives currently]
   - SOW: [N line items, N hours total, N optional items]
   - Evidence: [N sources loaded]
   - Industry: [vertical] — will apply [checklist name]
   ```

---

### Phase 1: Structure Draft

Build or refine the Executive Priority → Strategic Goal → Operational Objective hierarchy.

#### Steps

1. **Read `references/bva-schema.md`** for standard hierarchy rules.

2. **If starting from scratch:**
   - Analyze evidence sources for 3-4 executive priorities
   - Group into 5-8 strategic goals
   - Draft 2-5 operational objectives per goal
   - Tag each as evidence-backed or inferred

3. **If refining existing:**
   - Review current objectives for redundancy (similar wording, overlapping scope)
   - Propose consolidations with rationale
   - Check objective count per goal (target: 3-5 each, flag if >6 or <2)

4. **Run industry checklist:**
   - Read `references/industry-checklists.md` for the client's vertical
   - Compare existing objectives against must-haves
   - Flag missing items as "expected but not evidenced — recommend adding?"

5. **Interview the user:**
   - Present the draft hierarchy
   - Present missing items from industry checklist
   - Ask: "Are we missing anything? Should any of these be combined?"
   - Apply feedback

6. **Write to sheet** — populate/update the hierarchy columns on the main BVA tab.

---

### Phase 2: Capabilities & Metrics

Populate capabilities and success metrics for each objective.

#### Steps

1. **For each objective**, draft:
   - **Capabilities** (column J pattern): What Salesforce features/configurations enable this outcome? Informed by SOW scope — only list capabilities that are actually in scope.
   - **Success Metrics** (column K pattern): How do we measure success? Be specific: "% of X that Y" not "improved X."

2. **Evidence linking:** Note which metrics come from client statements vs. industry best practice vs. agent inference.

3. **Write to sheet** — populate capabilities and metrics columns. Work goal-by-goal to avoid off-by-one errors on blank separator rows.

**CRITICAL: Blank separator rows.** BVA sheets use blank rows between goal sections. When writing batches, verify row alignment by reading column B (Goal) or C (Objective) first. Never assume contiguous rows.

---

### Phase 3: SOW Mapping

Map each BVA capability to its SOW line item(s). Read `references/bva-schema.md` for the mapping tab schema.

#### Steps

1. **Build the mapping table:**
   - One row per unique capability (de-duplicated across goals)
   - Columns: `#`, `Capability`, `BVA Goals`, `SOW Line Item(s)`, `SOW Hours`, `Multi-Obj?`, `Shared SOW?`, `Notes`

2. **For each capability**, identify:
   - Which SOW line item(s) deliver it
   - The hours allocated to that SOW item
   - Whether the capability serves multiple objectives (multi-obj flag)
   - Whether the SOW item appears in multiple capability rows (shared SOW flag)

3. **Formulas:**
   - Total hours: `SUMPRODUCT` formula that counts unique SOW items only (avoids double-counting shared items)
   - Shared SOW: `ARRAYFORMULA` with `COUNTIF` to auto-flag duplicates
   - Multi-Obj: `ARRAYFORMULA` checking if Goals column contains a comma

4. **Summary section** below the mapping table:
   - Hours by Executive Priority
   - Orphan SOW items (in SOW but not referenced by any capability)
   - BVA capabilities without dedicated SOW items (absorbed into larger buckets)
   - Total hours reconciliation vs. contract

5. **Hour reconciliation:** If mapping total differs from contract total, investigate the decomposition formula (typically Config x multipliers for Discovery, QA, UAT, Training, Deploy, PGL, EM). Document the formula and explain the delta.

6. **Write mapping tab** to sheet.

---

### Phase 4: Quality Checks

Run the full check suite. Read `references/quality-checks.md` for detailed procedures.

#### Checks

1. **Redundancy detection** — Flag objectives with >70% word overlap or substantially similar scope
2. **Scope alignment** — Every capability must trace to an in-scope SOW item. If not → mark as Roadmap or flag.
3. **Coverage gaps** — Every in-scope SOW item should trace to at least one BVA capability. Flag orphans.
4. **Hour concentration risk** — Flag SOW items serving 3+ goals or where hours seem thin relative to scope
5. **Missing industry standards** — Re-run industry checklist against final objectives
6. **Metric quality** — Each metric should be specific, measurable, and achievable within scope. Flag vague metrics.
7. **Balanced structure** — Flag goals with <2 or >6 objectives

#### Output

Write a "Coverage Report" tab (or section in an existing tab) with findings organized by severity: HIGH / MEDIUM / LOW.

---

### Phase 5: SF Formulas

Assess each success metric for Salesforce implementability. Read `references/sf-formula-patterns.md` for templates.

#### Steps

1. **For each metric in column K**, determine category:
   - **SF Formula** — Can be expressed as a formula field on a standard/custom object
   - **SF Report/Dashboard** — Needs a report with grouping, filters, or summary formulas
   - **Custom Field + Formula** — Needs a custom field created first, then formula
   - **External/Manual** — Cannot be measured in Salesforce alone (e.g., customer satisfaction surveys, external system data)

2. **Draft formulas** in column L using Salesforce formula field syntax:
   - Use actual SF object and field API names where possible
   - Include the object the formula would live on
   - For report-based metrics, describe the report type, grouping, and filters
   - For external metrics, note the data source

3. **Write to column L** — work goal-by-goal, matching row alignment to column K.

**CRITICAL: Row alignment.** Read column K first to confirm which rows have metrics. Write formulas only to rows that have a corresponding metric. Blank separator rows get no formula.

---

### Phase 6: Golden Metrics

Identify 1 key metric per goal section for an executive dashboard (target: 4-8 total).

#### Selection Criteria

- **Highest signal:** One number that tells you if this goal is on track
- **Measurable early:** Can show movement within first 90 days of go-live
- **Understandable by execs:** No jargon, no compound metrics
- **Tied to scope:** Must be achievable with in-scope SOW capabilities

#### Steps

1. Review all metrics per goal section
2. Select 1 golden metric per goal (may select 2 if the goal is large and bifurcated)
3. Write to column F with: the metric name + 1-sentence rationale
4. Present the full golden metric set to the user for validation

---

### Phase 7: Interview & Refine

Present remaining open questions and iterate.

#### Question Prioritization

Ask only questions that:
- **Collapse ambiguity** — e.g., "Define field productivity: profit/day vs jobs/day?"
- **Prevent overpromising** — e.g., "Is online scheduling expected in Phase 1 even though it's not in scope?"
- **Affect metrics** — e.g., "What's the current quote cycle time baseline?"
- **Resolve conflicting evidence** — e.g., "Transcript says X but SOW says Y — which is correct?"

Present 3-5 questions at a time, highest leverage first. Each answer updates the relevant sheet content.

---

## Workflow: `/bva-refine` (Targeted Refinement)

For iterating on an existing BVA without rebuilding from scratch.

1. Read the existing BVA sheet (all tabs)
2. Ask the user what to focus on: objectives, capabilities, metrics, mapping, or all
3. Jump to the relevant phase (1-6)
4. Run Phase 4 quality checks after any changes
5. Report changes made

---

## Workflow: `/bva-map` (SOW Mapping Only)

For building or updating the SOW mapping when the BVA hierarchy already exists.

1. Read the BVA tab and the SOW/scope document
2. Execute Phase 3 (SOW Mapping)
3. Execute Phase 4 (Quality Checks — scope alignment and coverage gaps only)
4. Report findings

---

## Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - BVA Builder - {YYYY-MM-DD}.md`
- **Artifact URL:** Google Sheet URL (BVA sheet accessed in Phase 0 intake — from `get_spreadsheet_info` response or the Spreadsheet ID provided by [USER_NAME])

---

## Session Logging

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) BVA Builder: [workflow] for [client] | [phase completed, key stats — e.g., "6 goals, 27 objectives, 37 capabilities mapped to 32 SOW items"]
```
