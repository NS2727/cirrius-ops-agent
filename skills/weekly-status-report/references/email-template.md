# Email Template — Weekly Status Report

Recipients and subject line are defined in each engagement config (`references/engagements/{key}.md`). This file contains the generic body template.

## Body Template (HTML)

```html
<p>{first_name_of_TO_recipient} &amp; Team,</p>

<p>Happy Friday to you!</p>

<p>Please find this week's {display_name} weekly status report attached.</p>

<p><a href="{pages_url}">📎 Weekly Status Report — Week of {week_of_long} (opens in browser)</a></p>

<p>Alternatively, you can download the attachment and open it locally—it's a lightweight interactive page that provides a streamlined, visually focused experience.</p>

<p><strong>A few highlights:</strong></p>
<ul>
  {highlight_bullets}
</ul>

<p><strong>Needs your attention:</strong></p>
<ul>
  {attention_bullets}
</ul>

<p>A friendly reminder: all status reports for this engagement are indexed here: <a href="{index_url}">{index_url_display}</a>. Bookmark it if you haven't already.</p>

<p>Please don't hesitate to let me know if you have any questions or feedback!</p>

<p>All the best,</p>
```

## Placeholder Definitions

| Placeholder | Source |
|-------------|--------|
| `{first_name_of_TO_recipient}` | First name of primary TO recipient from engagement config |
| `{display_name}` | Engagement display name from config (e.g., "Thrasher Managed Services") |
| `{week_of_long}` | Long-form date of Monday of the reporting week (e.g., "April 13, 2026") |
| `{pages_url}` | Pages URL returned by publish step (Phase 3.5) |
| `{index_url}` | Engagement index URL (e.g., `https://cirriussolutions.github.io/external-artifacts/thrasher/`) |
| `{index_url_display}` | Display text for index link — URL without `https://` prefix |
| `{highlight_bullets}` | 2–3 `<li>` items: positive progress from the week's narrative |
| `{attention_bullets}` | 1–3 `<li>` items: overdue tasks, escalating RAIDD, pending client actions |

## Content Rules

- **Greeting:** Always two lines — `"{First} & Team,"` then `"Happy Friday to you!"` as separate paragraphs
- **"weekly status report":** Include the word "weekly" — not just "status report"
- **Section headers:** `<strong>A few highlights:</strong>` and `<strong>Needs your attention:</strong>` — always bold
- **Em dashes in bullets:** No spaces — `—` not ` — ` (e.g., "all validated clean—great teamwork")
- **Pages link:** Wrap in `📎` emoji, link text is `Weekly Status Report — Week of {date} (opens in browser)`
- **"Alternatively" line:** Em dash, no spaces: `locally—it's a lightweight`
- **Index reminder:** Exact phrasing — "A friendly reminder: all status reports for this engagement are indexed here: [URL]. Bookmark it if you haven't already." Colon after "reminder", not "that all status reports…"
- **Highlights:** 2–3 bullets, positive progress only. Omit internal details (team names, rollover amounts). Each bullet is a complete sentence.
- **Needs your attention:** 1–3 bullets max. Frame as client actions needed, not problems. If there are no attention items, omit the section entirely (remove the header and `<ul>` block).
- **No "View in browser:" plain text line** — the link is embedded in the `📎` line only
- **Sign-off:** "All the best," — Gmail signature appends the name block automatically

## Gmail Draft

Create via `draft_gmail_message` with:
- `body_format: "html"` — **mandatory, no exceptions**
- `include_signature: true`
- Attach the local HTML file

**Do NOT send automatically.** The user reviews and sends manually.
