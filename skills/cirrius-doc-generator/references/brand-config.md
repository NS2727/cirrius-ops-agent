# Cirrius Document Brand Config

## Voice (External Documentation)

- Trusted advisor tone
- Personable with medium-formal word choice
- Professional, expert language that simplifies complex ideas
- Low excitement punctuation (calm, measured tone)
- No emoji
- No double hyphens or em dashes (use single hyphens only)

## Text Rules

- **Headings:** Sentence case (capitalize first word + proper nouns only)
- **Headings:** No trailing punctuation
- **Body:** Lead with the answer; supporting detail follows
- **Bullets:** Start with action verbs or concrete nouns
- **Stats:** Round numbers with context ("~550 hours saved" not "548.3 hours")
- **Lists:** Parallel structure (all start with same part of speech)

## Brand Fonts and Colors

| Element | Font | Weight | Size | Color | CSS |
|---------|------|--------|------|-------|-----|
| H1 heading | Montserrat | Bold (700) | 16pt | Dark Grey #4b494a | `font-family: Montserrat, sans-serif; font-weight: 700; font-size: 16pt; color: #4b494a;` |
| H2 heading | Montserrat | Bold (700) | 12pt | Dark Grey #4b494a | `font-family: Montserrat, sans-serif; font-weight: 700; font-size: 12pt; color: #4b494a;` |
| Body text | Alike | Regular | 11pt | Black #000000 | `font-family: Alike, serif; font-size: 11pt; color: #000000;` |
| Table header | Montserrat | Bold (700) | 10pt | Black | `font-family: Montserrat, sans-serif; font-weight: 700; font-size: 10pt;` |
| Table body | Alike | Regular | 10pt | Black | `font-family: Alike, serif; font-size: 10pt;` |
| Doc title (header) | Montserrat | Bold (700) | 20pt | Dark Grey #4b494a | `font-family: Montserrat, sans-serif; font-weight: 700; font-size: 20pt; color: #4b494a;` |

## Colors

| Name | Hex | Use |
|------|-----|-----|
| Cirrius Orange | #f68c1f | Horizontal rules, accent elements |
| Dark Grey | #4b494a | All heading text, document title |
| Black | #000000 | Body text |

## Branded Header

Every document starts with a header block containing:
- **Left:** Cirrius Solutions Primary Horizontal logo (base64 embedded PNG)
- **Right:** Document title in Montserrat Bold 20pt Dark Grey
- **Below:** 3px Cirrius Orange horizontal rule

The logo PNG is stored at `references/logos/cirrius-logo-primary-horizontal.png` and base64 encoded at generation time.

## Style Assignment Rules

These rules govern what HTML element to use for each content type.

| Content Type | HTML Element | Example |
|---|---|---|
| Major section title | `<h1>` | "Q1 sales performance and pipeline health" |
| Subsection title | `<h2>` | "Closed won ($3,804,684)" |
| Label with value | `<p><b>Label:</b> Value</p>` | "**Lead:** [USER_NAME]" |
| Body paragraph | `<p>` | Purpose text, context paragraphs |
| Bullet points | `<ul><li>` | Discussion points, action items |
| Numbered list | `<ol><li>` | Sequential steps |
| Tabular data (3+ columns) | `<table>` with `<th>` | Deal tables, comparison matrices |
| Section separator | `<hr />` | Orange rule between major sections |

### Anti-patterns

- **Never** use `<h1>` or `<h2>` for metadata ("Lead:", "Attendees:", "Purpose:", "Context:")
- **Never** use headings for list items or action item lines
- **Never** render tabular data as plain text
- **Never** apply headings to more than ~12 elements in a single document

### Decision tree

1. Is it a major named section? -> `<h1>`
2. Is it a named subsection? -> `<h2>`
3. Is it a label followed by a value? -> `<p><b>Label:</b> Value</p>`
4. Is it one item in a list? -> `<ul><li>` or `<ol><li>`
5. Is it a paragraph of prose? -> `<p>`
6. Is it data with 3+ columns? -> `<table>`
