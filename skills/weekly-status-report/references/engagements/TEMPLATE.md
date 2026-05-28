# Engagement Config: {Client Name}

> Copy this file to `references/engagements/{key}.md` and fill in every field.
> Replace all `{placeholders}` and `TBD` values before running the skill.
> Required fields are marked **required** — the skill will stop and report if any are missing or TBD.

---

## Identity *(required)*

| Key | Value |
|-----|-------|
| Engagement Key | `{short-key}` — lowercase, no spaces (e.g., `acme`, `northforce`) |
| Display Name | `{Project or Engagement Name}` — used in report title and email subject |
| Phase | `{Phase I / 2026 H1 / etc.}` — appears in report subtitle |
| Client | `{Client Company Name}` — used for file naming (`{Client} + Cirrius - ...`) |
| Engagement Type | `{Salesforce Implementation / Managed Services / Project Delivery}` — drives dashboard layout. Anything containing "Managed Services" uses the managed services path; everything else uses the implementation path. |

---

## Branding *(required)*

Extract colors directly from the client logo. Use a color picker — do not guess.

| Key | Value |
|-----|-------|
| Primary Color | `#{hex}` — dominant brand color (used for header, section borders) |
| Secondary Color | `#{hex}` — accent color (used for workstream tags, chart accents) |
| Logo (local) | `assets/{filename}.png` — must exist at this path before building |
| Logo (Drive) | `{Drive file ID}` — used to download the logo if not present locally |
| Logo Source Folder | `{Folder name}` — Drive ID: `{folder-id}` |

**Logo setup:** After creating this config, download the logo from the client's branding materials and save it to `assets/{filename}.png`. Commit the file to git so it persists across sessions.

---

## Harvest *(required — at least one project)*

| Project | Harvest ID | Budget (hrs) | Budget Type | Starts | Ends |
|---------|-----------|-------------|-------------|--------|------|
| {Project name as it appears in Harvest} | {id} | {hrs} | `project` or `monthly` | YYYY-MM-DD | YYYY-MM-DD |

- **Budget Type:** `project` = total hours for the engagement; `monthly` = recurring monthly cap (Harvest `budget_is_monthly: true`).
- Add one row per Harvest project billed to this engagement.
- Harvest IDs can be found in the Harvest project URL: `app.harvestapp.com/projects/{id}/`.

---

## ClickUp *(required)*

**Space:** {Space Name} — `{space-id}`

| Folder | Folder ID | List | List ID |
|--------|-----------|------|---------|
| {Folder name} | {id} | {List name} | {id} |

**Engagement folder IDs (for scoped queries):** `{id1}`, `{id2}`, ...

**Required list IDs:**
- **RAIDD Log list:** `{id}` *(required)*
- **Project Plan list:** `{id}` *(implementation only — omit for managed services)*
- **Requirements tag:** `{tag}` *(implementation only — tag used on requirement tasks)*
- **Change Log list:** `{id}` *(optional — set to `TBD` if not yet created)*
- **Defect/Testing list:** `{id}` *(optional — set to `TBD` if not applicable)*

**Milestone sourcing** *(implementation only):*
Describe how milestones are structured in ClickUp for this engagement — e.g., subtasks of phase tasks with a specific task type, or tasks with a specific tag or name prefix.

---

## Google Drive *(required)*

| Folder | ID |
|--------|----|
| **Weekly Status Reports** (output) | `{id}` *(required — reports are uploaded here)* |
| {Parent folder name} | `{id}` |
| Branding & Logos | `{id}` |

---

## Vault *(required)*

| Key | Path |
|-----|------|
| COP | `$VAULT/20_Projects/{Engagement Folder}/COP - {Engagement Name}.md` |
| Meetings | `$VAULT/20_Projects/{Engagement Folder}/Meetings/` |

---

## Timeline

| Key | Value |
|-----|-------|
| Project Start | YYYY-MM-DD |
| Project End | YYYY-MM-DD |
| Kickoff Date | YYYY-MM-DD *(implementation only)* |
| Go-Live Target | YYYY-MM-DD *(implementation only — TBD until confirmed)* |

---

## Phases

**For implementation engagements:** List discrete project phases.

| Phase | Start | End |
|-------|-------|-----|
| {Phase name} | YYYY-MM-DD | YYYY-MM-DD |

**For managed services engagements:** Use monthly periods for the contract term.

| Phase | Start | End |
|-------|-------|-----|
| January | YYYY-01-01 | YYYY-01-31 |
| February | YYYY-02-01 | YYYY-02-28 |
| ... | ... | ... |

---

## Email *(required — TO must not be TBD)*

| Field | Address |
|-------|---------|
| TO | {primary client contact email(s)} |
| CC | {secondary contacts and Cirrius team members} |
| Subject | `{Display Name} — Weekly Status Report — Week of {date}` |

---

## Workstreams *(implementation only — omit for managed services)*

Map ClickUp lists to workstream names for the `workstream_progress` slide and activity tags.

| Workstream | ClickUp List ID | List Name |
|------------|----------------|-----------|
| {Workstream name} | {id} | {ClickUp list name} |

---

## Resources *(implementation only — omit for managed services)*

Links for the `resources` slide. Omit this section or set URLs to `TBD` until artifacts are client-ready. The slide is omitted when all URLs are TBD.

| Label | URL | Description |
|-------|-----|-------------|
| ClickUp board | TBD | Task management |
| RACI chart | TBD | Roles and responsibilities |
| Project charter | TBD | Scope and objectives |
