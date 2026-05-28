# Bob's/WES BVA — Reference Example

Real BVA built for Bob's Heating & Air Conditioning / WES (Washington Energy Services). Use this as the reference pattern for structure, golden metrics, SOW mapping, and lessons learned.

**Client:** Bob's Heating & Air Conditioning / WES (Washington Energy Services)
**Industry:** Home Services / HVAC + New Construction
**SOW:** Fractional Pod, 545 hrs/month x 8 months (Mar-Oct 2026), 4,356 total hours
**Salesforce Clouds:** Sales Cloud, Service Cloud, Field Service Lightning (FSL)

---

## Final BVA Structure (v0.4)

### 3 Executive Priorities

| # | Executive Priority | Goals |
|---|-------------------|-------|
| EP1 | Enterprise Continuity & Operational Alignment | A, B |
| EP2 | Field Productivity & Margin | C, D |
| EP3 | Customer Experience & Growth | E, F |

### 6 Strategic Goals, 27 Operational Objectives

| Goal | Title | Obj Count | Key Theme |
|------|-------|-----------|-----------|
| A | Modernize & unify the enterprise platform and data | 5 | Platform consolidation, data standardization, cross-division visibility |
| B | Establish operational cadence and executive visibility | 4 | Adoption, governance, reporting, change management |
| C | Improve quoting speed, pricing accuracy, and margin visibility | 6 | Quote cycle, pricing, profitability, revenue leakage |
| D | Maximize field technician productivity and job readiness | 5 | Throughput, scheduling, time entry, inventory, job packets |
| E | Enable lifecycle continuity from lot to post-install service | 4 | Floorplans, builder pricing, automation, cross-team visibility |
| F | Deliver a connected, proactive customer journey | 3 | Case management, customer communications, service documentation |

**Consolidation story:** Started with 37 objectives in v0.35. Combined overlapping ones (37->24), then added 3 missing ones (C6: revenue leakage, D6: parts/inventory, E4: installed-base data) for 27 total.

---

## Golden Metrics (1 per Goal)

| Goal | Golden Metric | Rationale |
|------|--------------|-----------|
| A | Data completeness on key objects (Account, Contact, WO) | If data is clean, everything downstream works. If not, nothing does. |
| B | Adoption by role — % of work closed in Salesforce | Adoption is the leading indicator. No adoption = no ROI from any other metric. |
| C | Quote cycle time — request to proposal sent | Single metric that captures quoting efficiency. Compresses to drive revenue velocity. |
| D | Jobs per tech per day | The throughput number executives track. Directly ties to revenue capacity. |
| E | % of lots with automated work package generated | Automation adoption proves the new-construction workflow is working end-to-end. |
| F | Case first response time | The one number that defines whether customer service is fast or slow. |

---

## SOW Mapping Highlights

### Key Numbers

- 37 BVA capabilities mapped to 32 SOW line items
- 4,353 unique SOW hours (SUMPRODUCT formula, 3 off from contract's 4,356 due to rounding)
- 6 optional SOW items excluded from BVA Phase 1

### Hour Decomposition Formula

The contract's 4,356 hours are not raw configuration hours. The decomposition:

```
Config Hours x 1.88 = Hours Subtotal
  (Discovery 18% + QA 14% + UAT 30% + Training 14% + Deploy 7% + PGL 5%)
Hours Subtotal x 1.22 = Total Hours
  (Engagement Management 22%)

Result: Config x ~2.29 = Total
```

This means the BVA mapping tab's capability-level hours already include the full multiplier. The mapping total should approximate the contract total.

### Risk Flags Found

1. **Reporting Enablement (80 hrs)** — serving 3 goals (A, B, C) with 3 distinct dashboard types. MEDIUM risk.
2. **Additional Automation (413 hrs)** — broadest scope item, cross-cutting across goals A, C, D. Needs clear discovery scoping.
3. **Goal D is heaviest** by SOW weight — touches more individual line items than any other goal. Stress-test assumptions.

### Multi-Objective Capabilities

- DEV - Acumatica Integration (523 hrs) — Goals A, C
- Additional Automation (413 hrs) — Goals A, C, D
- Data Enablement (115 hrs) — Goals A, B, D
- Salesforce PMT (126 hrs) — Goals D, E
- SharinPix - Retail Forms (172 hrs) — Goals D, F

---

## Salesforce Formula Examples (from Column L)

Best examples from the Bob's/WES BVA:

| Metric | Formula / Report Logic |
|--------|----------------------|
| Quote cycle time | `Quote_Cycle_Days__c = Proposal_Sent_Date__c - CreatedDate` on Quote |
| Pricing override rate | `(UnitPrice - ListPrice) / ListPrice * 100` on QuoteLineItem |
| On-time start | `IF(ActualStartTime <= SchedStartTime + 0.01, 'On Time', 'Late')` on ServiceAppointment |
| Data quality score | `(IF(ISBLANK(F1),0,1) + IF(ISBLANK(F2),0,1) + ...) / N * 100` on Account |
| Revenue capture | `COUNT(WO WHERE Status='Completed' AND Invoice_Cycle_Days__c <= 14) / COUNT(WO WHERE Status='Completed') * 100` — report logic |
| Jobs per tech per day | `Report: Service Appointments | Filter: Status=Completed | Group: Resource, Date | Summary: COUNT` |
| Adoption by role | `Report: Users with Login History | Filter: Last 30 days | Group: Profile | Summary: COUNT(DISTINCT)` |

---

## Lessons Learned

### Process

1. **Start with objectives, not capabilities.** Define what outcomes matter before listing Salesforce features. Capabilities flow from objectives, not the other way around.

2. **SOW mapping is the credibility test.** If a capability doesn't trace to a SOW line item, it's either aspirational (mark as Roadmap) or absorbed (document where). Every dollar of SOW spend should serve a defined outcome.

3. **Consolidation before addition.** Always review existing objectives for overlap before adding new ones. The Bob's/WES BVA went from 37->24->27 — net reduction even after adding 3 new objectives.

4. **Golden metrics emerge from the full picture.** Don't try to pick golden metrics before the full hierarchy and SF formulas are drafted. The right metric becomes obvious after you see what's measurable.

### Technical

1. **Blank separator rows cause off-by-one errors.** When writing data programmatically to a BVA sheet, ALWAYS read the target range first to confirm row alignment. The Bob's/WES session had a systematic off-by-one bug in column L formulas because of this.

2. **Merged cells can't be created via MCP.** Write content to the top-left cell of where a merge should be, and note for the user to merge manually. Don't try to work around this.

3. **SUMPRODUCT for unique totals.** When SOW items appear in multiple capability rows, a simple SUM double-counts. Use: `=SUMPRODUCT((MATCH(D:D,D:D,0)=SEQUENCE(ROWS(D:D)))*E:E)` to sum only the first occurrence of each SOW item.

4. **Hour reconciliation is always worth doing.** Even a 3-hour rounding difference (4,353 vs 4,356) should be explained. Clients will ask.

5. **PDF tables may be images.** Contract PDFs sometimes embed tables as images rather than text. If text extraction returns nothing, try alternative extraction methods or ask the user to provide a Google Doc/Sheet version.
