# Operational Notes — Key Rules, Error Handling, New Engagements

## Key Rules

1. **Engagement config is the single source of truth** for all IDs, branding, and routing. Never hardcode engagement-specific values.
2. **Validate config before collecting data.** Missing fields = stop and report, not silent failure.
3. **Approval gate in Phase 2 is mandatory.** Never build the deck without the user reviewing the content.
4. **Email is never auto-sent.** Always create as draft.
5. **Email drafts are always HTML.** Use `body_format: "html"` on every `draft_gmail_message` call — plain text is never acceptable.
5. **All metrics display their value, including 0.** Never omit a section because the count is zero — the absence of issues is worth reporting.
6. **Graceful degradation.** If a data source fails (COP missing, ClickUp query fails, no meeting notes), continue with available data. Note what's missing.
7. **Adapt slide selection to engagement type.** Not all engagements have requirements, phases, or milestones. Use what the config provides.
8. **Client-facing tone.** Use the engagement's Display Name in all content. Sentence case. No emoji.
9. **Each run creates a new file.** Never edit previous weeks' reports.
10. **Brand with the client's colors and logo**, not Cirrius branding. Colors come from the logo, extracted with a color picker.
11. **Output goes to the "Weekly Status Reports" Drive subfolder** specified in the engagement config.
12. **Budget bars turn red when over 100%.** This is handled automatically by the build script.
13. **Output is a single self-contained HTML file.** No external CSS, JS, or image references — everything is inlined.

## Adding a New Engagement

1. Create `references/engagements/{key}.md` following the structure of `TEMPLATE.md`
2. **Logo:** Find the client logo in the engagement's "Branding & Logos" Google Drive folder. Download and save to `assets/{key}-logo.png`.
3. **Colors:** Extract primary and secondary brand colors directly from the logo file using a color picker. Record hex values in the config.
4. **Weekly Status Reports folder:** Locate or create a "Weekly Status Reports" subfolder in the engagement's Google Drive. Record the folder ID.
5. **Fill all required fields:** Harvest IDs, ClickUp folder/list IDs, Drive folder IDs, COP path, email recipients.
6. **Create pages-publisher config:** Add `../pages-publisher/references/engagements/{key}.json` following the structure of `thrasher.json`. Set `display_name`, `project_subtitle`, brand colors, logo paths, and `sections` with `label`, `pattern`, and `strip_terms` for each artifact type (Pre-Reads, Meeting Insights, Weekly Status Reports). For the Weekly Status Reports section, do **not** include "weekly", "status", or "report" in `strip_terms` — the `--item-label` flag handles display labeling at publish time.
7. Add a row to the Engagement Configs table in SKILL.md
8. Test with: "generate weekly status report for {key}"

## Error Handling

| Error | Action |
|-------|--------|
| Unknown engagement key | List available engagements and ask the user to choose |
| Config validation fails | Report missing fields; do not proceed until resolved |
| Logo file missing | Download from Branding & Logos Drive folder; update local assets |
| Harvest script fails | Report error; offer to proceed without budget data (show "N/A") |
| ClickUp query fails | Retry once; if still failing, set that metric to "N/A" and continue |
| COP file missing | Skip COP data; note in narrative that COP context is unavailable |
| No meeting notes this week | Skip; this is normal |
| Email TO is "TBD" | Skip email phase entirely; report to the user |
| HTML build fails | Read Python error; check content JSON at /tmp/{key}_status_content.json |
| Drive upload fails | Share local file path with the user; note in email |
| Gmail draft fails | Display email content for manual sending |
