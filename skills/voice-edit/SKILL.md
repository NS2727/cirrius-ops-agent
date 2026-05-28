---
name: voice-edit
description: |
  Humanize and proofread any prose to Cirrius voice. Strips AI writing tells, enforces brand-term consistency, fixes typos and punctuation, and tunes tone for the target audience (client-facing vs internal). Works on inline text, `.docx`, `.pptx`, Google Docs/Slides, and Gmail drafts. Pairs with `cirrius-doc-generator`, `gslides-generator`, `pre-read`, `weekly-status-report`, and `meeting-insights` as a pre-delivery pass.
  Use when: (1) [USER_NAME] says "humanize this", "make this sound like me", "voice edit",
  (2) [USER_NAME] says "proofread this", "check this for typos", "fix punctuation",
  (3) [USER_NAME] says "scrub this before I send", "clean this up before delivery", "polish this", "tighten this",
  (4) Another Cirrius skill offers an optional final-pass step before a deliverable leaves the agent (cirrius-doc-generator, gslides-generator, pre-read, weekly-status-report, meeting-insights).
triggers: ["humanize this", "make this sound like me", "voice edit", "proofread this", "check this for typos", "fix punctuation", "scrub this before I send", "clean this up before delivery", "polish this", "tighten this", "cirrius voice", "cirrius tone"]
---

# Voice Edit

One skill, two modes:

- **humanize** — strip AI writing tells and rewrite to Cirrius voice
- **proofread** — typos, brand-term consistency, punctuation, capitalization

Default is both passes. If [USER_NAME] says "just humanize" or "just proofread", run that mode only.

## Voice Rules Sidecar

The authoritative voice spec lives at [references/voice-rules.md](references/voice-rules.md). Read it before every run — it defines banned words, sentence-structure conventions, punctuation rules, brand-term capitalization, and tone-by-audience.

If `voice-rules.md` is missing or stale (no updates in 90+ days), prompt [USER_NAME] to refresh it before running. See the "Voice Rules Refresh" section below.

## Mode: Humanize

Run the AI-tell checklist over the input. Rewrite passages that match any of these:

- **Em-dash overuse** — max 1 per paragraph. Convert extras to commas, semicolons, or new sentences.
- **"It's not X, it's Y" constructions** — overused dialectical phrasing. Rewrite as direct claim.
- **Tricolon padding** — "clear, concise, and actionable" → pick the one that's true.
- **Hedge words** — `leverage`, `delve`, `navigate`, `landscape`, `ecosystem` (unless literal), `robust`, `seamless`, `significantly`, `substantially`, `comprehensive`. Replace or delete.
- **Empty openers** — "In today's fast-paced...", "It's important to note that...", "When it comes to..." → delete and start with the actual point.
- **Uniform sentence length** — enforce variance. If three consecutive sentences are within 5 words of each other, break one up or merge two.
- **Generic abstractions** — "the engagement deliverable" → "the GDI BVA". Specific over generic.

See [references/ai-tells.md](references/ai-tells.md) for the full checklist with before/after examples.

## Mode: Proofread

Run the brand-and-mechanics checklist:

- **Brand-term consistency** — pull canonical capitalizations from `voice-rules.md`. Common ones: `Cirrius` (never `cirrius` or `CIRRIUS`), `Salesforce`, `ClickUp`, `COP`, `RAIDD`, `BVA`, `SOW`, `Lightning Experience`, `Apex`, `Flow`, `SOQL`, `SOSL`.
- **Typos and homophones** — `their/there/they're`, `its/it's`, `affect/effect`, `then/than`.
- **Punctuation** — Oxford comma per Cirrius style, smart quotes (`""` not `""`), single space after periods.
- **Capitalization parity** — headings, bullet points, numbered list items. If item 1 starts with a verb in imperative, items 2-N do too.
- **Numbers and units** — consistent ("23%" not "23 percent" mid-document; `$1.2M` vs `$1,200,000` — pick one).

## File Handling

| Input | Read with | Edit with | Save to |
|-------|-----------|-----------|---------|
| Inline prose | (already in context) | inline edits | reply with edited text + diff |
| `.docx` | `docx` skill | `docx` skill (in-place) | save to same path or `-edited.docx` |
| `.pptx` | `pptx` skill | `pptx` skill (in-place) | save to same path or `-edited.pptx` |
| Google Doc URL | `google-workspace` | `cirrius-doc-generator` patterns | comment-then-rewrite via Docs API |
| Google Slides URL | `google-workspace` | `gslides-generator` patterns | edit slide text in place |
| Gmail draft | `google-workspace` (list_drafts) | update draft body | save back as draft (never send) |

For Google Docs and Slides, **always preserve formatting** (bold/italic/links/lists). Only the text content changes — never restructure the document.

## Output Format

After each run, report:

```
Voice Edit — <humanize | proofread | both> pass complete

Changes
- Removed 4 instances of "leverage" (replaced with "use", "rely on", "build on", deleted)
- Fixed Cirrius capitalization in 7 places
- Broke up 3 run-on sentences over 35 words
- Standardized em-dash spacing (4 corrections)
- Added Oxford comma in 2 places

Sample edits (3 shown):
  Before: "We leverage a robust ecosystem to seamlessly deliver value."
  After:  "We use Salesforce to ship working features."

  [Before/After 2]
  [Before/After 3]

Edited file: <path or "inline above">
```

Keep the report scannable. Don't dump every change — surface volume by category and 3 illustrative diffs.

## Wire-In With Other Cirrius Skills

When a caller skill finishes generating a deliverable, the caller should offer an optional voice-edit pass. This is a non-automatic prompt:

> Output ready. Want me to run voice-edit (humanize + proofread) before delivery? [Y/n]

Skills that should wire this in:

- `cirrius-doc-generator` — before the Google Doc URL is shared
- `gslides-generator` — before the deck URL is shared
- `pre-read` — before the HTML page is published
- `weekly-status-report` — before the client email draft is created
- `meeting-insights` — before the DOCX and HTML are published

The caller decides when to invoke; this skill never runs automatically without [USER_NAME] approval.

## Voice Rules Refresh

When `voice-rules.md` is stale or missing, refresh it by:

1. Find 5-10 recent best-in-class Cirrius prose samples — pre-reads, weekly status reports, client emails — via `google-workspace` (search Drive, last 90 days, in active engagement Artifacts folders).
2. Read any vault-level voice/brand guidance (`Areas/Cirrius`, `Resources/Brand`) via `obsidian-read-vault`.
3. Extract concrete, testable rules. Banned-word list, sentence-structure patterns, punctuation conventions, brand-term casing, tone shifts (internal vs client-facing).
4. Show the draft `voice-rules.md` to [USER_NAME], get edits, then write the final file to `references/voice-rules.md`.

Rules must be specific. **Bad:** "Be conversational." **Good:** "Replace 'leverage' with 'use'. Delete 'navigate the landscape' entirely."

## Tone-by-Audience

Default tone is **client-facing** unless the source signals otherwise:

- **Client-facing** — second person ("you" / "your team"), active voice, plain numbers over hedges, no internal jargon (no `RAIDD`, no `COP`, no `ECHO-XXXX` ticket IDs unless they're already in the source for the client).
- **Internal** — slightly more direct, internal jargon and ticket IDs fine, can reference engagement codenames.

Detect audience from the source: if the file path contains `Artifacts/` of a client engagement folder, it's client-facing. If it's a Cirrius-internal note (vault `00 INBOX/`, `Areas/Cirrius/`, weekly self-review), it's internal.

## Safety Rules

1. **Never restructure the document.** Voice-edit changes wording and mechanics only — not headings, not section order, not slide layouts.
2. **Never change quoted material.** If a paragraph is in quotes or marked as a quote/excerpt, leave it untouched.
3. **Never change numbers, dates, names, or proper nouns** without flagging the change in the report.
4. **Save edits to a new file by default** when working on `.docx`/`.pptx`. Append `-edited` to the filename unless [USER_NAME] explicitly says "edit in place".
5. **Gmail drafts: never send.** Only update the draft body — sending stays with [USER_NAME].

## Setup

No external dependencies. `voice-rules.md` is created on first run via the refresh workflow above. Pair with `cirrius-doc-generator` and `gslides-generator` for the end-to-end deliverable pipeline.
