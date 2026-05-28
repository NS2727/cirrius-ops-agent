# Engagement Configs

Standardized per-engagement configuration schema for Cirrius Ops Agent skills. Each engagement config provides branding, IDs, and routing information that skills use to resolve client-specific resources.

## Schema

See `_TEMPLATE.json` for the canonical schema. Key fields:

| Field | Type | Description |
|-------|------|-------------|
| `slug` | string | Unique identifier matching the project COP slug |
| `client_name` | string | Display name of the client |
| `project_name` | string | Display name of the project/engagement |
| `primary_color` | string | Hex color for primary branding (default: `#1a365d` Cirrius navy) |
| `secondary_color` | string | Hex color for secondary branding (default: `#e2a612` Cirrius gold) |
| `logo_path` | string | Relative path to client logo file |
| `clickup` | object | ClickUp workspace IDs for this engagement |
| `clickup.list_id` | string | Primary ClickUp list ID |
| `clickup.folder_id` | string | ClickUp folder ID |
| `clickup.space_id` | string | ClickUp space ID |
| `clickup.custom_fields` | object | Map of custom field names to UUIDs |
| `clickup.account_option_index` | number | Account dropdown option index for this engagement |
| `drive` | object | Google Drive folder IDs |
| `drive.folder_id` | string | Primary Drive folder for this engagement |
| `slack` | object | Slack channel routing |
| `slack.channel_id` | string | Primary Slack channel ID for notifications |
| `harvest` | object | Harvest time tracking |
| `harvest.project_id` | string | Harvest project ID for budget/hours data |
| `salesforce` | object | Salesforce IDs for Contact and Opportunity context |
| `salesforce.account_id` | string | Account to assign new Contacts to |
| `salesforce.primary_opportunity_id` | string | Optional — primary Opportunity for Contact Role linking |

## Slug Naming Convention

The slug matches the project COP slug, derived from the COP filename:

- `20_Projects/COP - Project Velocity.md` -> slug: `project-velocity`
- `20_Projects/COP - Andersen Field Rationalization.md` -> slug: `andersen-field-rationalization`

**Rule:** lowercase, hyphens for spaces, drop "COP - " prefix.

## Storage Location

Consultants create their own engagement config files at:

```
{vault_root}/20_Projects/Engagements/{slug}.json
```

For example:
- `20_Projects/Engagements/project-velocity.json`
- `20_Projects/Engagements/andersen-field-rationalization.json`

Engagement configs are personal (contain client-specific IDs, workspace references) and are **not committed** to the plugin repo. Each consultant maintains their own set.

## Resolution Path for Skills

Skills resolve engagement configs using the vault root path:

```
{vault_root}/20_Projects/Engagements/{slug}.json
```

The `{vault_root}` variable is already available in the skill execution context (same as vault-template path). Skills should:

1. Determine the engagement slug from context (meeting title keyword, user input, or COP reference)
2. Read `{vault_root}/20_Projects/Engagements/{slug}.json`
3. Extract the needed IDs and branding from the config
4. Fall back to Cirrius defaults (`#1a365d` / `#e2a612`) if no config matches

## Creating a New Engagement Config

1. Copy `_TEMPLATE.json` to `{vault_root}/20_Projects/Engagements/{slug}.json`
2. Fill in all fields relevant to the engagement
3. For ClickUp IDs: use `clickup_get_workspace_hierarchy` to find list/folder/space IDs
4. For Drive IDs: use `list_drive_items` to find folder IDs
5. For Slack: use `slack_search_channels` to find channel IDs
6. For Harvest: find the project ID in Harvest web UI or API

## Extensibility

This schema is a contract. Additional fields may be added in future PRDs (e.g., RAIDD list IDs, transcript folder IDs, PM list IDs). Skills should gracefully handle missing optional fields.
