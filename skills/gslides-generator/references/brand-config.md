# Cirrius Solutions — Brand Configuration

Brand colors, typography, assets, and presentation voice for slide generation.

---

## Colors

### Primary Palette

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Cirrius Orange | `#f68c1f` | 246, 140, 31 | Primary accent, section dividers, highlights |
| Pale Yellow | `#ffd585` | 255, 213, 133 | Card backgrounds, warm fills |
| Dark Grey | `#4b494a` | 75, 73, 74 | Primary text, headings on light backgrounds |
| Full Black | `#000000` | 0, 0, 0 | Body text, high contrast |
| Bright White | `#FFFFFF` | 255, 255, 255 | Text on dark backgrounds, slide backgrounds |
| Pale Grey | `#abadb0` | 171, 173, 176 | Captions, subtle text, dividers |

### Accent Palette

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Sat Teal | `#0f9a8f` | 15, 154, 143 | Data viz, diagrams, accent shapes |
| Sat Cyan | `#1e8ec6` | 30, 142, 198 | Data viz, diagrams, accent shapes |
| Sat Magenta | `#cf327f` | 207, 50, 127 | Emphasis, alerts, callouts |
| Pale Teal | `#95d1cc` | 149, 209, 204 | Light fills, card backgrounds |
| Pale Cyan | `#9bcde6` | 155, 205, 230 | Light fills, card backgrounds |
| Pale Magenta | `#dfadc6` | 223, 173, 198 | Light fills, card backgrounds |

### Alternate Colorway (Cirrius Solutions Military)

| Name | Hex | Usage |
|------|-----|-------|
| CSM Brown | `#6b3e1a` | Military-themed materials only |
| CSM Olive | `#3d4221` | Military-themed materials only |
| CSM Khaki | `#ebcca3` | Military-themed materials only |

### Color Contrast Rules

- **Light on Dark:** White/Pale Yellow text on Dark Grey, Black, Orange, or Saturated accents
- **Dark on Light:** Dark Grey/Black text on White, Pale Yellow, or Pale accent backgrounds
- **Never:** Light on light (e.g., pale yellow text on white background)
- **Never:** Two accent colors together without a primary color
- **Never:** Same color family for text and background (e.g., pale teal text on sat teal)
- Orange is NEVER used as text color — only as background, border, or shape fill

---

## Typography

| Role | Font | Weight | Usage |
|------|------|--------|-------|
| Headings | Montserrat | Semi-Bold (600) | Slide titles, section headers, emphasis |
| Accents | Montserrat | Regular (400) | Subtitles, labels, captions |
| Body | Alike | Regular (400) | Paragraph text, bullet items, descriptions |

### Rules

- Sentence case for all headings (capitalize first word + proper nouns only)
- Never ALL CAPS except abbreviations (COP, SDR, BVA, AI)
- Template enforces minimum font sizes — do not override via API unless necessary
- For programmatic text boxes, use minimum 14pt body / 20pt headings

---

## Logo Assets

**Drive Folder:** `1q35uWyYsR3YOkjN0bZ5ztWXp15JC4I6W`

| File | Drive ID | Use When |
|------|----------|----------|
| Primary | `1rolNvFp72q14do1Uq2MzAa6GSQhcEqmG` | Default — light backgrounds |
| Primary Horizontal | `18e_aavU6LwtacYa0hHk7f1mmXR5MVVpM` | Banners, headers, horizontal layouts |
| Dark Mode | `11DfCv_FVhcKw_WYTu-4_VVDsE-HW2xO3` | Dark backgrounds (grey/black) |
| Dark Grey | `1hmrPqAY20tsg6OLlkBMkj60u88tJUQsk` | Single-color uses (sparingly) |
| White | `1cWow7L03GF17d1kVOEjS6I0AbdxbeF88` | Single-color on dark backgrounds (sparingly) |
| Single Color Outline | `1VFYParefq8isfSY_q9SQyPP_TxvB_jB-` | Inscribing, engraving — NOT for slides |
| Military Honor | `1k1aQikNmw9NZS__N85x2oL5xP_vifEgS` | Veteran's Day, Memorial Day, military-related |

**Logo insertion URL pattern:** `https://drive.google.com/uc?id={DRIVE_ID}`

**Important:** Logo is NOT approved for alteration by generative AI. Use only the approved files above.

---

## Motif Assets

**Drive Folder:** `1AGpRnvU3OGO6wFOCAoU6JO3-GAniTzgD`

| File | Drive ID | Description |
|------|----------|-------------|
| Amoeba - Orange | `1_sZlP5_0cbUbISFVVG8xiBkcj6R0EA6Q` | Large organic shape, orange |
| Amoeba - Pale Yellow | `1a_XjNIZOHq1jfQytS_kpAW6ve3j6WD00` | Large organic shape, pale yellow |
| Amoeba - Pale Grey | `1CWk-N69SDvPJDvScRFBl3gX0X2F4ru1X` | Large organic shape, pale grey |
| Amoeba - Dark Grey | `18R5FDEO2Jk3sZS33IB5DE1DO9yAOxeb-` | Large organic shape, dark grey |
| Amoeba Arm - Dark Grey | `1xWD_qzCQOaQGekBS8Gu-0yc-AcS5XtQY` | Partial organic shape, dark grey |
| Amoeba Arm - Orange | `1ZUy30P6nqpIirDepKnlCn1wh3xBCiF17` | Partial organic shape, orange |
| Amoeba Arm - White | `1hGXAZtUIS35wSamOk2tRBEF5moACyRzi` | Partial organic shape, white |
| Cloud - Pale Yellow | `1_vPRwIFmxT3TvStnDO-D3SMZ_-bg8z06` | Cloud motif, pale yellow |

Note: Motif placement is primarily handled by template layouts. Reference these IDs
only when programmatically inserting motifs into custom elements.

---

## Presentation Voice

Adapted from the Cirrius Branding Guide — External Documentation voice.

### Tone

- **Trusted advisor** — professional expertise with personable delivery
- **Outcome-focused** — lead with what the audience gains, not what we do
- **Simplifier** — make complex ideas accessible without dumbing down
- **Confident, not arrogant** — "we've delivered this" not "we're the best"

### Writing Rules for Slides

- Lead with the answer; supporting detail below
- One idea per slide — if you need "and", consider splitting into two slides
- Bullet items: start with action verbs or concrete nouns (not "We will...")
- Stats should be round numbers when practical ("~550 hours" not "548.3 hours")
- Every stat needs context: what does this number mean for the audience?
- Medium-formal word choice — professional but not stiff
- Low excitement punctuation — periods preferred over exclamation marks
- No emoji on slides

### Punctuation Rules for Slides

| Element | Rule |
|---------|------|
| Titles | No trailing periods or commas |
| Subtitles | No trailing punctuation |
| Bullet items | No trailing periods (unless full sentences) |
| Stats/Numbers | Clean format, no trailing punctuation |
| Labels | Short, no trailing punctuation |

---

## Carousel Content Rules

Carousels (1:1 slides for LinkedIn/social media) follow the same brand colors and typography but with tighter content constraints.

### Content Constraints

| Element | Max Chars | Notes |
|---------|-----------|-------|
| Hook headline | 50 | Must create curiosity or confrontation |
| Hook subtext | 80 | Optional — supporting detail |
| Single-point main | 60 | One idea, no bullets |
| Single-point detail | 120 | Supporting context |
| Numbered point number | 2 | "01", "02", etc. |
| Numbered point title | 40 | Short and punchy |
| Numbered point detail | 100 | Supporting context |
| Quote text | 150 | Shorter than presentation quotes |
| Quote attribution | 60 | "— Name, Title" |
| CTA headline | 30 | Short and direct |
| CTA action text | 25 | Singular call to action |
| CTA handle | 20 | @username or URL |

### Voice Adjustments for Carousel

- **Bolder, more provocative language** — scroll-stopping is the goal
- **One idea per slide** — no bullets, no lists, no compound sentences
- **Hook slide must create curiosity or confrontation** — pose a question, challenge an assumption, or state a surprising fact
- **CTA slide is singular and action-oriented** — one thing to do, not three
- **Dark theme only** — consistent with LinkedIn best practices
- **Shorter text than presentations** — 50 char headlines, 120 char body max
- **No trailing punctuation** on any element (same as presentations)
