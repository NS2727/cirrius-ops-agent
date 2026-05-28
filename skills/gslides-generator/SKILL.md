---
name: gslides-generator
description: |
  Generate fully branded Cirrius Solutions presentations as live Google Slides URLs.
  [USER_NAME] provides a topic, outline, or brief — [AGENT_NAME] produces a complete branded deck with variety-enforced layouts.
  Use when: (1) [USER_NAME] says "build a deck", "create a presentation", "make slides",
  (2) [USER_NAME] wants a client-facing or internal slide deck on any topic,
  (3) [USER_NAME] asks for a carousel, LinkedIn slides, or social media slides,
  (4) [USER_NAME] provides an outline or brief to turn into Google Slides.
triggers: ["build a deck", "create a presentation", "make slides", "slide deck", "presentation on", "pitch deck", "carousel", "linkedin slides", "google slides"]
---

# Google Slides Generator

Generate fully branded Cirrius Solutions presentations as live Google Slides URLs.
[USER_NAME] provides a topic, outline, or brief — [AGENT_NAME] produces a complete branded deck.

## Triggers

- "build a deck", "create a presentation", "make slides"
- "slide deck about...", "presentation on..."
- "pitch deck for...", "client proposal for..."
- "carousel", "LinkedIn slides", "social media slides", "LinkedIn carousel"
- Any request to generate Google Slides content

## Constants

```
TEMPLATE_ID           = "1UkZcMdaxI3RqHyLqT4U3KqFAahl8mMY83IWZ82phKzY"
CAROUSEL_TEMPLATE_ID  = "1z7DJAHjD19r6Jgl54kCd3xvLShS6pHsaNSLYrecX7VY"
USER_EMAIL            = "[USER_EMAIL]"
OUTPUT_FOLDER         = (ask [USER_NAME] if not specified — or use root)
```

## Intent Router

| Intent | Action |
|--------|--------|
| "Build a deck / presentation / slides" | → Full Generation (Phases 1-5 below) |
| "Edit slide X" / "Change the title" | → Post-Generation Editing (see section below) |
| "Add a slide about..." | → Single Slide Addition (see section below) |
| "Carousel" / "LinkedIn slides" / "Social media slides" | → Carousel Generation (Phases 1C-5C below) |

---

## Hard Constraints

1. **NEVER modify the master template or carousel template.** All work happens on copies created via `copy_drive_file`.
2. **Batch ordering is strict.** Four sequential batches: Duplicate → Populate → Delete Originals → Reorder. Never combine or reorder these.
3. **Variety enforcement is mandatory.** No two consecutive slides with the same layout. Body Slide < 30% of total slides. See layout-cookbook.md for full rules.
4. **Brand compliance is non-negotiable.** Read `references/brand-config.md` before writing any slide content. Follow voice, punctuation, and color rules.
5. **Always present the slide plan to [USER_NAME] before building.** Phase 1 produces a plan table — STOP and wait for [USER_NAME]'s approval before proceeding to Phase 2.
6. **One idea per slide.** If content requires "and", consider splitting into two slides.
7. **Visual-first layout selection.** Body Slide is the LAST RESORT, not the default. Always walk the decision tree in layout-cookbook.md first.

---

## Phase 1: PLAN

**Goal:** Transform [USER_NAME]'s input into an approved slide plan.

### Step 1 — Gather Input

Accept any of these input formats:
- **Topic only:** "Build a deck about our AI Agent Lab"
- **Outline:** Bullet list of topics or talking points
- **Brief:** Paragraph describing audience, purpose, key messages
- **Existing doc:** Reference to a Google Doc, COP, or vault note to turn into slides

If the input is a reference, read it first using the appropriate tool (get_doc_content, Read, etc.).

### Step 2 — Read References

Load these files (read them, don't just reference them):
- `references/layout-cookbook.md` — Layout catalog, decision tree, variety rules
- `references/brand-config.md` — Voice, punctuation, color rules

### Step 3 — Select Layouts

For each content block, walk the Visual-First Decision Tree:

```
Is this a title/intro?              → Title Slide
Is this a section transition?       → Section Title (Orange or Dark, alternating)
Is this a list of topics?           → Agenda
Is this a single key statistic?     → Impact Statistic
Is this multi-point data?           → Split Content or Body Slide (see api-patterns.md Chart section)
Is this a powerful quote/testimonial? → Quote Slide
Do I have 3 equal items (pillars, features, steps)? → Multi-Card
Is this a code snippet or technical example? → Code Slide
Is this a bold statement/takeaway?  → Alternate Section
Is this a concept + supporting pts? → Split Content
Is this text alongside a visual?    → Text + Image
Is this a full-page visual?         → Full-Bleed Image
Does this need an image alongside?  → Text + Image (right-half) or use left-half pattern
Is this the closing?                → Closing / Contact
None of the above fit?              → NOW use Body Slide
```

### Step 4 — Enforce Variety

Check the plan against these rules:
1. No two consecutive slides with the same layout
2. Body Slide count < 30% of total slides
3. Section breaks alternate between Orange and Dark
4. At least one visual layout (Impact Stat, Alternate Section, Full-Bleed, Split Content) per 4 slides
5. Section breaks are structural — don't count toward layout variety

If any rule is violated, adjust layout selections.

### Step 5 — Draft Content

For each slide, draft the actual text that will appear. Follow brand voice rules:
- Sentence case for titles (capitalize first word + proper nouns only)
- Lead with the answer; supporting detail below
- Bullet items: start with action verbs or concrete nouns
- Stats as round numbers with context ("~550 hours saved" not "548.3 hours")
- No trailing punctuation on titles, subtitles, or bullet items
- No emoji
- Respect character limits from layout-cookbook.md

### Step 6 — Present Plan to [USER_NAME]

Display the slide plan as a table. Include layout name, slide title/content preview, and any notes.

**Example format:**

```
| # | Layout | Title / Content Preview |
|---|--------|------------------------|
| 1 | Title Slide | "AI Agent Lab" / "Accelerating enterprise AI adoption" |
| 2 | Agenda | 5 agenda items |
| 3 | Section (Orange) | "The opportunity" |
| 4 | Body Slide | Enterprise AI landscape — 3 bullet points |
| 5 | Impact Statistic | "73%" — enterprise AI deployment plans |
| 6 | Section (Dark) | "Our approach" |
| 7 | Split Content | Solution overview + 4 detail bullets |
| 8 | Body Slide | Recommendations — 4 bullets |
| 9 | Alternate Section | "The question isn't if — it's how fast" |
| 10 | Closing / Contact | [USER_NAME]'s contact info |
```

**STOP HERE.** Wait for [USER_NAME]'s approval. They may:
- Approve as-is → proceed to Phase 2
- Request changes → adjust plan and re-present
- Add/remove slides → update plan
- Change content → revise draft text

### Phase 1.5: Optional voice-edit (offer before scaffold)

Before scaffolding the deck, offer [USER_NAME] a voice-edit pass on the planned slide text (titles, bullets, body paragraphs, speaker notes):

> Run voice-edit on the planned slide content before scaffolding the deck? (humanize + proofread, audience tag: `CLIENT-DOC`)

If yes, invoke the `voice-edit` skill with the slide-text content and `CLIENT-DOC` as the audience tag. Use the returned edited content as the source for Phase 2 population.

If no, proceed with the original content. **This step is offer-only — never run voice-edit automatically.**

---

## Phase 2: SCAFFOLD

**Goal:** Create a new presentation from the template.

### Step 1 — Copy Template

```
copy_drive_file(
    user_google_email = USER_EMAIL,
    file_id           = TEMPLATE_ID,
    new_name          = "Cirrius - {Presentation Title}"
)
```

Store the returned `id` as `PRESENTATION_ID`.

### Step 2 — Verify Structure

```
get_presentation(
    user_google_email = USER_EMAIL,
    presentation_id   = PRESENTATION_ID
)
```

Confirm all template slides are present. If any expected slide ID is
missing, STOP and alert [USER_NAME] — the template may have been modified.

**Expected template slide IDs:**
`p`, `g3c241362fc1_0_43`, `g3bcdccd6440_0_27`, `g3c241362fc1_0_48`,
`g3c241362fc1_0_52`, `g3bc611e631f_0_13`, `g3c241362fc1_0_57`,
`g3c241362fc1_0_62`, `g3c241362fc1_0_67`, `g3c241362fc1_0_72`,
`g3c241362fc1_0_77`, `quote_slide_template`, `multi_card_template`, `code_slide_template`

---

## Phase 3: BUILD

**Goal:** Duplicate slides, populate text, remove originals, set order.

Read `references/api-patterns.md` before executing this phase. It contains
the exact request syntax, element ID mapping table, and a full worked example.

### Batch 1 — DUPLICATE

For each slide in the approved plan, build a `duplicateObject` request.

**ID Convention:**
- Slide: `slide_{n}` (n = 1-based position)
- Elements: `slide_{n}_el_{m}` (m = 0-based element index)

Use the Element ID Mapping table in api-patterns.md to build `objectIds`
for each layout type. Only text elements need predictable IDs — background
shapes/images auto-clone with random IDs.

Send all duplicate requests in a single `batch_update_presentation` call.

### Batch 2 — POPULATE

For each duplicated element with content in the plan:
1. `deleteText` with `textRange: { type: "ALL" }` to clear placeholder text
2. `insertText` with `insertionIndex: 0` and the planned content

**Empty elements:** Some template elements are empty by design (e.g., Impact
Statistic's number field, Full-Bleed captions). `deleteText` FAILS on empty
elements. Skip `deleteText` and use `insertText` directly. See
api-patterns.md for the known empty elements list.

For optional elements with no planned content (e.g., unused Full-Bleed captions):
- If element has placeholder text: `deleteText` only — no `insertText`
- If element is already empty: skip entirely (no delete, no insert)

Use `\n` for multi-line content (bullet lists, agenda items, contact info).

Send all delete+insert requests in a single `batch_update_presentation` call.

### Batch 3 — DELETE ORIGINALS

Delete all original template slides:

```json
[
  {"deleteObject": {"objectId": "p"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_43"}},
  {"deleteObject": {"objectId": "g3bcdccd6440_0_27"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_48"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_52"}},
  {"deleteObject": {"objectId": "g3bc611e631f_0_13"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_57"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_62"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_67"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_72"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_77"}},
  {"deleteObject": {"objectId": "quote_slide_template"}},
  {"deleteObject": {"objectId": "multi_card_template"}},
  {"deleteObject": {"objectId": "code_slide_template"}}
]
```

### Batch 4 — REORDER

After Batch 3, slides may be out of order (duplicates are inserted after
their source slide, not in plan order). Use the Read → Compare → Fix
strategy from api-patterns.md:

1. Call `get_presentation` to read current slide order
2. Compare to desired order from the slide plan
3. If already correct, skip this batch
4. If not, build targeted `updateSlidesPosition` requests to move
   individual out-of-place slides to their correct positions

---

## Phase 4: VALIDATE

**Goal:** Spot-check the generated presentation and deliver the URL.

### Step 1 — Verify Slide Count

```
get_presentation(
    user_google_email = USER_EMAIL,
    presentation_id   = PRESENTATION_ID
)
```

Confirm:
- Slide count matches plan
- No original template slide IDs remain (none of the 11 original IDs should appear)
- Only `slide_{n}` IDs are present

### Step 2 — Thumbnail Spot-Check

Generate thumbnails for at least 3 slides:
- Title slide (slide_1)
- One middle content slide
- Closing slide (last slide)

```
get_page_thumbnail(
    user_google_email = USER_EMAIL,
    presentation_id   = PRESENTATION_ID,
    page_object_id    = "slide_1",
    thumbnail_size    = "MEDIUM"
)
```

Verify text is populated (not placeholder text) and layout looks correct.

### Step 3 — Deliver URL

Present the URL to [USER_NAME]:

```
https://docs.google.com/presentation/d/{PRESENTATION_ID}/edit
```

Include a brief summary:
- Number of slides generated
- Layout breakdown (e.g., "1 title, 1 agenda, 2 section dividers, 3 content, 1 impact stat, 1 closing")
- Any caveats (e.g., "Slide 6 uses Full-Bleed layout but no image was inserted — add your visual there")

---

## Phase 4B: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Slides Generator - {YYYY-MM-DD}.md`
- **Artifact URL:** Google Slides URL from `copy_drive_file` response

---

## Phase 5: LOG

**Goal:** Record the generation in session scratch.

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Generated presentation: "Cirrius - {Title}" ({N} slides) | URL: {URL}
```

---

## Post-Generation Editing

After delivering a deck, [USER_NAME] may request changes. Handle these with
targeted `batch_update_presentation` calls on the existing presentation.

### Change Slide Text

```json
[
  {"deleteText": {"objectId": "slide_3_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_3_el_0", "insertionIndex": 0, "text": "New title here"}}
]
```

### Add a Slide

1. Determine the layout type needed
2. Build a `duplicateObject` request from the template copy
   - **Important:** Original template slides were deleted in Batch 3.
     To add slides after generation, you must work with the existing
     duplicated slides. Duplicate one of the existing `slide_{n}` IDs
     that uses the desired layout, then clear and repopulate its text.
   - Alternative: If [USER_NAME] needs a layout that wasn't used in the deck,
     regenerate from scratch (re-run Phases 2-4) or create a new copy
     of the template and duplicate just the needed layout.
3. Use `updateSlidesPosition` to place it in the correct position

### Delete a Slide

```json
[{"deleteObject": {"objectId": "slide_5"}}]
```

### Reorder Slides

```json
[{
  "updateSlidesPosition": {
    "slideObjectIds": ["slide_3"],
    "insertionIndex": 5
  }
}]
```

### Insert an Image

See the Image Positioning Reference in `references/api-patterns.md` for all patterns.

**Image decision tree — which positioning to use:**

```
Is this a background/hero image?    → Full-Bleed (edge-to-edge)
Is text on the left?                → Right-Half
Is text on the right?               → Left-Half
Is this a centered diagram/chart?   → Centered with padding
Is text below the image?            → Top-Half
Is text above the image?            → Bottom-Half
Is this a logo or icon?             → Logo positioning (bottom-right)
Unsure?                             → Centered with padding (safe default)
```

**Image source:** All images must be Google Drive files. Use the URL format:
`https://drive.google.com/uc?id={FILE_ID}`

**After insertion:** Use `get_page` to verify the image element ID, then
optionally crop with `updateImageProperties` (see api-patterns.md).

### Replace an Image

To swap an image on an existing slide:
1. Use `get_page` to find the image element ID
2. Use `deleteObject` to remove the old image
3. Use `createImage` with the same positioning to insert the new one

See the Replace Existing Image pattern in `references/api-patterns.md`.

---

## Carousel Generation

Generate 1:1 carousel decks for LinkedIn and social media. Uses a separate
square template with 5 dark-themed layouts optimized for scroll-stopping content.

**Triggers:** "carousel", "LinkedIn slides", "social media slides", "LinkedIn carousel"

### Hard Constraints (Carousel)

1. **NEVER modify the carousel template.** All work happens on copies.
2. **First slide = Hook. Last slide = CTA.** Always.
3. **5-10 slides total.** Fewer than 5 lacks substance; more than 10 loses attention.
4. **One idea per slide.** No bullets, no lists, no compound sentences.
5. **Dark theme only.** All layouts use Dark Grey backgrounds.
6. **Shorter text than presentations.** Max 50 char headlines, 120 char body.
7. **Bolder language.** Scroll-stopping is the goal — provoke, challenge, surprise.

---

### Phase 1C: PLAN CAROUSEL

**Goal:** Transform [USER_NAME]'s input into an approved carousel plan.

#### Step 1 — Gather Input

Accept: topic, key points, existing content to adapt, or a full brief.
Carousels need a clear hook (scroll-stopper) and a single CTA.

#### Step 2 — Read References

Load these files:
- `references/layout-cookbook.md` — Carousel layout catalog (C1-C5), variety rules, deck templates
- `references/brand-config.md` — Carousel content rules, voice adjustments, char limits

#### Step 3 — Select Layouts

Walk the carousel decision tree:

```
First slide?                     → Hook (C1) — always
Is this a single key insight?    → Single-Point (C2)
Is this a numbered item in a series? → Numbered-Point (C3)
Is this a powerful quote?        → Quote (C4)
Last slide?                      → CTA (C5) — always
```

Use deck templates from layout-cookbook.md as starting points:
- **Thought Leadership:** Hook → Single → Num → Num → Num → Quote → CTA (7 slides)
- **Tips & Tricks:** Hook → Num × 5 → Single → CTA (8 slides)
- **Listicle:** Hook → Num × 4 → CTA (6 slides)

#### Step 4 — Enforce Variety

1. First slide MUST be Hook (C1)
2. Last slide MUST be CTA (C5)
3. No two consecutive slides with the same layout (except Numbered-Point runs)
4. Numbered-Point runs max 5 consecutive before a break
5. At least one non-Numbered layout between Hook and CTA
6. 5-10 slides total

#### Step 5 — Draft Content

Follow carousel voice rules from brand-config.md:
- Hook must create curiosity or confrontation
- One idea per slide — no bullets or lists
- CTA is singular and action-oriented
- Sentence case, no trailing punctuation, no emoji
- Respect char limits: 50 char headlines, 120 char body max

#### Step 6 — Present Plan to [USER_NAME]

Display as a table:

```
| # | Layout | Content Preview |
|---|--------|----------------|
| 1 | Hook | "Most AI projects fail before they start" |
| 2 | Single-Point | Key insight about enterprise readiness |
| 3 | Numbered-Point | "01" — First pillar |
| 4 | Numbered-Point | "02" — Second pillar |
| 5 | Numbered-Point | "03" — Third pillar |
| 6 | Quote | Industry quote with attribution |
| 7 | CTA | "Start your AI journey" / @cirriussolutions |
```

**STOP HERE.** Wait for [USER_NAME]'s approval.

---

### Phase 2C: SCAFFOLD

**Goal:** Create a new carousel from the template.

```
copy_drive_file(
    user_google_email = USER_EMAIL,
    file_id           = CAROUSEL_TEMPLATE_ID,
    new_name          = "Cirrius Carousel - {Title}"
)
```

Store returned `id` as `PRESENTATION_ID`.

Verify with `get_presentation` that all 5 carousel template slides are present:
`carousel_hook`, `carousel_single_point`, `carousel_numbered_point`,
`carousel_quote`, `carousel_cta`

---

### Phase 3C: BUILD

Same 4-batch pattern as presentations. Read `references/api-patterns.md`
Carousel Mode section for element IDs and batch examples.

**Batch 1 — DUPLICATE:** One `duplicateObject` per slide in the plan.
Use same `slide_{n}` / `slide_{n}_el_{m}` naming convention.

**Batch 2 — POPULATE:** All carousel elements have placeholder text,
so always `deleteText` then `insertText` for each element.

**Batch 3 — DELETE ORIGINALS:**
```json
[
  {"deleteObject": {"objectId": "carousel_hook"}},
  {"deleteObject": {"objectId": "carousel_single_point"}},
  {"deleteObject": {"objectId": "carousel_numbered_point"}},
  {"deleteObject": {"objectId": "carousel_quote"}},
  {"deleteObject": {"objectId": "carousel_cta"}}
]
```

**Batch 4 — REORDER:** Read → Compare → Fix (same strategy as presentations).

---

### Phase 4C: VALIDATE

1. Verify slide count matches plan
2. Verify no original template slide IDs remain
3. Thumbnail spot-check: Hook (slide_1), one middle slide, CTA (last slide)
4. Deliver URL: `https://docs.google.com/presentation/d/{PRESENTATION_ID}/edit`

Include summary and note: "For LinkedIn, export as PDF via File → Download → PDF"

---

### Phase 4D: Write Task Outputs Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**Skill-specific receipt:**
- **File:** `00_INBOX/[AGENT_NAME] Task Outputs/Receipt - Slides Generator - {YYYY-MM-DD}.md`
- **Artifact URL:** Google Slides URL from `copy_drive_file` response

---

### Phase 5C: LOG

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Generated carousel: "Cirrius Carousel - {Title}" ({N} slides) | URL: {URL}
```

---

## Reference Files

Read these files during the phases indicated:

| File | When to Read | Purpose |
|------|-------------|---------|
| `references/layout-cookbook.md` | Phase 1 (PLAN) | Layout catalog, decision tree, variety rules |
| `references/brand-config.md` | Phase 1 (PLAN) | Voice, punctuation, color rules, logo/motif IDs |
| `references/api-patterns.md` | Phase 3 (BUILD) | Request syntax, element ID mapping, batching strategy |

---

## End-to-End Checklist

Before delivering a presentation to [USER_NAME], verify:

- [ ] Slide count matches approved plan
- [ ] No original template slides remain (all deleted)
- [ ] All slides have `slide_{n}` IDs in correct order
- [ ] Title slide has correct title and subtitle
- [ ] Closing slide has correct contact info
- [ ] No placeholder text remains on any slide
- [ ] Section dividers alternate between Orange and Dark
- [ ] No two consecutive slides use the same layout
- [ ] Body Slides are < 30% of total slide count
- [ ] All text follows brand voice rules (sentence case, no trailing punctuation, no emoji)
- [ ] Thumbnail spot-check shows correct text and layout on 3+ slides
- [ ] Presentation URL is accessible and shared with [USER_NAME]
- [ ] Session scratch entry logged
