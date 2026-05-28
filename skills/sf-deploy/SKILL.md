---
name: sf-deploy
description: |
  End-to-end Salesforce metadata deploy workflow. Builds an MDAPI zip from a `force-app/main/default/` tree, runs a Check-Only validation deploy, then the real deploy, then generates a smoke-test checklist and confirms in-org. Wraps the manual Workbench cycle [USER_NAME] runs constantly on ECHO/Empire work.
  Use when: (1) [USER_NAME] has metadata ready and says "deploy this", "push to dev", "deploy to sandbox", "validate then deploy",
  (2) [USER_NAME] just generated metadata with `sf-metadata-from-spec` and the next step is shipping it,
  (3) [USER_NAME] says "build the zip", "package this for Workbench", "validate deploy", "run a Check Only",
  (4) [USER_NAME] wants to confirm what deployed: "what's in dev right now", "confirm deploy status", "what did I just push".
triggers: ["deploy this", "push to dev", "deploy to sandbox", "deploy to prod", "validate then deploy", "validate deploy", "check only deploy", "run a check only", "build the zip", "mdapi zip", "package for workbench", "smoke test deploy", "confirm deploy status"]
---

# Salesforce Deploy

Wrap the MDAPI deploy cycle [USER_NAME] runs by hand: zip → validate → deploy → confirm → smoke-test.

## Inputs Required

- **Source folder** — a `force-app/main/default/` tree, typically produced by `sf-metadata-from-spec` or already living in a project
- **Target org alias** — resolved the same way as the `salesforce` skill (default org unless [USER_NAME] specifies)
- **Deploy mode** — `validate` (Check Only), `deploy` (commit), or `both` (validate first, then deploy on success)

## Workflow

1. **Verify prerequisites.** `sf --version`, `sf org list --json` → confirm target org auth.
2. **Inspect the source tree.** Read `package.xml`. If missing, generate it from the folder contents and confirm with [USER_NAME] before zipping.
3. **Build the MDAPI zip.** Use the `sf project convert source` path or zip the tree directly — see [references/zip-build.md](references/zip-build.md) for both patterns and when to pick which.
4. **Validate deploy (Check Only).** Always run this first when mode is `both` or `validate`. If validation fails, surface the errors with file/line and stop.
5. **Deploy for real.** Only after validation succeeds (or [USER_NAME] explicitly says "skip validate"). Stream status until the deploy resolves.
6. **Confirm deployment.** Query `DeployRequest` via the Tooling API to verify the deploy actually committed (`Status: Succeeded`, `Check Only: false`, expected component count).
7. **Generate smoke-test checklist.** From the deployed components, produce a checklist [USER_NAME] runs in the org UI — see Smoke-Test Patterns below.
8. **Offer to ping the ClickUp task.** If the working folder is tied to an ECHO/Empire task, offer to drop a comment on the task with the deploy status and smoke-test results.

## sf CLI Commands

| Operation | Command |
|-----------|---------|
| Validate (Check Only) | `sf project deploy validate --source-dir force-app --target-org <alias> --json --wait 30` |
| Deploy | `sf project deploy start --source-dir force-app --target-org <alias> --json --wait 30` |
| Deploy with tests | `sf project deploy start --source-dir force-app --target-org <alias> --test-level RunLocalTests --json --wait 30` |
| Quick deploy validated bundle | `sf project deploy quick --job-id <validation-job-id> --target-org <alias> --json --wait 30` |
| Deploy status | `sf project deploy report --job-id <job-id> --target-org <alias> --json` |
| MDAPI deploy (legacy zip path) | `sf project deploy start --metadata-dir mdapi-zip --target-org <alias> --json --wait 30` |
| Build MDAPI zip from src tree | `sf project convert source --root-dir force-app --output-dir mdapi-out && (cd mdapi-out && zip -r ../deploy.zip .)` |

## Validate-First is the Default

Always run `deploy validate` before `deploy start` unless [USER_NAME] explicitly opts out. This is the muscle memory from the Workbench cycle — `Check Only ✓` then `Check Only ✗`.

If `validate` returns a `job-id`, prefer `deploy quick --job-id <id>` for the real deploy. It skips re-running the validation work the org already did. Falls back to a full `deploy start` if the job-id has expired (>10 minutes) or the validate-set differs from what's on disk.

## Smoke-Test Patterns

After every deploy, produce a checklist scoped to what just shipped. Examples — see [references/smoke-tests.md](references/smoke-tests.md) for the full catalog.

**Custom object deployed:**
1. App Launcher → search the object name → confirm tab is visible
2. Create a record → confirm required fields, defaults, page layout sections
3. Validation rules: deliberately violate each one, confirm the error fires at the right field with the configured message

**Permission set deployed:**
1. Setup → Permission Sets → confirm it exists
2. Manage Assignments → assign to [USER_NAME] → hard-refresh
3. Confirm object access, field-level access, and tab visibility match the spec

**Flow deployed:**
1. Setup → Flows → confirm active version matches what was deployed
2. Trigger the flow path that should succeed → confirm save works
3. Trigger the flow path that should block → confirm the custom error message fires

**Field added to existing object:**
1. Page layout: confirm field appears where it should
2. FLS: confirm the right profiles/permsets see it
3. Reports: confirm the field is available in the report type if relevant

## Confirming "What Actually Deployed"

[USER_NAME] hits this regularly — "did the second deploy with Check Only unchecked actually commit?" Verify with:

```bash
sf data query \
  --query "SELECT Id, Status, CheckOnly, NumberComponentsTotal, NumberComponentsDeployed, CreatedDate FROM DeployRequest ORDER BY CreatedDate DESC LIMIT 5" \
  --use-tooling-api --json --target-org <alias>
```

Look for the most recent row where `CheckOnly = false` and `Status = Succeeded`. Report component count and timestamp to [USER_NAME].

## Error Surfacing

When validate or deploy fails, parse `result.details.componentFailures[]` and present as a table:

| Component | File | Line | Problem |
|-----------|------|------|---------|

Don't dump raw JSON. Group by file when multiple failures hit the same file. Suggest the likely fix when the error is recognizable (e.g., "missing custom label", "field referenced before defined", "invalid formula syntax").

## Output Format

After every run, report:

- **What ran** — validate / deploy / both, target org alias
- **Result** — Succeeded / Failed, with job-id
- **Components** — count by type (e.g., "1 object, 3 fields, 2 validation rules, 1 permission set")
- **Smoke-test checklist** — generated from the deployed components
- **Open follow-ups** — anything the deploy didn't cover (e.g., "Lightning Record Page needs manual setup for conditional visibility on Job-type Freight Locations")

## Safety Rules

1. **Validate before deploy is the default.** Skip only when [USER_NAME] explicitly says "skip validate" or "force deploy".
2. **Production deploys require explicit confirmation.** If the resolved org alias points to a production org (no `sandbox` / `dev` / `staging` in the name, or `IsSandbox = false` from `Organization` query), surface a clear "PRODUCTION DEPLOY — confirm?" prompt before either validate or deploy.
3. **Destructive changes get a separate confirmation.** If the deploy includes a `destructiveChanges.xml`, list every component being removed and require a second confirmation.
4. **Never auto-run Apex tests against production** unless [USER_NAME] says so. Default `--test-level` is `NoTestRun` for sandboxes, `RunLocalTests` only on prod (and only with confirmation).
5. **Always include `--json`.** Machine-parseable output is required for the error-surfacing table.

## Gotchas

- **Wait timeout** — `--wait 30` is 30 minutes; large deploys may need more. If the command times out, use `deploy report --job-id` to keep polling.
- **MDAPI vs source format** — `sf project deploy start` accepts both. Prefer `--source-dir` for source-format trees (`force-app/main/default/`), `--metadata-dir` for unzipped MDAPI structure.
- **Workbench compatibility** — if [USER_NAME] specifically wants a Workbench-style `.zip`, use the `convert source` → `zip -r` pattern from the command table. The zip's top-level must contain `package.xml` (not a subfolder).
- **`Check Only` lies in the deploy report** — always verify with the Tooling API query above, not just the deploy-start return value.

## Setup

Requires `sf` CLI authenticated to the target org. Same auth as the `salesforce` skill — no separate setup needed.
