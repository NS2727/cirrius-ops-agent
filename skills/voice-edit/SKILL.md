---
name: voice-edit
description: >
  Rewrite prose to match [USER_NAME]'s Cirrius voice and scrub AI-writing tells, then
  catch typos, brand-term inconsistencies, punctuation, and capitalization drift. Works
  on inline prose, .docx, .pptx, Google Docs, Google Slides, and Gmail drafts. Default
  behavior: run both passes (humanize → proofread). Run only one when the user says
  "just humanize" or "just proofread."

  Use when: (1) [USER_NAME] says "humanize this", "make this sound like me", "voice edit",
  "scrub this", "clean this up before delivery",
  (2) [USER_NAME] says "proofread this", "check this for typos", "fix punctuation",
  "fix brand caps",
  (3) [USER_NAME] pastes prose or points at a doc/slides/draft and asks for a voice or
  copy-edit pass before sending,
  (4) Invoked as an optional final step from another skill (cirrius-doc-generator,
  gslides-generator, pre-read, weekly-status-report, meeting-insights).

  Triggers: "humanize this", "make this sound like me", "voice edit", "scrub this",
  "clean this up before delivery", "proofread this", "check this for typos",
  "fix punctuation", "fix brand caps", "edit this before I send"
---

# Voice Edit

Two-pass copy editor: **humanize** rewrites prose to [USER_NAME]'s Cirrius voice and strips AI-writing tells; **proofread** catches typos, brand-term drift, punctuation, and capitalization issues.

The authoritative voice spec lives at `references/voice-rules.md`. Read it before every run.

---

## Modes

| Mode | What it does | Triggered by |
|------|--------------|--------------|
| `humanize` | Voice rewrite + AI-tell scrub. Aggressive. Changes wording. | "humanize", "make this sound like me", "voice edit", "scrub this" |
| `proofread` | Typo + brand-caps + punctuation + smart-quote pass. Conservative. Preserves wording. | "proofread", "typos", "fix punctuation", "brand caps" |
| `both` (default) | humanize, then proofread on the humanized output | Any phrasing that doesn't specify a single mode |

If [USER_NAME] says "just proofread" or "just humanize," run only that mode. Otherwise run both.

---

## Workflow

### Step 0: Read the rules

Read `references/voice-rules.md` before any edit. The rules file is the source of truth — do not work from memory.

### Step 1: Identify the input

Ask or detect:

1. **Surface type** — inline prose, `.docx`, `.pptx`, Google Doc, Google Slides, Gmail draft
2. **Audience context** — `CLIENT-DOC`, `CLIENT-EMAIL`, or `INTERNAL` (per voice-rules §1). If unclear, ask once. If [USER_NAME] declines to specify, default to `INTERNAL`.
3. **Mode** — `humanize`, `proofread`, or `both` (default)

For Google Docs/Slides, accept a URL or document ID. For Gmail drafts, accept a draft ID, subject, or thread reference.

### Step 2: Load the content

| Surface | How to load |
|---------|-------------|
| Inline | Use the text [USER_NAME] pasted directly |
| `.docx` | Invoke `anthropic-skills:docx` skill to read, extract text + structure |
| `.pptx` | Invoke `anthropic-skills:pptx` skill to read each slide's text |
| Google Doc | `get_doc_as_markdown` via `cirrius:google-workspace` (with `user_google_email = [CIRRIUS_EMAIL]`) |
| Google Slides | Read slides via `cirrius:google-workspace` patterns; extract speaker notes and slide body text |
| Gmail draft (existing) | Search `mcp__03352854-97e1-45e7-8252-eec246883b7c__search_threads` for the subject/thread; extract the draft body via `get_thread` |
| Gmail (inline + new draft) | [USER_NAME] pastes the body inline; we create a new draft after editing |

### Step 3: Humanize pass (if mode includes `humanize`)

Run these checks, in order, on the loaded text:

1. **Banned-word sweep** — Find every match from voice-rules §2. Replace per the rule column. If no clean replacement exists, restructure the sentence.
2. **Em-dash audit** (context-aware per voice-rules §4) —
   - `CLIENT-DOC`: replace all em-dashes with single hyphen or restructure
   - `INTERNAL` / `CLIENT-EMAIL`: count em-dashes per paragraph; reduce to max 1 per paragraph
3. **"It's not X, it's Y"** — Allow at most one occurrence per document. Rewrite extras.
4. **Tricolon audit** — Find adjective stacks of 3+. If the items aren't load-bearing facts, collapse to the most precise one.
5. **Hedge stack scan** — Find clusters of hedge words ("might potentially", "could possibly", "significantly substantially"). Pick one hedge or commit.
6. **Empty-intensifier scan** — Strip "truly", "really", "very" unless they change meaning.
7. **Opener / closer check** —
   - `CLIENT-EMAIL`: strip "I hope this finds you well", "Just wanted to circle back", "Looking forward to hearing from you", "Don't hesitate to reach out"
   - `INTERNAL`: strip "This document provides an overview of...", "In today's fast-paced..."
   - All contexts: lead with the answer
8. **Sentence-length variance** — If three consecutive sentences are within ±3 words of each other, break or combine to vary cadence.
9. **Specificity check** — Flag sentences that work at any client (no names, numbers, or dates). Note them in the Changes section but only rewrite if the source has the specific data available.
10. **Emphasis pass** (`INTERNAL` only) — If the prose has a load-bearing finding per paragraph and no emphasis, add `**bold**` on the key noun phrase. Max one per paragraph.

### Step 4: Proofread pass (if mode includes `proofread`)

Run these checks on the (humanized or original) text:

1. **Brand caps sweep** — Walk voice-rules §3. Find every variant and fix. Track count for the Changes report.
2. **Typo + homophone check** — Run a careful read for: their/there/they're, its/it's, your/you're, affect/effect, complement/compliment, principle/principal, lead/led, then/than. Spell-check standard typos.
3. **Oxford comma** — In every list of 3+, ensure the comma before the final "and"/"or".
4. **Smart quotes** (`CLIENT-DOC` and `CLIENT-EMAIL`) — Convert straight quotes to curly (`"` → `"` `"`, `'` → `'` `'`).
5. **En-dash for ranges** — `$15K-$50K` → `$15K–$50K`, `2026.05.27-2026.06.03` → `2026.05.27–2026.06.03`.
6. **Hyphenation consistency** — Per voice-rules §4: off-boarding, on-boarding, pre-read, post-meeting, client-facing.
7. **Heading + list cap parity** — Across the doc, headings and bullet starts use the same case pattern (sentence case unless the file is already title case).
8. **Numbered list / heading numbering** — Sequential, no gaps, no duplicates.

### Step 5: Write the edits back

| Surface | How to write back |
|---------|-------------------|
| Inline | Return the edited text in the response (no file write) |
| `.docx` | Use `anthropic-skills:docx` to apply edits in place. Save to the same path unless [USER_NAME] specifies otherwise. |
| `.pptx` | Use `anthropic-skills:pptx` to update slide text in place. |
| Google Doc | Use `cirrius:google-workspace` patterns (`find_and_replace_doc` for small edits; `modify_doc_text` for paragraph-level rewrites). |
| Google Slides | Use `cirrius:google-workspace` slide-update patterns. |
| Gmail (existing draft) | Read original via `get_thread`. Create a **new** draft with the edited body via `mcp__03352854-97e1-45e7-8252-eec246883b7c__create_draft`. Leave the original untouched. Report both draft IDs. |
| Gmail (inline → new draft) | Create a new draft via `create_draft` with the edited body. |

**Never overwrite the source for Gmail drafts.** Always create a new draft alongside.

### Step 6: Report changes

Present a brief **Changes** section after the edited content. Categorize by edit type. Use counts, not exhaustive diffs.

**Format:**

```
## Changes

**Humanize:**
- Removed 4 instances of "leverage" (replaced with "use")
- Cut 2 empty openers ("I hope this finds you well", "Just wanted to circle back")
- Reduced em-dash count from 7 to 3 across 5 paragraphs
- Broke up 3 run-on sentences (avg length down from 31 to 18 words)
- Flagged 1 sentence with no specifics: "We saw improvements across several areas." (paragraph 4)

**Proofread:**
- Fixed Cirrius capitalization in 7 places
- Fixed Salesforce capitalization in 3 places
- Added Oxford comma in 4 lists
- Converted 12 straight quotes to smart quotes
- Fixed 2 typos: "thier" → "their", "intergration" → "integration"
- Converted 2 hyphens to en-dashes in money ranges
```

Keep the report scannable. No bullet for "made no changes in category X" — only report what actually changed.

---

## Mode invocation examples

| [USER_NAME] says | Mode |
|------------------|------|
| "humanize this" | `humanize` only |
| "voice edit this" | `humanize` only |
| "make this sound like me" | `humanize` only |
| "scrub this before I send" | `both` |
| "clean this up" | `both` |
| "proofread this" | `proofread` only |
| "check this for typos" | `proofread` only |
| "fix brand caps and punctuation" | `proofread` only |
| "edit this before I send" | `both` |

---

## Wire-in (invoked by other skills)

This skill can be invoked as an optional final step by other Cirrius skills. The invoking skill should:

1. Complete its own synthesis / approval gate
2. Ask [USER_NAME]: "Run voice-edit before publishing?" — offer-only, never automatic
3. If yes, pass the draft text (or doc/slide reference) to this skill with mode = `both` and an explicit audience tag
4. Receive edited content + Changes report
5. Proceed with its own publish step using the edited content

The skills wired in today: `cirrius-doc-generator`, `gslides-generator`, `pre-read`, `weekly-status-report`, `meeting-insights`.

---

## Hard constraints

- **Never change meaning.** Voice-edit is a rewrite, not an argument edit. If a fact is wrong, flag it — don't fix it.
- **Never strip** citations, links, file paths, ticket IDs (ECHO-XXXX), numeric values, dates, or owner names.
- **Never alter** code blocks, JSON, YAML, SOQL, Apex, Flow XML, or anything fenced as code.
- **Never auto-send** an email or auto-publish a doc. Always leave the final delivery to [USER_NAME].
- **Never overwrite a Gmail draft.** Always create a new draft alongside.
- **Read voice-rules.md every run.** Do not work from memory.
- **Show the Changes report.** [USER_NAME] needs to see what moved.

---

## References

| File | When to read | Purpose |
|------|--------------|---------|
| `references/voice-rules.md` | Every run, Step 0 | Authoritative voice spec — banned words, brand caps, punctuation, audience matrix |

---

## Error handling

| Error | Action |
|-------|--------|
| `.docx` skill not available | Fall back to inline text return; ask [USER_NAME] to paste the body |
| `.pptx` skill not available | Same as above |
| Google Doc URL invalid / no access | Ask [USER_NAME] to share the doc with `[CIRRIUS_EMAIL]` |
| Gmail draft not found | Ask [USER_NAME] to paste the draft body inline; we'll create a fresh draft |
| Mode ambiguous | Default to `both` and note it in the response |
| Audience ambiguous | Ask once. If declined, default to `INTERNAL` and note it in the response |
| Source contains code blocks | Skip them; never edit fenced code |
| voice-rules.md missing | Stop and report. Do not proceed with cached rules. |
