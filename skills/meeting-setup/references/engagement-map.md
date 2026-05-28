# Meeting Setup — Engagement Routing Map

Match the meeting title (case-insensitive) against the keywords below to determine the `area:` tag and destination folder for the Obsidian meeting note. Use the first keyword that matches.

## How This Works

Keywords and routing paths are derived from your engagement configs at `$VAULT/20_Projects/Engagements/{slug}.json`. The table below is a mapping template — **customize it for your active engagements**.

See `.claude/skills/_conventions/engagements/README.md` for the engagement config schema.

## Routing Table

| Keyword | Area Tag | Meeting Note Folder | Engagement Slug |
|---------|----------|-------------------|-----------------|
| *(add engagement keywords)* | *(area tag)* | `20_Projects/{Project Folder}/Meetings/` | *(slug)* |
| *(add engagement keywords)* | *(area tag)* | `20_Projects/{Project Folder}/Meetings/` | *(slug)* |

### Example Entries

```
| Acme       | acme       | `20_Projects/Acme Engagement/Meetings/`     | acme-engagement     |
| Widget Co  | widget     | `20_Projects/Widget Engagement/Meetings/`   | widget-engagement   |
| Cirrius    | cirrius    | `30_Areas/Area - Cirrius/Meetings/`         | (internal)          |
```

## Internal Team Meetings (no project keyword)

Meetings that are all @cirriussolutions.com attendees but don't match a project/area keyword above → route to your default internal meeting folder (e.g., `30_Areas/Area - {Your Team}/Meetings/`).

## No Match

If no keyword matches AND the meeting is not an internal team meeting, do **not** guess. Surface the meeting title and ask which folder to use. Until a decision is made, hold the note (do not write it).

> **New engagements:** When a new project or area is added, add a row to this table with its keyword, area tag, folder path, and engagement slug.
