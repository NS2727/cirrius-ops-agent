# Background COP Stamping

Author-namespaced selective merge of agent-generated Contact background into `Background_COP__c`. Multiple consultants stamp the same Contact without clobbering each other; re-stamping updates only the caller's section.

## Section Marker Format

Each author's content is wrapped in HTML-comment delimiters keyed on `user.email` from `cirrius-config.json`:

```
<!-- BEGIN background:[CIRRIUS_EMAIL] -->
## [USER_NAME]'s view — updated YYYY-MM-DD

[content — free markdown, no schema enforced]

<!-- END background:[CIRRIUS_EMAIL] -->
```

The delimiter key is always the full email address (e.g., `tim.harting@cirriussolutions.com`), never a display name or username.

## Stamp Algorithm

1. **Resolve author identity** — read `$VAULT/.claude/cirrius-config.json` → `user.email`. If missing, hard stop:
   > Cannot stamp: `user.email` not found in `cirrius-config.json`. Run `cirrius-personalize --reconfigure`.
2. **Find Contact** — query by email (preferred) or name:
   ```bash
   sf data query --query "SELECT Id, Background_COP__c FROM Contact WHERE Email = 'person@example.com'" --json --target-org <alias>
   ```
   If multiple matches, surface all to [USER_NAME] and ask which to stamp. If zero matches, see Contact Existence Cases below.
3. **Locate author's section** — use Python regex on the current `Background_COP__c` value:
   ```python
   import re
   pattern = re.compile(
       r'<!-- BEGIN background:' + re.escape(author_email) + r' -->.*?'
       r'<!-- END background:' + re.escape(author_email) + r' -->',
       re.DOTALL
   )
   ```
4. **Merge** — if pattern matches, replace in-place. If no match, append new section after existing content (preserve all other authors' blocks).
5. **Confirm with [USER_NAME]** — show the merged field value and get "Proceed?" before writing.
6. **Write back** — use the REST API approach (see Multiline Update Technique below).

### Optional: Verify-Then-Write

Off by default. When enabled (via `verify_write: true` in engagement config or explicit user request):
- After write, re-read `Background_COP__c`
- Confirm author's section is present
- Retry once if not; warn [USER_NAME] on second failure

## Contact Existence Cases

| Case | Condition | Behavior |
|------|-----------|----------|
| **Exists** | Query returns 1+ Contact | Use matched Contact (confirm with [USER_NAME] if >1 match) |
| **Missing + engagement context** | Zero results; engagement slug available with `salesforce.account_id` | Run de-dupe (see below) → if still no match, prompt [USER_NAME] to confirm creation under that Account → create Contact → stamp |
| **Missing + no context** | Zero results; no engagement slug or no `salesforce.account_id` | Warn: "Contact not found in Salesforce. No engagement context available to create one. SF stamping skipped — content written to vault only." |

## De-dupe Before Creation

**Always** run de-dupe before proposing Contact creation. Never auto-create.

```bash
# Search by name across Contact, Lead
sf data search --query "FIND {FirstName LastName} IN NAME FIELDS RETURNING Contact(Id, Name, Email, AccountId), Lead(Id, Name, Email)" --json --target-org <alias>
```

Surface all results to [USER_NAME]:
- If a match exists → use it (user confirms)
- If no match → offer to create (user confirms)
- If ambiguous → ask [USER_NAME] to pick or skip

## Engagement Config Lookup

When Contact creation is needed, read engagement config for SF context:

```
$VAULT/[PATHS.PROJECTS]/Engagements/{slug}.json
  → salesforce.account_id
  → salesforce.primary_opportunity_id
```

| Field | Purpose |
|-------|---------|
| `salesforce.account_id` | Account to assign new Contact to |
| `salesforce.primary_opportunity_id` | Optional — for linking Contact Role to primary Opp |

**Lazy-backfill:** If `salesforce` block is absent or fields are empty, prompt [USER_NAME] once:
> Engagement config for `{slug}` has no `salesforce.account_id`. Provide the Account Id (or skip SF stamping)?

If user provides values, write them to the engagement config file for future runs.

## Multiline Update Technique

`Background_COP__c` is a Long Text Area (131,072-char limit). The `sf data update record --values` flag is fragile with multiline content and apostrophes. Use the REST API with a JSON body file instead:

```bash
python3 -c "
import json, os, tempfile, subprocess, sys
body = {'Background_COP__c': sys.argv[1]}
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
    json.dump(body, f)
    fname = f.name
try:
    result = subprocess.run(
        ['sf','api','request','rest','--method','PATCH',
         '--url', f'/services/data/v60.0/sobjects/Contact/{sys.argv[2]}',
         '--body', fname, '--target-org', sys.argv[3]],
        capture_output=True, text=True)
    print(result.stdout or result.stderr)
finally:
    os.unlink(fname)
" "$merged_content" "$contact_id" "$org_alias"
```

This avoids all shell quoting issues with newlines, apostrophes, and special characters. Always use this approach for `Background_COP__c` — content is almost always multiline.

## Gotchas

- **Apostrophes in content** — `--values` breaks on single quotes (e.g., "O'Brien"). The REST API JSON body approach handles this safely.
- **131,072-char limit** — Before writing, check `len(merged_content)`. If at or near the limit, warn [USER_NAME] before proceeding.
- **`Background_COP__c` is null** — First stamp ever: no existing content to merge. Create a fresh section block, no regex needed.
- **SOSL vs SOQL for Contact lookup** — Use SOQL `WHERE Email = '...'` for exact match. Use SOSL only for de-dupe name search when email lookup returns zero.
- **Race condition** — If two agents stamp the same Contact simultaneously, last-write-wins within an author's section. The verify-then-write option mitigates but does not eliminate this.
- **`user.email` key name** — The config key is `user.email`, not `user.cirrius_email`. The `[CIRRIUS_EMAIL]` token resolves to this value at runtime.
