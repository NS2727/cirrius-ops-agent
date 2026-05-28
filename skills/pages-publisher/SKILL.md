---
name: pages-publisher
description: >
  Publish self-contained HTML files to GitHub Pages for direct browser viewing.
  Called by other skills (meeting-insights, pre-read, weekly-status-report) after HTML generation.
  Supports external (client-visible) and internal (Cirrius-only) publishing. Returns a clickable URL.
  Not user-invocable — always called by another skill.
internal: true
---

# Pages Publisher

Publish HTML deliverables to GitHub Pages so recipients can view them via a direct link instead of downloading from Google Drive. Supports two target repos: **external-artifacts** (client-visible) and **internal-artifacts** (Cirrius-only).

## Prerequisites

### Git SSH Key

The publish script pushes to GitHub via SSH. You must have an SSH key configured for your GitHub account:

1. Generate a key (if you don't have one): `ssh-keygen -t ed25519 -C "your-email@example.com"`
2. Add the public key to your GitHub account: [GitHub SSH key settings](https://github.com/settings/keys)
3. Test the connection: `ssh -T git@github.com`

The script clones the artifacts repos to `~/external-artifacts` and `~/internal-artifacts` automatically on first use.

## Constants

### External (default — client-facing)

| Key | Value |
|-----|-------|
| Repo Path | `~/external-artifacts` |
| Repo Remote | `git@github.com:CirriusSolutions/external-artifacts.git` |
| Pages Base URL | `https://cirriussolutions.github.io/external-artifacts` |
| Publish Script | `scripts/publish_to_pages.py` |

### Internal (Cirrius-only meetings)

| Key | Value |
|-----|-------|
| Repo Path | `~/internal-artifacts` |
| Repo Remote | `git@github.com:CirriusSolutions/internal-artifacts.git` |
| Pages Base URL | `https://cirriussolutions.github.io/internal-artifacts` |

## Usage

### External (default):

```bash
PUBLISHER="$(dirname "$(dirname "$0")")/.claude/skills/pages-publisher"
python3 "$PUBLISHER/scripts/publish_to_pages.py" \
    --html-file "/path/to/generated.html" \
    --engagement-key "{{engagement_slug}}" \
    --output-name "Client + Cirrius - SteerCo Pre Read - 2026.04.10" \
    --item-label "SteerCo Pre Read"
```

### Internal (Cirrius-only meetings — add `--internal`):

```bash
python3 "$PUBLISHER/scripts/publish_to_pages.py" \
    --html-file "/path/to/generated.html" \
    --engagement-key "{{engagement_slug}}" \
    --output-name "engagement - cirrius - meeting-insights - alignment - 2026-04-15" \
    --item-label "Internal: Team Alignment" \
    --internal
```

Use `--internal` when the artifact should never be visible to clients — e.g., internal team alignment meetings, Cirrius-only standups. The meeting-insights skill detects this automatically based on meeting title prefix (`"Internal:"`) or attendee list.

### Arguments

| Arg | Required | Description |
|-----|----------|-------------|
| `--html-file` | Yes | Absolute path to the HTML file to publish |
| `--engagement-key` | Yes | Engagement slug (e.g., from engagement config) — used as subdirectory |
| `--output-name` | Yes | Human-readable name — converted to URL slug |
| `--display-name` | No | Human-friendly engagement name for index page heading. Falls back to titlecased engagement key. |
| `--item-label` | No | **Recommended.** Explicit label for this artifact in the engagement index (e.g., "NorthForce Phase I Project Team Meeting", "Weekly Status Report"). If omitted, derived from display-name or output-name — which can produce poor labels. All calling skills should pass this. |
| `--internal` | No | Route to `internal-artifacts` repo instead of `external-artifacts`. Use for Cirrius-only content. |
| `--repo-path` | No | Override repo location (default: `~/external-artifacts`, or `~/internal-artifacts` if `--internal`) |
| `--regenerate-index-only` | No | Regenerate the engagement index without publishing a new artifact |

### Output

JSON printed to stdout:

```json
{"success": true, "url": "https://cirriussolutions.github.io/external-artifacts/slug/file-a3f7c291.html", "index_url": "https://cirriussolutions.github.io/external-artifacts/slug/", "path": "slug/file-a3f7c291.html"}
```

With `--internal`:
```json
{"success": true, "url": "https://cirriussolutions.github.io/internal-artifacts/slug/file-d7299eb0.html", "index_url": "https://cirriussolutions.github.io/internal-artifacts/slug/", "path": "slug/file-d7299eb0.html"}
```

- `url` — direct link to the published deliverable
- `index_url` — engagement landing page listing all published deliverables (auto-generated on each publish, newest first)

On failure:
```json
{"success": false, "error": "error description"}
```

## Engagement Config

The publish script loads per-engagement branding from `references/engagements/{key}.json`. See `references/engagements/_publish-config-TEMPLATE.json` for the schema. Note: this is distinct from `_conventions/engagements/_TEMPLATE.json`, which defines the full vault engagement schema. These configs control index page branding (colors, logo, section grouping).

Consultants should create their engagement configs at `20_Projects/Engagements/{slug}.json` in their vault (see `_conventions/engagements/` for the full schema). The pages-publisher config is a subset focused on publishing branding.

## Error Handling

- If the publish script fails, the calling skill MUST log the error and continue.
- Drive upload remains the primary delivery method; Pages is supplementary.
- Common failures: no network, SSH key issues, repo not cloned. All are non-fatal.

## Security Model

### External artifacts
- Repo is **private** (source files not publicly visible)
- Pages are **public** (anyone with the URL can view)
- UUID suffix on filenames prevents URL guessing
- Same security model as "anyone with the link" Google Drive sharing

### Internal artifacts
- Repo is **private** (source files not publicly visible)
- Pages are **public** (anyone with the URL can view) — security relies on UUID suffix obscurity and the fact that URLs are only shared with Cirrius team members
- **Never share internal-artifacts URLs with clients**
