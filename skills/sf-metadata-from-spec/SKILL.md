---
name: sf-metadata-from-spec
description: |
  Translate ticket-style Salesforce design specs (custom objects, fields, validation rules, page layouts, flows) into deploy-ready MDAPI metadata. Reads a structured prose spec (e.g., a ClickUp ticket overview, a Google Doc, an Aha! feature) and produces a complete `force-app/main/default/` tree plus a `package.xml` that can be handed to the `sf-deploy` skill.
  Use when: (1) [USER_NAME] pastes or links a Salesforce design spec and says "build the metadata", "scaffold this", "generate the objects", "turn this into deploy artifacts",
  (2) [USER_NAME] has a ClickUp task with an Overview describing new objects/fields/VRs and wants the MDAPI bundle,
  (3) [USER_NAME] is starting a new ECHO/Empire/RAISE story and the next step is metadata creation,
  (4) [USER_NAME] says "generate the custom object", "scaffold the validation rules", "build the page layout", "metadata from this spec".
triggers: ["build the metadata", "scaffold this", "generate the objects", "generate metadata", "metadata from spec", "scaffold validation rules", "build the custom object", "build the page layout", "build the flow from spec", "turn this ticket into metadata", "mdapi from spec"]
---

# Salesforce Metadata from Spec

Turn a written design spec into a deploy-ready Salesforce metadata bundle. Output feeds directly into `sf-deploy`.

## Inputs Accepted

- ClickUp task URL or task ID (skill reads via `clickup_get_task`)
- Pasted prose ticket overview (the Mat Depreciation / Inventory Valuation Ledger pattern)
- Google Doc URL (skill reads via `google-workspace`)
- A markdown/.txt file in the working folder

Whichever the source, the spec is expected to describe one or more of: custom objects, fields, validation rules, page layouts, before-save flows, permission sets, tabs.

## Workflow

1. **Parse the spec.** Extract the structured intent into a normalized plan. See [references/spec-parsing.md](references/spec-parsing.md) for the parsing checklist and common ticket patterns.
2. **Confirm the plan with [USER_NAME]** before writing any metadata. Show a compact summary:
   - Objects (name, label, plural, sharing model, reporting/history)
   - Fields per object (api name, type, length/precision/scale, required, default, lookup target)
   - Validation rules (api name, formula, error message, error location)
   - Page layouts (sections, conditional visibility)
   - Flows (trigger object, before/after, decision logic)
   - Permission sets (name, object access, field-level access, tab visibility)
   - Tabs (custom object tab + icon motif)
3. **Ask the disambiguating questions** the spec doesn't answer. Common gaps:
   - Sharing model (Private / Public Read / Public Read-Write)?
   - Field history tracking on which fields?
   - Tab icon (motif number, e.g., `Custom20: Custom20`)?
   - Permission set name and assignment scope?
   - Starting number for auto-number names (0 or 1)?
4. **Generate metadata** under `force-app/main/default/` in the working folder. Use the canonical structure documented in [references/metadata-layout.md](references/metadata-layout.md).
5. **Generate `package.xml`** listing every component with the correct API version (default `v60.0`, override if the org pins another).
6. **Hand off to `sf-deploy`** — the bundle is ready. Do not deploy from this skill.

## Output Layout

```
<working-folder>/
├── force-app/main/default/
│   ├── objects/<Object__c>/
│   │   ├── <Object__c>.object-meta.xml
│   │   ├── fields/<Field__c>.field-meta.xml
│   │   ├── validationRules/<VR_Name>.validationRule-meta.xml
│   │   └── recordTypes/... (if needed)
│   ├── flows/<Flow_Name>.flow-meta.xml
│   ├── layouts/<Object__c-Layout>.layout-meta.xml
│   ├── permissionsets/<Name>.permissionset-meta.xml
│   └── tabs/<Object__c>.tab-meta.xml
└── package.xml
```

## Naming Conventions

Cirrius-house rules — apply unless the spec overrides:

- Custom object API names: PascalCase + `__c` (`Depreciation_Rate__c`)
- Custom field API names: snake_case + `__c` (`Daily_Depreciation_Rate__c`)
- Validation rule names: `VR_<Intent>` (`VR_EndAfterStart`, `VR_RateNonNegative`)
- Flow names: `<Object>_<Trigger>_<Intent>` (`DepreciationRate_BeforeSave_NoOverlap`)
- Permission set names: `<Object> Admin` / `<Object> Read Only`

See [references/cirrius-naming.md](references/cirrius-naming.md) for the full list.

## Field Type Defaults

When the spec doesn't pin a type, default to:

| Spec phrase | Field type |
|-------------|-----------|
| "rate" / "percent" | Currency(18,4) — precision/scale tuned to rate math |
| "amount" / "value" | Currency(18,2) |
| "quantity" / "qty" / "count" | Number(18,0) |
| "date" | Date (Datetime only if time of day matters) |
| "active" / "enabled" / "flag" | Checkbox, default `false` unless spec says otherwise |
| "name" / "label" | Text(80) — or Auto Number if the spec says "auto-generate" |
| "type" / "category" | Picklist (ask for values if the spec doesn't list them) |
| "owner" / "assigned to" | Lookup(User) |
| "related to <object>" | Lookup(<object>) — Master-Detail only if explicitly required |

## Validation Rule Patterns

Common formulas to reach for first — see [references/vr-patterns.md](references/vr-patterns.md) for the full library:

- Date ordering: `AND(NOT(ISBLANK(End__c)), End__c < Start__c)`
- Non-negative: `Field__c < 0`
- Zero-implies-zero: `AND(Qty__c = 0, Value__c != 0)`
- Conditional by Freight Location Type: wrap the predicate in `AND(TEXT(Freight_Location__r.Type__c) = 'Yard', ...)`

## Before-Save Flow Patterns

When the spec calls for "prevent overlapping ranges per <X>" or "no duplicate active per <X>", produce a before-save record-triggered flow that:

1. Gets matching records (`Get Records`) on the same parent with overlap predicate
2. Decision: if collection size > 0 → block
3. Custom Error element with the spec's error message

See [references/flow-patterns.md](references/flow-patterns.md) for the full XML scaffold.

## Page Layout Generation

The spec usually describes sections, field order, and conditional visibility. Translate to layout metadata:

- Each section → `<layoutSections>` element with `<layoutItems>` per field
- Conditional visibility ("show only when Type = Job") → emit the layout fields; visibility is enforced by a Lightning Record Page or by component visibility rules. **Note this in the handoff** — page layout XML alone won't honor conditional visibility on Lightning pages; flag it for [USER_NAME] so they can build the Lightning Record Page after deploy.

## Permission Set Defaults

When the spec says "Grant <team> edit permissions", scaffold a permission set that:

- Grants object CRU on the new object (Delete only if explicitly requested)
- Grants FLS read+edit on every custom field on the object
- Grants tab visibility (`Available` + `Visible`)
- No profile changes — Cirrius pattern is always permission set, never profile

## Output Format

After generation, report to [USER_NAME]:

- Tree view of generated files (file count per category)
- `package.xml` component count
- **Open questions / assumptions** — anything the spec didn't fully answer that the skill defaulted on
- **Next step** — "Run `sf-deploy` against this folder to validate and deploy"

## Safety Rules

1. **Never write metadata before [USER_NAME] confirms the plan.** Step 2 is non-skippable.
2. **Never overwrite existing `.object-meta.xml` or `.field-meta.xml`** in the target folder without explicit confirmation — fields that exist in the org but get redefined here can drop data on deploy.
3. **Flag destructive deploys** — if the plan removes or renames an existing field, surface it as a blocker before generating.
4. **No org connection from this skill.** This is purely a code-generation skill. All org I/O happens in `sf-deploy`.

## Setup

No external dependencies. Skill writes plain XML files to the working folder. Pair with `sf-deploy` for the deploy half of the loop.
