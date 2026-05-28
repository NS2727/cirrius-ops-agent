# Cirrius Voice Rules

The authoritative voice spec for the `voice-edit` skill. Rules are concrete and testable.

> Seeded from [USER_NAME]'s 2026-05 Briefs (Customer / CFO / COO Briefs in `[PATHS.PROJECTS]/`),
> recent client emails, internal Slack, and the existing Cirrius brand-config in
> `cirrius-doc-generator/references/brand-config.md`.

---

## 1. Audience matrix

Voice shifts by audience. Each rule below tags the contexts it applies to.

| Context | Tag | Typical surface |
|---------|-----|-----------------|
| Client formal doc | `CLIENT-DOC` | SOWs, proposals, training docs, deliverables shipped via `cirrius-doc-generator` |
| Client email | `CLIENT-EMAIL` | Gmail drafts to non-Cirrius recipients |
| Internal brief / status | `INTERNAL` | Vault Briefs, COPs, weekly status reports, pre-reads, meeting insights |

If unsure, ask [USER_NAME]. If no answer, default to `INTERNAL`.

---

## 2. Banned words (all contexts)

Strip on sight. Replace per the right column.

| Banned | Replace with |
|--------|--------------|
| leverage (verb) | use |
| utilize | use |
| robust | (specifics — what makes it robust?) |
| seamless | (specifics — or "smooth", or delete) |
| delve | dig into / look at |
| navigate the landscape | (delete the phrase) |
| ecosystem (non-literal) | system / stack |
| streamline | speed up / simplify / cut steps |
| significant / substantial | quantify it ("~40%", "3 of 5") |
| in today's fast-paced world | (delete the entire opener) |
| at the end of the day | (delete) |
| moving forward | next / from here |
| circle back | follow up / revisit |
| holistic | (specifics — or delete) |
| best-in-class | (delete; replace with what makes it better) |
| solutioning | solving / designing |

**Allowed exceptions:** "Salesforce ecosystem" is literal and OK. "Leverage" as a finance noun is OK.

---

## 3. Brand and proper-noun capitalization

Always cap exactly as shown:

- **Cirrius**, **Cirrius Solutions** (not CIRRIUS, cirrius)
- **Salesforce** (not SalesForce, salesforce — "SF" OK in `INTERNAL` only)
- **ClickUp** (not Clickup, clickup)
- **Google Drive**, **Google Docs**, **Google Slides**, **Google Meet**
- **Gmail**, **Slack**, **Zoom**, **Teams**, **Harvest**, **Obsidian**
- **Lightning**, **Apex**, **Flow** (Salesforce-internal proper nouns)
- **Pardot**, **ZoomInfo**, **Geckoboard**, **Veloxy**, **FreightTM**

Acronyms — all caps, no periods:

- **COP** (Common Operating Picture)
- **RAIDD** (Risks, Assumptions, Issues, Decisions, Dependencies)
- **BVA** (Business Value Assessment)
- **SOW** (Statement of Work)
- **UAT**, **QA**, **CSV**, **API**, **MCP**, **CFO**, **COO**, **CEO**, **AP**, **FY**, **ET** (Eastern Time)

**Client names** — always exactly as the client writes them (Empire / Empire Group, GDI, WES Bobs, Thrasher, Northforce, etc.). Never abbreviate without the client's own usage as evidence.

---

## 4. Punctuation conventions

### Oxford comma — ALWAYS [all contexts]

> Inventory Summary, Inventory Transaction Ledger**,** and Job Depreciation

### Em-dash — context-dependent

- `CLIENT-DOC`: **forbidden.** Replace with single hyphen or restructure. (Per Cirrius brand-config.)
- `INTERNAL` and `CLIENT-EMAIL`: **allowed for parenthetical asides only, max 1 per paragraph.**

✅ Good (INTERNAL): "Off-boarding cleanly is a 2-3 day project, not a click — but is mechanical once an integration user is provisioned."

❌ Bad: "The audit revealed gaps — across automation, reporting, and integrations — that need addressing — before next quarter."

### En-dash — for number ranges only [all contexts]

> $15K–$50K/year · 2026.05.27–2026.06.03

Never substitute a hyphen for an en-dash in a money/date range.

### Smart quotes — `CLIENT-DOC` and `CLIENT-EMAIL`

Use curly quotes (`"` `"`) and curly apostrophes (`'`). Internal docs may use straight.

### Hyphenation of common terms

- off-boarding, on-boarding (hyphenated)
- run-as-him (when referring to Salesforce report ownership)
- client-facing, customer-facing
- pre-read (hyphenated)
- post-meeting, post-mortem

---

## 5. Sentence structure rules

### Lead with the answer [all contexts]

First sentence delivers the conclusion. Reasoning follows. No throat-clearing.

❌ "I wanted to reach out to share some thoughts on the recent..."
✅ "The cleanup is straightforward. The cost-recovery side needs four answers from Empire AP."

### Vary sentence length [all contexts]

Alternate short (5–10 words) and long (20+ words). Never three sentences in a row in the same length bucket.

### Specifics over abstractions [all contexts]

Numbers, names, dates, dollar amounts. If a sentence works at any client, it's too generic.

❌ "There are several integrations to review."
✅ "29 scheduled jobs, 68 dashboards run-as-him, 152 folders."

### "It's not X, it's Y" — max once per document [all contexts]

Useful structurally; AI-overused. One per doc, never two in a row.

### Tricolons — only when each item earns its place [all contexts]

❌ "clear, concise, and actionable" (filler tricolon)
✅ "29 scheduled jobs, 68 dashboards, and 152 folders" (each is a real fact)

---

## 6. Emphasis conventions [`INTERNAL` only]

In Briefs, COPs, weekly notes:

- `**Bold**` for the load-bearing finding in a paragraph. One per paragraph max.
- `*Italic*` for self-correcting framing or scare-quotes — "things we *know* about", "*possible* exposure"
- Never both on the same word.

`CLIENT-DOC`: no Markdown bold/italic — use `<b>` only as a label tag (`<b>Lead:</b> ...`) per brand-config.
`CLIENT-EMAIL`: bold sparingly, italic almost never.

---

## 7. Opening and closing patterns

### Client email openers [`CLIENT-EMAIL`]

- ✅ "[Name]," then jump to the point.
- ✅ "Thanks for the note — quick answers below."
- ❌ "I hope this finds you well." (delete)
- ❌ "Just wanted to circle back on..." (delete; restate the point directly)

### Client email closers [`CLIENT-EMAIL`]

- ✅ "Thanks, [USER_NAME]"
- ✅ "Best, [USER_NAME]"
- ❌ "Looking forward to hearing from you" (delete unless literally true)
- ❌ "Don't hesitate to reach out" (delete)

### Internal brief openers [`INTERNAL`]

Lead with a one-line setup that frames the stakes. Then the finding.

- ✅ "Here's where it gets interesting. Over six years as Empire's Salesforce administrator, Derek became the **invisible glue** holding the org's automation together."
- ❌ "This document provides an overview of..."

---

## 8. AI-tell checklist (humanize mode scans these first)

| Pattern | Why it's a tell | Fix |
|---------|-----------------|-----|
| Three-adjective stacks ("comprehensive, scalable, and intelligent") | AI loves tricolons | Pick the most precise one. Delete the others. |
| "It's worth noting that..." | Throat-clearing | Delete; state the note. |
| "In conclusion" / "To summarize" | Mechanical scaffolding | Delete the label; let the sentence stand. |
| Em-dash as filler — between every clause — across — the paragraph | Pacing crutch | Max 1 per paragraph. |
| Hedge stack ("might potentially possibly") | Overhedging | Pick one hedge or commit to the claim. |
| Empty intensifiers ("truly", "really", "very") | Padding | Delete. If the verb needs an intensifier, change the verb. |
| Future-tense filler ("This will help to facilitate...") | AI passive | Active voice + present tense. "This cuts X." |
| Listing what the doc will cover before covering it | Padding | Delete the preamble; start the work. |
| "It's not X, it's Y" used more than once in the same doc | Overused construction | Keep at most one per document. |

---

## 9. Conflict resolution

Where Cirrius brand-config (formal client docs) and [USER_NAME]'s personal voice (briefs, emails) diverge:

- **Em-dash usage**: brand-config bans them; [USER_NAME] uses them in Briefs. `CLIENT-DOC` → no em-dash. `INTERNAL`/`CLIENT-EMAIL` → em-dash allowed within rule §4.
- **Formality**: brand-config says "medium-formal"; Briefs lean direct/blunt. `CLIENT-DOC` keeps medium-formal. `INTERNAL` keeps blunt.
- **Markdown emphasis**: brand-config doesn't use Markdown (HTML doc). Briefs/COPs use `**bold**` and `*italic*` freely. Tag-appropriate.

---

## 10. What this skill never does

- Never changes meaning. Voice-edit is rewriting, not editing the argument.
- Never strips citations, links, file paths, ticket IDs, or numeric values.
- Never alters code blocks, JSON, YAML, SOQL, Apex, or Flow XML.
- Never changes signatures or sign-offs without offering the change first.
- Never adds new claims or facts the source text didn't have.
