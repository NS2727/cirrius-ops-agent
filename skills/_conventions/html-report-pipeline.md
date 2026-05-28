# HTML Report Pipeline

Shared pipeline used by skills that produce branded HTML deliverables: **weekly-status-report**, **pre-read**, and **meeting-insights**. This document is the contract those skills comply with.

---

## Pipeline Steps

### Step 1: Gather Data from MCPs

The skill collects raw data from external systems using MCP tools:

- **ClickUp** — tasks, RAIDD items, custom field values
- **Google Calendar** — meeting events, attendees, agenda
- **Google Drive** — meeting transcripts, prior deliverables
- **Harvest** — budget hours, burn rates (via 1Password `op` CLI; falls back to `HARVEST_API_TOKEN` / `HARVEST_ACCOUNT_ID` env vars)
- **Slack** — channel context, prior discussions (meeting-insights only)

Not all skills use all sources. Each skill's SKILL.md documents which MCPs it requires.

### Step 2: Claude Synthesizes JSON Content

The skill (Claude) processes raw data into a structured JSON content object. This JSON follows a skill-specific schema (documented in each skill's `references/content-schema.md` if present) and contains:

- Display-ready text (summaries, bullet points, recommendations)
- Metadata (meeting name, date, attendees, engagement slug)
- Branding overrides (if the engagement config specifies non-default colors)

The JSON is written to a temporary file for the build script to consume.

### Step 3: Python Build Script Renders HTML

Each skill has a Python build script under `scripts/` that takes the JSON content file and produces a self-contained HTML file:

| Skill | Build Script |
|-------|-------------|
| meeting-insights | `scripts/build_meeting_insights_html.py` |
| weekly-status-report | `scripts/build_weekly_status_html.py` |
| pre-read | `scripts/build_pre_read.py` |

**Input:** `content.json` + engagement config + (optional) HTML template
**Output:** A single self-contained `.html` file with all CSS/JS/images inlined

Build scripts resolve engagement branding via the engagement config (see below).

### Step 4: pages-publisher Pushes to GitHub Pages

The calling skill invokes **pages-publisher** (utility/internal skill) to publish the HTML file:

```bash
PUBLISHER="$(dirname "$(dirname "$0")")/.claude/skills/pages-publisher"
python3 "$PUBLISHER/scripts/publish_to_pages.py" \
    --html-file "/path/to/generated.html" \
    --engagement-key "{{engagement_slug}}" \
    --output-name "descriptive-name-with-date" \
    --item-label "Human-Readable Label"
```

Add `--internal` for Cirrius-only content (never shared with clients).

**Output:** JSON with `url` (direct link) and `index_url` (engagement landing page).

See `pages-publisher/SKILL.md` for full argument reference and error handling.

### Step 5: Drive Upload (Optional)

The skill may upload the HTML file to Google Drive for redundancy:

- Use `create_drive_file` MCP tool
- Target folder from engagement config: `drive.folder_id`
- Drive is the primary delivery method; Pages URL is supplementary

### Step 6: Email Draft or Slack Post (Optional)

The skill may create a delivery notification:

- **Email:** Draft via `draft_gmail_message` Gmail MCP tool with the Pages URL in the body
- **Slack:** Post to the engagement's `slack.channel_id` using the Slack by Salesforce plugin
  (verify current tool name via `claude plugin list`; formerly `slack_send_message` under old MCP)
- Include the Pages URL as the primary link for recipients

---

## Engagement Config Resolution

Skills resolve per-engagement branding and IDs from engagement config files:

```
{vault_root}/20_Projects/Engagements/{slug}.json
```

The `{vault_root}` variable is the Obsidian vault root, already available in the skill execution context.

**Resolution flow:**

1. Determine the engagement slug from context (meeting title, user input, or COP reference)
2. Read `{vault_root}/20_Projects/Engagements/{slug}.json`
3. Extract needed fields (colors, logo, IDs, channel)
4. Fall back to Cirrius defaults if no config matches

**Cirrius defaults** (used when no engagement config is found):

| Field | Default |
|-------|---------|
| `primary_color` | `#1a365d` (Cirrius navy) |
| `secondary_color` | `#e2a612` (Cirrius gold) |
| `logo_path` | Cirrius logo bundled with skill assets |

See `_conventions/engagements/README.md` for the full schema and naming convention.

---

## HTML Template Contract

Build scripts produce self-contained HTML files. The branding injection pattern is consistent across all three skills:

### Token Replacement

Build scripts read the content JSON and inject values into the HTML structure. Content values are HTML-escaped before injection to prevent XSS.

### Base64 Logo Injection

Logos are embedded as data URIs so the HTML is fully self-contained (no external image requests):

```python
logo_path = config.get("logo_path", "")
with open(logo_path, "rb") as f:
    data_uri = f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
```

If the logo file is missing, the skill falls back to a text-only header.

### CSS Variable Injection from Engagement Config

Engagement colors are injected into the HTML as inline styles or CSS custom properties:

```python
primary = config.get("primary_color", "#1a365d")
secondary = config.get("secondary_color", "#e2a612")
primary_light = lighten_hex(primary, 0.15)  # Derived lighter shade for backgrounds
```

These colors control:

- Header/footer background
- Accent borders and highlights
- Button and link colors
- Section heading backgrounds

Build scripts include a `lighten_hex()` helper to derive lighter shades from the primary color for backgrounds and hover states.

---

## Session Logging

All skills that produce HTML deliverables **must** log to `50_Log/Session Scratch/session-scratch.md` as a final step, per CLAUDE.md Session Logging rules.

**Required log entries:**

```
[YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) Created: {output_file_path}
[YYYY-MM-DD HH:MM] ACTION ({{agent.name}}) Published: {pages_url}
```

Log the file creation and the Pages publish as separate entries. If Drive upload or email draft steps also execute, log those too.

---

## Adding a New HTML Report Skill

To create a new skill that follows this pipeline:

1. Create a `scripts/build_*.py` that accepts `content.json` and outputs self-contained HTML
2. Use engagement config for branding (resolve via `{vault_root}/20_Projects/Engagements/{slug}.json`)
3. Fall back to Cirrius defaults for colors and logo
4. Invoke pages-publisher for GitHub Pages publishing
5. Follow session logging conventions
6. Document MCP dependencies in your SKILL.md
