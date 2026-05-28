---
name: salesforce
description: |
  Read, create, update, and delete records in the Salesforce org via sf CLI. Runs SOQL queries, SOSL searches, surfaces reports, and attaches notes to records.
  Use when: (1) [USER_NAME] mentions CRM objects: Accounts, Contacts, Opportunities, Cases, Leads, Tasks,
  (2) [USER_NAME] says "in Salesforce", "in our CRM", "SF record", "pipeline", "open opps",
  (3) [USER_NAME] wants to log activity, update a deal, find a contact, or pull a report,
  (4) [USER_NAME] says "attach a note", "log call notes", "post-meeting summary on the account",
  (5) [USER_NAME] wants to search across Salesforce: "find everything related to [company/name]".
triggers: ["salesforce", "in our CRM", "SF record", "pipeline", "open opps", "log activity", "update deal", "find contact", "pull report", "attach note", "log call notes", "stamp to salesforce", "background cop", "update contact background", "stamp contact"]
---

# Salesforce Skill

Manage [USER_NAME]'s Salesforce CRM data via the `sf` CLI (Salesforce DX).

## Setup Verification

Before any operation, verify:
```bash
sf --version
# If not installed: brew install salesforce/cli/sf (macOS)
#                   npm install -g @salesforce/cli (Windows)
sf org list
# If no orgs: sf org login web --alias cirrius-prod --set-default
```

## Org Resolution

At the start of any Salesforce request, resolve the target org:
```bash
sf org list --json
```

Resolution rules:
1. **Explicit alias** — "[USER_NAME] says production/sandbox/staging" → use matching alias
2. **Default org** — No signal → use org where `isDefault: true`
3. **Ask if ambiguous** — Multiple orgs with no context clue → ask [USER_NAME]

Once resolved, every `sf` command uses `--target-org <alias>` (or omits it for the default).

## Intent Router

| [USER_NAME] says... | Action |
|-------------|--------|
| "query Accounts", "show Opportunities" | SOQL Query |
| "find everything about Acme" | SOSL Search |
| "create a Task", "log activity" | Record Create (confirm first) |
| "update the deal", "change stage" | Record Update (confirm first) |
| "delete that lead" | Record Delete (confirm first) |
| "pull a report", "pipeline report" | Find & Run Report |
| "attach a note", "log call notes" | Create Note |

## sf CLI Commands

| Operation | Command |
|-----------|---------|
| SOQL query | `sf data query --query "SELECT Id, Name FROM Account LIMIT 10" --json --target-org <alias>` |
| SOSL search | `sf data search --query 'FIND {term} IN ALL FIELDS RETURNING Account,Contact,Opportunity,Case' --json --target-org <alias>` |
| Create record | `sf data create record --sobject Task --values "Subject='Follow up' WhatId='001...' ActivityDate='2026-05-01'" --json --target-org <alias>` |
| Update record | `sf data update record --sobject Opportunity --record-id 006... --values "StageName='Closed Won' CloseDate='2026-04-30'" --json --target-org <alias>` |
| Delete record | `sf data delete record --sobject Lead --record-id 00Q... --json --target-org <alias>` |
| List reports | `sf data query --query "SELECT Id, Name FROM Report WHERE Name LIKE '%pipeline%' LIMIT 50" --json --target-org <alias>` |
| Run report | `sf api request rest --method GET --url "/services/data/v60.0/analytics/reports/<id>?includeDetails=true" --target-org <alias>` |
| Create note | Two-step: see Notes section below |

## When to Use SOQL vs SOSL

Use SOQL when:
- You know the object type (Opportunity, Account, Contact, etc.)
- You want specific fields, filters, aggregates, or sorting
- You're building a pipeline view, activity log, or targeted lookup

Use SOSL when:
- The user says "find everything about Acme" or "search for john@acme.com"
- You don't know which object holds the record
- Cross-object lookups where a single name might appear in Contacts, Accounts, AND Opps

## Execution Rules

### Always confirm before mutating

Before running `sf data create record`, `sf data update record`, or `sf data delete record`, show the user what will happen and get confirmation:

> Creating Task: Subject="Follow up with Acme", Due=2026-03-01, Related to: Acme Corp (001abc...)
> Proceed?

`sf data delete record` requires extra care — state clearly what will be permanently removed.

### Finding records before updating or deleting

Never assume a record Id. If you don't have it, run `sf data query` or `sf data search` first. If multiple results come back, confirm the correct record with the user before proceeding.

### Finding a report before running it

If the user says "run the Q1 pipeline report" and you don't have the Id:
1. `sf data query --query "SELECT Id, Name FROM Report WHERE Name LIKE '%Q1 pipeline%'" --json --target-org <alias>`
2. Confirm which report with the user if ambiguous
3. `sf api request rest --method GET --url "/services/data/v60.0/analytics/reports/<id>?includeDetails=true" --target-org <alias>`

### Unknown field names

Salesforce uses API names (CloseDate, StageName, AccountId, My_Field__c).
If a mutation fails on a field, self-heal with:
```bash
sf data query --query "SELECT QualifiedApiName, Label FROM FieldDefinition WHERE EntityDefinition.QualifiedApiName = 'ObjectName' LIMIT 100" --json --target-org <alias>
```

### SOQL tips

- Pagination handled automatically — no cursor logic needed
- Date literals: TODAY, THIS_WEEK, THIS_QUARTER, LAST_N_DAYS:30
- Relationships: `SELECT Name, Account.Name FROM Contact`
- Aggregates: `SELECT StageName, SUM(Amount) total FROM Opportunity GROUP BY StageName`
- Avoid SELECT * — pick only needed fields

### Report results parsing

- Tabular rows: `result['factMap']['T!T']['rows']`
- Summary report: iterate `result['factMap']` — keys are group paths like `0!T`
- Column labels: `result['reportMetadata']['detailColumns']`
- Summarize headline metric first, offer drill-down

### Notes

Creating a note is a two-step process (ContentNote + ContentDocumentLink):
```bash
# Step 1: Create the ContentNote (body must be base64-encoded)
ENCODED=$(python3 -c "import base64,sys; print(base64.b64encode(sys.argv[1].encode()).decode())" "Note body text")
sf data create record --sobject ContentNote --values "Title='Call Notes 2026-04-29' Content='$ENCODED'" --json --target-org <alias>

# Step 2: Link to parent record (use ContentNote Id from step 1)
sf data create record --sobject ContentDocumentLink --values "ContentDocumentId='<note_id>' LinkedEntityId='<parent_id>' ShareType='V' Visibility='AllUsers'" --json --target-org <alias>
```
Note appears in the record's Files and Notes related list.

### Error handling

All `sf` commands emit JSON to stdout. On error, exit code is non-zero AND JSON contains `"status": 1` with `"message"` field:
```bash
# Capture stdout only — sf --json puts error info in JSON stdout; stderr is noise
result=$(sf data query --query "..." --json --target-org <alias>)
sf_exit=$?
if [[ $sf_exit -ne 0 ]]; then
  sf_msg=$(echo "$result" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('message','unknown error'))" 2>/dev/null || echo "sf exited $sf_exit — run the command manually for details")
  echo "sf error: $sf_msg"
  # Surface error to [USER_NAME] and stop
fi
```

## Output Format

- Single record: prose summary with key fields
- Multiple records (<=10): markdown table
- Multiple records (>10): summary stats + top 5, offer full export
- SOSL results: grouped by object type
- Reports: lead with headline metric, then supporting breakdown
- Mutations: confirm success with returned Id and what changed
- Notes: confirm "Note attached to [Record Name] (Id)"

## Common Patterns

### Cross-object company lookup
```bash
sf data search --query 'FIND {Acme Corp} IN ALL FIELDS RETURNING Account,Contact,Opportunity,Case' --json --target-org <alias>
```

### Pipeline snapshot
```bash
sf data query --query "SELECT StageName, COUNT(Id) count, SUM(Amount) total FROM Opportunity WHERE IsClosed=false AND CloseDate=THIS_QUARTER GROUP BY StageName ORDER BY SUM(Amount) DESC" --json --target-org <alias>
```

### Log a follow-up task
```bash
# 1. Get the WhatId
sf data query --query "SELECT Id, Name FROM Account WHERE Name LIKE '%Acme%'" --json --target-org <alias>
# 2. Create the task (confirm with [USER_NAME] first)
sf data create record --sobject Task --values "Subject='Follow up' WhatId='001...' ActivityDate='2026-05-01' Status='Not Started' Priority='Normal'" --json --target-org <alias>
```

### Attach post-call notes to an account
```bash
# 1. Find the Account
sf data query --query "SELECT Id, Name FROM Account WHERE Name LIKE '%Acme%'" --json --target-org <alias>
# 2. Create the note (two-step, see Notes section)
```

### Find and run a report by name
```bash
# 1. Search for report
sf data query --query "SELECT Id, Name FROM Report WHERE Name LIKE '%pipeline%'" --json --target-org <alias>
# 2. Confirm with [USER_NAME]
# 3. Run it
sf api request rest --method GET --url "/services/data/v60.0/analytics/reports/00O...?includeDetails=true" --target-org <alias>
```

### Delete a duplicate lead
```bash
# 1. Find duplicates
sf data query --query "SELECT Id, Name, Email FROM Lead WHERE Email = 'dupe@example.com'" --json --target-org <alias>
# 2. Confirm which record is the duplicate with [USER_NAME]
# 3. Delete
sf data delete record --sobject Lead --record-id 00Q... --json --target-org <alias>
```

## Background COP Stamping

Persist agent-generated Contact background to `Background_COP__c` using author-namespaced HTML-comment sections. Invoke when a caller skill (e.g., meeting-participant-research) hands off research content to stamp into Salesforce.

| [USER_NAME] says... | Action |
|-------------|--------|
| "stamp background to SF", "update contact background" | Stamp content to `Background_COP__c` on a specific Contact |
| "stamp contact", "background cop" | Same — resolve Contact first, then stamp |

### Algorithm

1. Resolve `[CIRRIUS_EMAIL]` from `cirrius-config.json` → author identity for section delimiters
2. Find Contact by email/name via `sf data query` — confirm with [USER_NAME] if multiple matches
3. Read current `Background_COP__c` → locate author's `<!-- BEGIN/END background:email -->` block via regex
4. Replace author's section in-place (or append if first stamp) — other authors' sections untouched
5. Confirm merged content with [USER_NAME], then write via REST API (`sf api request rest --method PATCH`)

### sf CLI Commands for Stamping

| Operation | Command |
|-----------|---------|
| Query Background_COP__c | `sf data query --query "SELECT Id, Background_COP__c FROM Contact WHERE Email = '...'" --json --target-org <alias>` |
| Update Background_COP__c | Use REST API with JSON body file — see reference doc for safe multiline write pattern |

### Contact Not Found

- **With engagement context** — de-dupe search first, then offer to create under `salesforce.account_id` from engagement config (user confirms)
- **Without engagement context** — warn SF skipped, write to vault only

See [background-cop-stamping reference](references/background-cop-stamping.md) for full algorithm, Contact creation cases, de-dupe pattern, and multiline update technique.

## Gotchas

- **SOSL curly braces** — `FIND {term}` uses literal curly braces (SOSL syntax, not shell variables). Use single quotes around the full `--query` argument to avoid shell expansion
- **Note body encoding** — `ContentNote.Content` requires base64 encoding. Use inline python3 for unicode safety
- **API version** — Report endpoint uses `v60.0`. Override with `--api-version` if the org requires a different version
- **`--json` flag** — Always include `--json` for machine-parseable output
- **Multi-org** — Always resolve org alias before running commands. Use `--target-org` explicitly when working with non-default orgs

## Safety Rules

1. **NEVER mutate without confirmation** — Always show what will change, ask "Proceed?"
2. **NEVER delete without explicit confirmation** — State exactly what will be removed
3. **Verify record identity** — If multiple matches, confirm the right one with [USER_NAME]
4. **No bulk deletes** — Delete one record at a time, each with confirmation

## Setup

Requires `sf` CLI authenticated. Run `sf --version` to verify installation.

Auth: `sf org login web --alias cirrius-prod --set-default`
