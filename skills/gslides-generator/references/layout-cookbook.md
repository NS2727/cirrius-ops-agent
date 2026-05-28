# Layout Cookbook — Cirrius Deck Template

Complete catalog of all layouts in the master template. Read this during Phase 1 (slide planning)
to select the right layout for each content block.

**Master Template ID:** `1UkZcMdaxI3RqHyLqT4U3KqFAahl8mMY83IWZ82phKzY`

---

## Quick Reference

| # | Layout | Slide ID | Best For |
|---|--------|----------|----------|
| 1 | Title Slide | `p` | Opening — presentation title + subtitle |
| 2 | Section Title (Orange) | `g3c241362fc1_0_43` | Warm section transitions |
| 3 | Agenda | `g3bcdccd6440_0_27` | Topic list / table of contents |
| 4 | Section Title (Dark) | `g3c241362fc1_0_48` | Cool/serious section transitions |
| 5 | Body Slide | `g3c241362fc1_0_52` | Title + paragraph or bullet list |
| 6 | Full-Bleed Image | `g3bc611e631f_0_13` | Visual impact, screenshots, diagrams |
| 7 | Split Content | `g3c241362fc1_0_57` | Two-part layout: header/visual + bullets |
| 8 | Alternate Section | `g3c241362fc1_0_62` | Bold statement, key takeaway |
| 9 | Impact Statistic | `g3c241362fc1_0_67` | Big number with context |
| 10 | Text + Image | `g3c241362fc1_0_72` | Narrative text alongside a visual |
| 11 | Closing / Contact | `g3c241362fc1_0_77` | Final slide — contact info |
| 12 | Quote Slide | `quote_slide_template` | Pull-quote with attribution |
| 13 | Multi-Card | `multi_card_template` | 3-card layout for pillars, features, steps |
| 14 | Code Slide | `code_slide_template` | Code snippets, technical examples, API responses |

---

## Layout Details

### 1. Title Slide

- **Slide ID:** `p`
- **Purpose:** Opening slide — every deck starts here
- **Best For:** Presentation title + subtitle, tagline, or date
- **Avoid When:** Never skip — always use as slide 1

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `i0` | Title | 60 chars — main presentation title |
| `i1` | Subtitle | 120 chars — tagline, date, presenter, or brief descriptor |

**Notes:** Subtitle supports `\n` for line breaks (e.g., "Subtitle Line 1\nSubtitle Line 2").

---

### 2. Section Title (Orange)

- **Slide ID:** `g3c241362fc1_0_43`
- **Purpose:** Warm-toned section divider
- **Best For:** Introducing major sections, shifting topics, energetic transitions
- **Avoid When:** Back-to-back with another Section Title — use at least 2-3 content slides between section breaks

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_44` | Section Title | 40 chars — short, punchy section name |

**Notes:** Alternate between Orange and Dark section titles for variety.

---

### 3. Agenda

- **Slide ID:** `g3bcdccd6440_0_27`
- **Purpose:** Table of contents or topic overview
- **Best For:** Slide 2 in most decks — sets the roadmap
- **Avoid When:** Decks under 6 slides (agenda adds overhead without value)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3bcdccd6440_0_28` | Heading | 20 chars — usually "Agenda" or "Today's Topics" |
| `g3bcdccd6440_0_31` | Agenda Items | 4-8 items, each under 50 chars, separated by `\n` |

**Notes:** Items are currently formatted as a text list. Use `\n` between items.

---

### 4. Section Title (Dark)

- **Slide ID:** `g3c241362fc1_0_48`
- **Purpose:** Cool/serious-toned section divider
- **Best For:** Introducing analytical sections, transitions to data-heavy content
- **Avoid When:** Back-to-back with another Section Title

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_49` | Section Title | 40 chars — short, punchy section name |

**Notes:** Use for contrast with Orange section titles. Good for "deep dive" or "technical" sections.

---

### 5. Body Slide

- **Slide ID:** `g3c241362fc1_0_52`
- **Purpose:** Standard content slide with title and body text
- **Best For:** Explanatory content, bullet lists, paragraph text
- **Avoid When:** Content is purely visual, or when a more visual layout fits (see decision tree)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_53` | Title | 50 chars — slide heading |
| `g3c241362fc1_0_56` | Body | 300 chars — paragraph text or 4-6 bullet items separated by `\n` |

**Notes:** This is the "default" layout — but ALWAYS check the decision tree first. Visual layouts (Split Content, Impact Stat, etc.) are preferred when content fits.

---

### 6. Full-Bleed Image

- **Slide ID:** `g3bc611e631f_0_13`
- **Purpose:** Visual-dominant slide
- **Best For:** Screenshots, architecture diagrams, photos, demo previews
- **Avoid When:** No relevant visual exists — don't use with placeholder images

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3bc611e631f_0_14` | Text Area 1 | Caption or overlay title (optional) |
| `g3bc611e631f_0_15` | Text Area 2 | Secondary caption or description (optional) |

**Notes:** Both text elements currently show as empty in the template. Populate only if needed for captions. Primary purpose is the visual background — consider inserting an image via `createImage` request on this slide.

---

### 7. Split Content

- **Slide ID:** `g3c241362fc1_0_57`
- **Purpose:** Two-part layout with a header/visual area and bullet list
- **Best For:** Feature highlight + supporting details, before/after, concept + examples
- **Avoid When:** Content doesn't naturally split into two parts

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_58` | Small Section Header | 25 chars — category label or short title |
| `g3c241362fc1_0_59` | Impact Area | 100 chars — bold statement, key visual text, or sub-heading |
| `g3c241362fc1_0_82` | Bullet List | 4 items, each under 60 chars, separated by `\n` |

**Notes:** Three elements make this layout versatile. The "Impact Area" can hold a bold number, image description, or short narrative.

---

### 8. Alternate Section

- **Slide ID:** `g3c241362fc1_0_62`
- **Purpose:** Bold statement or key takeaway — visual emphasis
- **Best For:** Single powerful statement, provocative question, "the one thing to remember"
- **Avoid When:** Content requires explanation (use Body Slide instead)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_63` | Main Point | 80 chars — bold statement, supports `\n` for subtitle below |

**Notes:** Template text shows "Main Point" with "(Alternate Section)" on a second line. Use `\n` if you want a subtitle beneath the main statement.

---

### 9. Impact Statistic

- **Slide ID:** `g3c241362fc1_0_67`
- **Purpose:** Highlight a single impressive number or metric
- **Best For:** KPIs, ROI numbers, growth metrics, time savings
- **Avoid When:** You have multiple stats (need a multi-stat layout — Phase 2)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_68` | Statistic | 15 chars — the big number (e.g., "45%", "$2.4M", "10x") |
| `g3c241362fc1_0_69` | Context | 100 chars — what the number means |

**Notes:** The statistic element should be short and impactful. Context provides the "so what" — always explain what the number means for the audience.

---

### 10. Text + Image

- **Slide ID:** `g3c241362fc1_0_72`
- **Purpose:** Narrative text alongside a visual element
- **Best For:** Case studies, process explanations with diagrams, feature descriptions with screenshots
- **Avoid When:** No relevant visual exists

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_73` | Title | 50 chars — slide heading |
| `g3c241362fc1_0_74` | Body Text | 200 chars — narrative text next to image area |

**Notes:** Image area may need to be populated via `createImage` request if the template has a placeholder. Position image in the remaining slide area.

---

### 11. Closing / Contact

- **Slide ID:** `g3c241362fc1_0_77`
- **Purpose:** Final slide — contact information and sign-off
- **Best For:** Last slide of every deck
- **Avoid When:** Never skip — always use as final slide

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `g3c241362fc1_0_85` | Contact Info | Multi-line: Name, Title, Email, Phone, URL separated by `\n` |

**Notes:** Default format:
```
[USER_NAME]
[CIRRIUS_ROLE], Cirrius Solutions
E: [USER_EMAIL]
P: (XXX) XXX-XXXX
www.cirriussolutions.com
```
Adjust name/title/contact as appropriate for the presenter.

---

### 12. Quote Slide

- **Slide ID:** `quote_slide_template`
- **Purpose:** Pull-quote or testimonial with attribution
- **Best For:** Customer quotes, thought leadership statements, powerful citations, team testimonials
- **Avoid When:** Quote is longer than 200 chars (use Body Slide instead); no source to attribute

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `quote_slide_template_el_0` | Quote Text | 200 chars — the quote itself (centered, white, Alike 28pt) |
| `quote_slide_template_el_1` | Attribution | 80 chars — "— Name, Title" format (centered, Pale Grey, Montserrat 16pt) |

**Notes:** Decorative orange open-quote mark and thin orange accent line between quote and attribution auto-clone during duplication. Both text elements have placeholder text — use `deleteText` before `insertText`. Center alignment is preserved from template.

---

### 13. Multi-Card

- **Slide ID:** `multi_card_template`
- **Purpose:** Three equal cards for pillars, features, steps, or comparisons
- **Best For:** 3-pillar frameworks, feature highlights, process steps, side-by-side comparisons
- **Avoid When:** Content is unequal in weight (use Split Content instead); more than 3 items without modification

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `multi_card_template_el_0` | Slide Title | 40 chars — main heading above all cards (Montserrat Bold 28pt, Dark Grey) |
| `multi_card_template_el_1` | Card 1 Title | 15 chars — first card heading (Montserrat Bold 18pt, Dark Grey) |
| `multi_card_template_el_2` | Card 1 Description | 80 chars — first card body text (Alike 14pt, Dark Grey) |
| `multi_card_template_el_3` | Card 2 Title | 15 chars — second card heading (Montserrat Bold 18pt, Dark Grey) |
| `multi_card_template_el_4` | Card 2 Description | 80 chars — second card body text (Alike 14pt, Dark Grey) |
| `multi_card_template_el_5` | Card 3 Title | 15 chars — third card heading (Montserrat Bold 18pt, Dark Grey) |
| `multi_card_template_el_6` | Card 3 Description | 80 chars — third card body text (Alike 14pt, Dark Grey) |

**Notes:** Cards have light grey backgrounds with orange accent bars at top and numbered labels ("01", "02", "03") — all decorative and auto-clone during duplication. All 7 text elements have placeholder text — use `deleteText` before `insertText`.

**Programmatic extension (4-5 cards):** To add more cards, duplicate the slide and programmatically create additional card shapes using `createShape`. Recalculate X positions: card_width = (8,229,600 - (N-1) × gap) / N EMU where gap = 342,900 EMU. Adjust card background, accent bar, number, title, and description positions for each additional card.

---

### 14. Code Slide

- **Slide ID:** `code_slide_template`
- **Purpose:** Display code snippets, API responses, or technical content with monospace formatting
- **Best For:** Code examples, JSON/XML payloads, CLI output, technical demonstrations, config files
- **Avoid When:** Content is not code/technical (use Body Slide); code exceeds ~25 lines (consider splitting)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `code_slide_template_el_0` | Title | 50 chars — slide heading (Montserrat Bold 24pt, white) |
| `code_slide_template_el_1` | Language Label | 20 chars — e.g., "Python", "JSON", "Bash" (Montserrat 12pt, Pale Grey, right-aligned). Optional — `deleteText` to clear if unused |
| `code_slide_template_el_2` | Code Text | 500 chars — monospace code content (Courier New 14pt, white on black). Use `\n` for line breaks |
| `code_slide_template_el_3` | Caption | 120 chars — note or explanation below code (Alike 12pt, Pale Grey). Optional — `deleteText` to clear if unused |

**Notes:** Dark Grey slide background with black code block area. All 4 text elements have placeholder text — use `deleteText` before `insertText`. Elements el_1 (language label) and el_3 (caption) are optional; clear with `deleteText` if not needed. Code block background rectangle (`code_slide_template_code_bg`) auto-clones during duplication. Multiline code renders correctly with `\n` separators.

---

## Visual-First Decision Tree

**Default to visual layouts. Body Slide is the LAST RESORT, not the default.**

Before selecting Body Slide for any content block, walk through this tree:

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
Is this the closing?                → Closing / Contact
None of the above fit?              → NOW use Body Slide
```

---

## Variety Enforcement Rules

1. **No two consecutive slides** with the same layout
2. **Body Slide should be < 30%** of total slides
3. **Section breaks should alternate** between Orange and Dark
4. **At least one visual layout** (Impact Stat, Alternate Section, Full-Bleed, Split Content) per 4 slides
5. **Section breaks are structural** — don't count them toward layout variety

---

## Common Deck Templates

### Client Proposal (12-15 slides)
```
1. Title Slide
2. Agenda
3. Section Title (Orange) — "The Challenge"
4. Body Slide — Current state / pain points
5. Impact Statistic — Cost of problem
6. Section Title (Dark) — "Our Approach"
7. Split Content — Solution overview
8. Body Slide — Phase 1 details
9. Body Slide — Phase 2 details
10. Section Title (Orange) — "Expected Outcomes"
11. Impact Statistic — ROI / time savings
12. Text + Image — Implementation timeline
13. Alternate Section — Key takeaway
14. Closing / Contact
```

### Internal Brief (8-10 slides)
```
1. Title Slide
2. Agenda
3. Body Slide — Background
4. Impact Statistic — Key metric
5. Split Content — Analysis + details
6. Body Slide — Recommendations
7. Alternate Section — Decision needed
8. Closing / Contact
```

### Thought Leadership (10-12 slides)
```
1. Title Slide
2. Alternate Section — Provocative opening statement
3. Body Slide — Context
4. Impact Statistic — Industry data
5. Section Title (Orange) — "What's Changing"
6. Split Content — Trend 1
7. Split Content — Trend 2
8. Section Title (Dark) — "What This Means"
9. Body Slide — Implications
10. Alternate Section — Call to action
11. Closing / Contact
```

---

## Carousel Layouts (1:1 Template)

**Carousel Template ID:** `1z7DJAHjD19r6Jgl54kCd3xvLShS6pHsaNSLYrecX7VY`
**Page Size:** 6,858,000 x 6,858,000 EMU (7.5" x 7.5")

All carousel slides use Dark Grey (#4b494a) backgrounds. Dark theme only.

### Carousel Quick Reference

| # | Layout | Slide ID | Best For |
|---|--------|----------|----------|
| C1 | Hook | `carousel_hook` | Opening scroll-stopper — curiosity or confrontation |
| C2 | Single-Point | `carousel_single_point` | One idea per slide with supporting detail |
| C3 | Numbered-Point | `carousel_numbered_point` | Numbered insight — "01", "02", etc. |
| C4 | Quote | `carousel_quote` | Attribution quote or testimonial |
| C5 | CTA | `carousel_cta` | Call to action closing slide |

---

### C1. Hook Slide

- **Slide ID:** `carousel_hook`
- **Purpose:** Scroll-stopping opening slide
- **Best For:** First slide of every carousel — creates curiosity or confrontation
- **Avoid When:** Never skip — always use as slide 1

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `carousel_hook_el_0` | Hook Text | 50 chars — bold, scroll-stopping headline (Montserrat Bold 36pt, white, centered) |
| `carousel_hook_el_1` | Subtext | 80 chars — optional supporting detail (Alike 18pt, Pale Grey, centered) |

**Notes:** Orange accent bars at top and bottom (decorative, auto-clone). Subtext is optional — clear with `deleteText` if not needed.

---

### C2. Single-Point Slide

- **Slide ID:** `carousel_single_point`
- **Purpose:** One idea per slide
- **Best For:** Core content slides — each makes a single point
- **Avoid When:** Content has multiple sub-points (use Numbered-Point instead)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `carousel_single_point_el_0` | Main Point | 60 chars — the key idea (Montserrat Bold 28pt, white) |
| `carousel_single_point_el_1` | Supporting Detail | 120 chars — context or elaboration (Alike 16pt, Pale Grey) |

**Notes:** Orange accent line on left edge (decorative, auto-clone). No bullets or lists — one sentence per element.

---

### C3. Numbered-Point Slide

- **Slide ID:** `carousel_numbered_point`
- **Purpose:** Numbered insight for listicle-style carousels
- **Best For:** Tips, steps, reasons — anything that benefits from numbering
- **Avoid When:** Content is a standalone idea (use Single-Point)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `carousel_numbered_point_el_0` | Number | 2 chars — "01", "02", etc. (Montserrat Bold 72pt, orange) |
| `carousel_numbered_point_el_1` | Point Title | 40 chars — short heading (Montserrat Bold 24pt, white) |
| `carousel_numbered_point_el_2` | Point Detail | 100 chars — supporting context (Alike 16pt, Pale Grey) |

**Notes:** Number is prominently displayed as a design element, not just a label.

---

### C4. Quote Slide (Carousel)

- **Slide ID:** `carousel_quote`
- **Purpose:** Attribution quote or testimonial
- **Best For:** Customer quotes, expert citations, team testimonials
- **Avoid When:** Quote exceeds 150 chars (split or paraphrase)

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `carousel_quote_el_0` | Quote Text | 150 chars — the quote (Alike 24pt, white) |
| `carousel_quote_el_1` | Attribution | 60 chars — "— Name, Title" (Montserrat 14pt, orange) |

**Notes:** Decorative orange open-quote mark auto-clones. Attribution uses orange text (carousel only).

---

### C5. CTA Slide

- **Slide ID:** `carousel_cta`
- **Purpose:** Call to action — closing slide
- **Best For:** Last slide of every carousel
- **Avoid When:** Never skip — always use as final slide

| Element ID | Role | Max Content |
|-----------|------|-------------|
| `carousel_cta_el_0` | Headline | 30 chars — short and direct (Montserrat Bold 28pt, white, centered) |
| `carousel_cta_el_1` | CTA Text | 25 chars — singular call to action (Montserrat 18pt, orange, centered) |
| `carousel_cta_el_2` | Handle | 20 chars — @username or URL (Alike 14pt, Pale Grey, centered) |

**Notes:** Orange accent bar at top (decorative, auto-clone). CTA text is orange for emphasis.

---

### Carousel Variety Rules

1. **First slide = Hook, last slide = CTA** — always
2. **5-10 slides total** — optimal for LinkedIn engagement
3. **One idea per slide** — no bullets, no lists
4. **No two consecutive Numbered-Point slides** with the same formatting — vary the numbers
5. **Mix Single-Point and Numbered-Point** for visual variety in the middle
6. **Quote slide works best at position 3-5** — after establishing context

### Carousel Deck Templates

**Thought Leadership (7 slides)**
```
1. Hook — Provocative question or claim
2. Single-Point — Context / why this matters
3. Numbered-Point — Insight 01
4. Numbered-Point — Insight 02
5. Quote — Supporting expert/customer quote
6. Single-Point — So what / implications
7. CTA — Follow / connect / learn more
```

**Tips & Tricks (8 slides)**
```
1. Hook — "X things you need to know about..."
2. Numbered-Point — Tip 01
3. Numbered-Point — Tip 02
4. Numbered-Point — Tip 03
5. Numbered-Point — Tip 04
6. Numbered-Point — Tip 05
7. Single-Point — Bonus insight
8. CTA — Follow for more
```

**Listicle (6 slides)**
```
1. Hook — Bold claim or surprising stat
2. Single-Point — The problem
3. Single-Point — The solution
4. Quote — Proof point
5. Single-Point — Key takeaway
6. CTA — Next step
```
