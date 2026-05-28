---
name: cirrius-doc-generator
description: Generate branded Cirrius Solutions Google Docs via HTML import. Produces fully editable docs with Cirrius branding (logo, Montserrat headings, Alike body, orange accents, native tables and lists) in a single API call. Use when anyone asks to create a document, build a doc, write a formal document, SOP, proposal, training doc, or any branded Google Doc.
triggers: ["create a document", "build a doc", "write a formal document", "google doc", "branded doc", "SOP", "proposal", "training doc"]
---

# Cirrius Doc Generator

Generate branded Cirrius Solutions documents as fully editable Google Docs. Content is authored as HTML with inline CSS specifying Cirrius fonts, colors, and logo. A single `import_to_google_doc` call produces the final branded document with no post-processing needed.

## Triggers

- "create a document", "build a doc", "write a document"
- "Cirrius doc about...", "client document for..."
- "SOW", "proposal doc", "SOP document", "training doc"
- "generate a Google Doc", "branded doc"

## Constants

```
LOGO_PATH     = "references/logos/cirrius-logo-primary-horizontal.png"
USER_EMAIL    = (resolved per session, default: [USER_EMAIL])
```

## User Resolution

1. If the user's email is already known, use it
2. If unknown, ask: "What is your @cirriussolutions.com email?"
3. Store as `USER_EMAIL` for all API calls

**Default ([AGENT_NAME] sessions):** `[USER_EMAIL]`

---

## Hard Constraints

1. **Brand compliance is non-negotiable.** Read `references/brand-config.md` before writing any content.
2. **Always present the document plan to the user before building.** Phase 1 produces a plan. STOP and wait for approval.
3. **All formatting lives in HTML.** Headings, tables, lists, bold labels, fonts, colors, and the logo header are all defined in the HTML. The Google Docs API is NOT used for formatting.
4. **External doc voice.** Trusted advisor tone, medium-formal word choice, professional language that simplifies complex ideas, low excitement punctuation, no emoji.
5. **No double hyphens or em dashes.** Use single hyphens only.

---

## Phase 1: PLAN

**Goal:** Transform the user's input into an approved document outline.

### Step 1: Gather Input

Accept any of these input formats:
- **Topic only:** "Create a doc about our AI delivery methodology"
- **Outline:** Bullet list of sections and subsections
- **Brief:** Paragraph describing audience, purpose, key messages
- **Existing content:** Reference to a Google Doc, COP, vault note, or transcript
- **Reference files:** Any vault notes, COPs, or documents referenced in the request

If the input is a reference, read it first.

### Step 2: Read References

Load `references/brand-config.md` (read it, don't just reference it).

### Step 3: Draft Document Plan

Use the formatting decision tree from brand-config.md:

```
| # | Level | Title / Content Preview |
|---|-------|------------------------|
| 1 | H1    | "Executive summary" - overview |
| 2 | H1    | "Current state" |
| 3 | H2    | "Key challenges" - 3-4 pain points |
| 4 | H1    | "Recommended approach" |
| 5 | H1    | "Next steps" - action items |
```

Include: document title, target audience, estimated length, section-by-section preview.

**Heading budget:** 8-12 H1/H2 headings max.

### Step 4: Present Plan to User

**STOP HERE.** Wait for approval before proceeding.

### Step 5: Optional voice-edit (offer before HTML authoring)

Before authoring the HTML body in Phase 2, offer [USER_NAME] a voice-edit pass on the planned prose (section narratives, body paragraphs):

> Run voice-edit on the planned content before generating the doc? (humanize + proofread, audience tag: `CLIENT-DOC`)

If yes, invoke the `voice-edit` skill with the prose content and `CLIENT-DOC` as the audience tag. Use the returned edited content as the source for the Phase 2 HTML.

If no, proceed with the original content. **This step is offer-only — never run voice-edit automatically.**

---

## Phase 2: BUILD

**Goal:** Generate a complete branded Google Doc in a single API call.

Read `references/api-patterns.md` before executing this phase.

### Step 1: Base64 encode the logo

```bash
base64 -i "{skill_dir}/references/logos/cirrius-logo-primary-horizontal.png" | tr -d '\n'
```

Store the result as `LOGO_B64`.

### Step 2: Author the HTML

Build a complete HTML document with inline CSS. See `references/api-patterns.md` for the full HTML template and CSS classes.

**HTML structure:**
1. `<head>` with `<style>` block defining Cirrius CSS
2. Branded header: logo (base64 `<img>`) + document title in Montserrat + orange `<hr>`
3. Document body content using semantic HTML:
   - `<h1>` for major sections (Montserrat Bold 16pt Dark Grey)
   - `<h2>` for subsections (Montserrat Bold 12pt Dark Grey)
   - `<p>` for body text (Alike 11pt Black)
   - `<b>` for bold labels ("Lead:", "Context:", "Discussion:", etc.)
   - `<ul><li>` for bullet lists
   - `<table>` with `<th>` header rows for tabular data
   - `<hr>` for orange section separators

**Content rules (from brand-config.md):**
- Sentence case for headings (capitalize first word + proper nouns only)
- No trailing punctuation on headings
- No emoji, no double hyphens or em dashes
- Bullet lists: start with action verbs or concrete nouns
- Use `<hr>` between major sections
- Use `<b>` only for labels, not for emphasis
- Tables need a `<th>` header row

**Anti-patterns:**
- Never use `<h1>` or `<h2>` for metadata lines (Lead:, Attendees:, Purpose:, Context:)
- Never use headings for list items or action items
- Never render tabular data as plain text when it has 3+ columns

### Step 3: Import to Google Doc

```
import_to_google_doc(
    user_google_email = USER_EMAIL,
    file_name         = "Cirrius - {Document Title}",
    content           = "{html_string}",
    source_format     = "html"
)
```

Google Drive converts the HTML to a fully editable Google Doc, preserving:
- Montserrat and Alike fonts with correct sizes
- Dark Grey heading color (#4b494a)
- Bold labels, native bullet lists, native tables
- The logo image and orange horizontal rules
- All text is editable (not an image or embed)

Store the returned document ID as `DOCUMENT_ID`.

**That's it. No branding pass. No index math. One API call.**

---

## Phase 3: VALIDATE

**Goal:** Verify the document and deliver the URL.

### Step 1: Read and Verify

```
get_doc_as_markdown(
    user_google_email = USER_EMAIL,
    document_id       = DOCUMENT_ID
)
```

Confirm:
- All planned sections present
- Logo appears at top
- Headings are H1/H2 only for section titles
- Tables render as native tables
- Bullet lists are native bullets
- Bold labels are bold normal text, not headings
- No double hyphens or em dashes
- Content matches the approved plan

### Step 2: Deliver URL

```
https://docs.google.com/document/d/{DOCUMENT_ID}/edit
```

Include: number of sections, estimated pages, any caveats.

### Step 3: Offer Next Steps

- "Want me to export this as PDF?"
- "Should I move this to a specific Drive folder?"
- "Any sections need revision?"

---

## Phase 3B: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Doc Generator - {YYYY-MM-DD}.md`
- **Artifact URL:** Drive link from output doc creation

---

## Phase 4: LOG

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Generated document: "Cirrius - {Title}" ({N} sections) | URL: {URL}
```

---

## Post-Generation Editing

Use `find_and_replace_doc` for simple text swaps. For larger edits, use `modify_doc_text` with indices from `get_doc_content`.

### Export to PDF

```
export_doc_to_pdf(
    user_google_email = USER_EMAIL,
    document_id       = DOCUMENT_ID,
    pdf_filename      = "Cirrius - {Title}.pdf"
)
```

---

## Reference Files

| File | When to Read | Purpose |
|------|-------------|---------|
| `references/brand-config.md` | Phase 1 (PLAN) | Voice, formatting, style rules, decision tree |
| `references/api-patterns.md` | Phase 2 (BUILD) | HTML template, CSS classes, base64 logo pattern |
| `references/logos/` | Phase 2 (BUILD) | Logo PNG files for base64 embedding |

---

## End-to-End Checklist

- [ ] Logo appears at top with document title
- [ ] Orange horizontal rule below header
- [ ] Headings in Montserrat Bold Dark Grey (H1=16pt, H2=12pt)
- [ ] Body text in Alike 11pt
- [ ] Tables are native with Montserrat header rows
- [ ] Bullet lists are native
- [ ] Bold labels (Lead:, Discussion:, etc.) are bold body text, not headings
- [ ] Heading count within budget (8-12 max)
- [ ] No double hyphens or em dashes
- [ ] Content follows brand voice
- [ ] Document is fully editable in Google Docs
- [ ] Session scratch entry logged
