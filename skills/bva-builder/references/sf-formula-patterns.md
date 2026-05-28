# Salesforce Formula Patterns

Common formula patterns for BVA success metrics. Organized by metric type. Use during Phase 5 (SF Formulas) to draft column L content.

For each metric, provide one of:
- **Formula field syntax** — for metrics calculable as a formula field on a specific object
- **Report logic** — for metrics requiring reports/dashboards with grouping and filters
- **Custom field + formula** — when a custom field must be created first
- **"External/Manual"** — when the metric cannot be measured in Salesforce alone

---

## Cycle Time Metrics

**Pattern:** Measure elapsed time between two date/datetime fields.

```
// Quote cycle time (days)
// Object: Quote (or custom Quote__c)
Quote_Cycle_Days__c = Proposal_Sent_Date__c - CreatedDate

// Days to first follow-up after opportunity creation
// Object: Opportunity (needs rollup or trigger to populate)
First_Followup_Days__c = First_Activity_Date__c - CreatedDate

// Work order completion time
// Object: WorkOrder
Completion_Days__c = DATEVALUE(ClosedDate) - DATEVALUE(CreatedDate)

// Invoice cycle time (days from job completion to invoice)
// Object: WorkOrder (custom fields)
Invoice_Cycle_Days__c = Invoice_Date__c - Completion_Date__c
```

**Report alternative:** If dates live on different objects, use a joined report:
```
Report Type: Work Orders with Line Items
Filter: Status = Completed, Date range
Group by: Month, Work Type
Summary: AVG(Completion_Days__c)
```

---

## Conversion Rate Metrics

**Pattern:** Count of converted / count of total, expressed as percentage.

```
// Quote-to-close conversion
// Report logic (not a formula field — needs aggregation):
Report Type: Quotes
Group by: Status (Won vs Total)
Summary formula: WonQuotes:SUM / TotalQuotes:SUM * 100

// Booking conversion (lead → scheduled appointment)
// Report Type: Leads or custom Booking object
Filter: Created this quarter
Group by: Status
Summary: COUNT(Status = 'Scheduled') / COUNT(All) * 100

// Opportunity win rate
// Object: Opportunity
// Report: Group by StageName, filter IsClosed = TRUE
Win_Rate = COUNT(IsWon=TRUE) / COUNT(IsClosed=TRUE) * 100
```

---

## Utilization & Throughput Metrics

**Pattern:** Count of completed items per resource per time period.

```
// Jobs per tech per day
// Report Type: Service Appointments
Filter: Status = Completed, Date = TODAY (or date range)
Group by: ServiceResource.Name, Date
Summary: COUNT(Id) — then AVG across days

// Technician utilization (% of scheduled hours worked)
// Object: TimeSheetEntry (FSL)
// Report: SUM(Duration) per ServiceResource / Available Hours
// Note: Available Hours typically comes from Operating Hours config

// Billable utilization
// Object: TimeSheetEntry
Billable_Pct__c = SUM(Billable_Hours__c) / SUM(Total_Hours__c) * 100
```

---

## On-Time / SLA Compliance Metrics

**Pattern:** Compare actual datetime against scheduled/target datetime.

```
// On-time arrival (Service Appointment)
// Object: ServiceAppointment
On_Time__c = IF(ActualStartTime <= SchedStartTime + 0.0104, "On Time", "Late")
// Note: 0.0104 = ~15 minute grace period (15/1440)

// Case first response SLA
// Object: Case
First_Response_Hours__c = (First_Response_Date__c - CreatedDate) * 24
SLA_Met__c = IF(First_Response_Hours__c <= Target_SLA_Hours__c, TRUE, FALSE)

// Schedule adherence (task completed within planned window)
// Object: WorkOrderLineItem or custom Task
Schedule_Met__c = IF(CompletionDate <= Planned_End_Date__c, "On Time", "Late")
```

**Report:**
```
Report Type: Service Appointments
Filter: Status = Completed
Summary: COUNT(On_Time__c = "On Time") / COUNT(All) * 100
```

---

## Financial / Revenue Metrics

**Pattern:** Math on currency or number fields, often requiring rollup summaries.

```
// Gross margin per job
// Object: WorkOrder (custom fields)
Gross_Margin__c = (Revenue__c - Cost__c) / Revenue__c * 100

// Pricing variance (quoted vs actual)
// Object: QuoteLineItem or OpportunityLineItem
Price_Override_Pct__c = (UnitPrice - ListPrice) / ListPrice * 100

// Revenue leakage (% invoiced within SLA)
// Report: Work Orders WHERE Status = 'Completed'
// Summary: COUNT(Invoice_Cycle_Days__c <= 14) / COUNT(All) * 100

// Average ticket size
// Report Type: Work Orders
Filter: Status = Completed, Date range
Summary: AVG(Total_Revenue__c)
```

---

## Data Quality / Completeness Metrics

**Pattern:** Count populated fields / total fields as percentage.

```
// Record completeness score
// Object: Account (or any core object)
Data_Quality_Score__c = (
  IF(ISBLANK(Phone), 0, 1) +
  IF(ISBLANK(BillingStreet), 0, 1) +
  IF(ISBLANK(Industry), 0, 1) +
  IF(ISBLANK(Website), 0, 1) +
  IF(ISBLANK(OwnerId), 0, 1)
) / 5 * 100

// Adapt field list to client's key fields per object
// Typical key objects: Account, Contact, Opportunity, WorkOrder, ServiceAppointment
```

**Report:**
```
Report Type: Accounts (or target object)
Summary: AVG(Data_Quality_Score__c)
Group by: Owner, RecordType
```

---

## Adoption / Usage Metrics

**Pattern:** Measure system usage via login history, record creation, or activity completion.

```
// Platform adoption by role
// Report Type: Users with Login History
Filter: LastLoginDate >= LAST_N_DAYS:30
Group by: Profile.Name (or Role)
Summary: COUNT(DISTINCT UserId) / COUNT(Active Users in Role) * 100

// % of work closed in Salesforce (vs outside system)
// Object: WorkOrder
// Report: COUNT(Status = 'Completed') per month
// Compare against total jobs from dispatch system if available

// Activity logging compliance
// Report Type: Tasks and Events
Filter: CreatedDate = THIS_MONTH
Group by: Owner.Profile.Name
Summary: COUNT(Id) per user — flag users with zero
```

---

## Membership / Recurring Revenue Metrics

**Pattern:** Track attach rates and renewal rates for service agreements.

```
// Service agreement attach rate
// Object: Account or Opportunity
// Report: COUNT(Has_Service_Agreement__c = TRUE) / COUNT(All Accounts) * 100

// Renewal rate
// Object: Contract or custom ServiceAgreement__c
Renewal_Rate = COUNT(Status = 'Renewed') / COUNT(Status IN ('Renewed','Expired','Cancelled')) * 100

// Revenue from agreements vs one-time
// Report: Opportunities grouped by Type (Recurring vs One-Time)
Summary: SUM(Amount) per Type
```

---

## Notes for Column L

When writing to column L:
- Use Salesforce formula field syntax where possible (the formulas above)
- For report-based metrics, write: `Report: [Type] | Filter: [conditions] | Summary: [formula]`
- For metrics needing custom fields first, write: `Custom field: [Object].[Field__c] (type) → Formula: [expression]`
- For external/manual metrics, write: `External/Manual — [data source]`
- If a formula references custom fields that don't exist yet, note them explicitly
