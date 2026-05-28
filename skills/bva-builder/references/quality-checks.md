# Quality Checks Reference

Detailed procedures for Phase 4 quality checks. Run all checks; report findings by severity.

---

## Check 1: Redundancy Detection

**Goal:** Identify objectives that overlap significantly and should be combined.

### Procedure

1. For each pair of objectives within the same Executive Priority, compare:
   - Wording similarity (>70% shared keywords = flag)
   - Capability overlap (same capabilities listed for both = flag)
   - Metric overlap (same or similar metrics = flag)

2. Also check across Executive Priorities — objectives from different EPs can overlap if the EP boundaries weren't drawn cleanly.

3. For each flagged pair, recommend:
   - **Combine** — if they're truly the same thing from different angles
   - **Differentiate** — if they're distinct but poorly worded. Suggest clearer language.
   - **Keep both** — if overlap is intentional (e.g., a capability serves two genuinely different outcomes)

### Example (from Bob's/WES)

Before: "Standardize data and workflows across Bob's and WES" AND "Maintain clean, accurate data across divisions"
→ Combined into: "Standardize and maintain clean, integrated data across Bob's and WES"

### Severity

- 2 objectives with >80% overlap and same capabilities → **HIGH** (definite combine)
- 2 objectives with similar wording but different capabilities → **MEDIUM** (review)
- Slight thematic overlap across EPs → **LOW** (note only)

---

## Check 2: Scope Alignment

**Goal:** Every BVA capability must trace to an in-scope SOW line item.

### Procedure

1. For each capability in column J:
   - Find the corresponding SOW line item in the mapping tab
   - If no SOW item exists → the capability is either:
     - **Absorbed** into a larger SOW item (document which one)
     - **Out of scope** → mark as "Roadmap" and flag

2. For capabilities absorbed into larger SOW items:
   - Check if the parent SOW item has enough hours
   - Flag if the parent item is already serving 3+ distinct capabilities

### Severity

- Capability with zero SOW coverage (not even absorbed) → **HIGH**
- Capability absorbed into a thin SOW bucket (<40 hrs serving 3+ capabilities) → **MEDIUM**
- Capability clearly within a large SOW item → **LOW** (note only)

---

## Check 3: Coverage Gaps

**Goal:** Every in-scope SOW line item should trace to at least one BVA capability.

### Procedure

1. List all in-scope SOW line items
2. For each, check if it appears in the mapping tab
3. Items NOT referenced by any BVA capability = "orphans"

### Orphan Resolution

- **Infrastructure prerequisite** (e.g., "SharinPix Setup") — annotate as enabler, link to the capabilities it enables
- **Genuinely missing from BVA** — add a capability or objective to cover it
- **Administrative/overhead** (e.g., "Project Management") — may intentionally not map to a BVA outcome. Note as expected.

### Severity

- SOW item with >100 hrs and no BVA coverage → **HIGH**
- SOW item with <50 hrs and no BVA coverage, clearly an enabler → **LOW**
- Infrastructure prerequisites → **LOW** (annotate only)

---

## Check 4: Hour Concentration Risk

**Goal:** Identify SOW items that are overloaded relative to what they're expected to deliver.

### Procedure

1. For each SOW line item in the mapping, count:
   - How many BVA capabilities reference it
   - How many BVA goals reference it
   - Total hours allocated

2. Flag when:
   - A single SOW item serves 3+ goals
   - Hours per capability < 20 (thin spread)
   - A SOW item's hours are bottom-quartile but its capability count is top-quartile

### Example (from Bob's/WES)

Reporting Enablement: 80 hrs serving 3 goals (A, B, C) with 3 distinct dashboard types.
→ **MEDIUM** risk: confirm during discovery if 80 hrs is realistic.

### Severity

- SOW item serving 3+ goals with <100 hrs → **HIGH**
- SOW item serving 2 goals with adequate hours → **MEDIUM**
- SOW item serving 1 goal → no flag

---

## Check 5: Missing Industry Standards

**Goal:** Ensure the BVA includes objectives/metrics that are standard for the client's industry.

### Procedure

1. Read `references/industry-checklists.md` for the client's vertical
2. For each [CORE] item, check if a matching objective exists in the BVA
3. For each [EXPECTED] item, check similarly
4. Report missing items with recommendation to add or explicitly note as out of scope

### Severity

- Missing [CORE] item → **HIGH**
- Missing [EXPECTED] item → **MEDIUM**
- Missing [IF APPLICABLE] item → **LOW** (suggest only)

---

## Check 6: Metric Quality

**Goal:** Each success metric should be specific, measurable, and achievable within scope.

### Procedure

For each metric in column K, evaluate:

1. **Specific:** Does it name a concrete thing to measure? Bad: "Improved efficiency." Good: "% of quotes sent within 24 hours of request."

2. **Measurable:** Can it be expressed as a number, percentage, or yes/no? If not, it's aspirational, not a metric.

3. **Achievable:** Is the underlying data available in Salesforce (or will be after implementation)? If the metric requires data from a system not in scope, flag it.

4. **Not duplicated:** Same metric shouldn't appear under multiple objectives (the capability can be shared, but each metric should be distinct).

### Severity

- Vague/unmeasurable metric → **HIGH** (rewrite)
- Metric requires out-of-scope data → **MEDIUM** (flag as external/manual)
- Minor wording improvement → **LOW**

---

## Check 7: Balanced Structure

**Goal:** The BVA hierarchy should be reasonably balanced.

### Procedure

Count objectives per goal:

- **<2 objectives** → Goal may be too narrow. Consider whether it should be merged with another goal.
- **>6 objectives** → Goal may be too broad. Consider splitting into two goals.
- **Any goal with 1 objective** → Almost certainly should be merged.

Count goals per Executive Priority:

- **<2 goals per EP** → EP may be too narrow
- **>4 goals per EP** → EP may be too broad

### Severity

- Goal with 1 objective → **HIGH**
- Goal with >6 objectives → **MEDIUM**
- EP with 1 goal → **MEDIUM**
- Slight imbalance (2 vs 5) → **LOW**

---

## Reporting Format

Write findings to the Coverage Report tab (or present inline if the user prefers):

```
| Check | Severity | Finding | Recommendation | Status |
|-------|----------|---------|----------------|--------|
| Redundancy | HIGH | Objectives A3 and B2 overlap ~85% | Combine into single objective under Goal A | Open |
| Scope | MEDIUM | "Profitability dashboards" has no dedicated SOW item | Absorbed into Reporting Enablement (80 hrs) — confirm hours | Open |
| Coverage | LOW | SharinPix Setup (41 hrs) not in BVA | Infrastructure enabler — annotate only | Resolved |
```

Present HIGH items first, then MEDIUM, then LOW. Offer to resolve each finding interactively.
