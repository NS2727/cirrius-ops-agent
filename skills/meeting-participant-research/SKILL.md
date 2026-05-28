---
name: meeting-participant-research
description: >
  Produce a 360° pre-meeting brief on a specific person for [USER_NAME].
  Use when: researching a meeting participant before a sales call, partnership
  conversation, executive hire interview, or board prospect meeting. Delegates
  web research to Scout and cross-references findings against [USER_NAME]'s
  professional profile.
triggers: ["research participant", "research [Name]", "background on [Name]", "who is [Name]", "pre-meeting research", "participant research"]
---

# Meeting Participant Research

Produce a 360° pre-meeting brief on a specific person using public sources only.
Cross-references findings against [USER_NAME]'s professional profile to surface
real synergies and a personalized closing angle.

## When NOT to Use

- **Already-known contacts** → invoke `people-note-creator` instead; this skill is for pre-meeting intelligence, not note creation on people [USER_NAME] already knows well.
- **Routine internal team members** → not appropriate for colleagues in the same organization with no external meeting context.

## Inputs

| Input | Required | Default | Notes |
|-------|----------|---------|-------|
| Participant name | Yes | — | Full name preferred; first name + company acceptable |
| Meeting context | Yes | — | Why you're meeting: sales call, partnership, exec hire, board, etc. |
| Tier | No | Standard | Quick / Standard / Deep |
| Engagement slug | No | — | If meeting is for an active engagement; enables COP context (optional v1 enhancement) |

## Depth Tiers

| Tier | Time | Sections |
|------|------|----------|
| Quick | ~15 min | 1–4 |
| Standard | ~30 min | 1–9 |
| Deep | ~60–90 min | 1–11 |

Reserve **Deep** for executive hires, major partnerships, and high-value deals. Not for routine sales prep.

---

## Execution

### Step 1: Parse Inputs

Extract participant name, meeting context, and tier (default Standard) from the invocation.
Derive a slug: `{firstname}-{lastname}` lowercased, hyphens for spaces.

Example: "Sarah Chen, VP of Partnerships at Acme" → slug: `sarah-chen`

### Step 2: Load User Profile

Read `[PATHS.COMMAND_CENTER]/My Professional Profile.md` from the vault.

If the file does not exist or is blank:
- Warn [USER_NAME]: "Your professional profile at `[PATHS.COMMAND_CENTER]/My Professional Profile.md` is empty. Synergies and Closing Angle sections will use generic patterns. Fill in the profile once for personalized briefs going forward."
- Proceed; Sections 8 and 9 degrade gracefully.

### Step 3: Delegate Research to Scout

Run Scout calls in parallel where tier allows. Do NOT use `general-purpose` sub-agents.
Do NOT re-run Scout's searches in primary context after Scout returns.

**Call A — Professional Background (all tiers; covers sections 2–4):**

```
Task(subagent_type="scout", prompt="""
  People research — professional background: {participant_name}

  Vault root: {vault_root}
  User email: [CIRRIUS_EMAIL]

  Research:
  - Professional trajectory: last 10 years of roles, employers, education, transition signals
  - Domain capability: publications, talks, podcasts, patents, GitHub, real expertise vs positioning
  - Voice and worldview: how they communicate publicly, what they advocate, what they push back on, communication style cues

  Sources: LinkedIn, company bio, personal site, Google Scholar, GitHub, podcast appearances, published articles.
  Public sources only. No paid aggregators, no login-gated content.

  Return compressed findings under 400 words. Cite specific URLs for each claim.
  Flag gaps and assumptions clearly.
""")
```

**Call B — Network, Reputation, and Meeting Intel (Standard + Deep tiers; covers sections 5–7):**

```
Task(subagent_type="scout", prompt="""
  People research — network and meeting intel: {participant_name}

  Vault root: {vault_root}
  User email: [CIRRIUS_EMAIL]

  Research:
  - Network and influence: board seats, advisory roles, notable investors/investments, who vouches for them
  - Reputation and sentiment: press coverage tone, Glassdoor/reviews of orgs they led, public statements on their field
  - Meeting-specific intel: recent news about them or their org, announced priorities, what they likely want from this meeting given context: {meeting_context}

  Sources: Crunchbase, press releases, news articles, Twitter/X, conference speaker bios, Glassdoor.
  Public sources only.

  Return compressed findings under 400 words. Cite specific URLs.
  Flag gaps and assumptions clearly.
""")
```

**Call C — Civic / Background (Deep tier only; covers section 10):**

```
Task(subagent_type="scout", prompt="""
  People research — civic and background: {participant_name}

  Vault root: {vault_root}
  User email: [CIRRIUS_EMAIL]

  Research:
  - FEC political contribution records (public at fec.gov)
  - Public advocacy positions, NGO board affiliations, political statements
  - Litigation and criminal records (public court records, press coverage of lawsuits they were party to)

  Sources: FEC.gov, PACER press coverage, public court records. Public sources only.

  Return compressed findings under 200 words. Cite specific public record URLs.
  If no records found, state that explicitly.
  Flag if anything found warrants [USER_NAME]'s attention before the meeting.
""")
```

### Step 4: Synthesize Brief

Using Scout's findings and the loaded user profile, synthesize the one-pager in primary context.
Follow the section structure in `references/output-template.md`.

**Section synthesis notes:**

- **Section 1 (At-a-glance):** One-line headline synthesized from Call A findings. Pull LinkedIn URL from Call A.
- **Sections 2–4:** Drawn directly from Call A findings. Cite Scout's URLs inline.
- **Sections 5–7:** Drawn from Call B findings. Cite Scout's URLs inline. (Standard + Deep only)
- **Section 8 (Synergies):** Cross-reference Call A + Call B findings against [USER_NAME]'s profile. Surface REAL overlaps only — shared employers, schools, causes, mutual connections, technical interests, geographies. If overlap is thin, say so honestly. Do NOT manufacture connections.
- **Section 9 (Closing Angle):** Synthesize from all research + user profile. Identify: probable pain, decision-making style (data / story / social-proof / FOMO), the wedge that fits, suggested opener, likely objections with handling, next-step ask sized to their style. (Standard + Deep only)
- **Section 10 (Civic / Background):** From Call C findings. Present factually; flag anything noteworthy. (Deep only)
- **Section 11 (Sources):** Aggregate all cited URLs from Scout calls. Deduplicate.

### Step 5: Write Artifact

Write the synthesized brief to the vault:

**File:** `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/{YYYY-MM-DD} - participant-research-{slug}.md`

Example: `[PATHS.INBOX resolved]/[AGENT_NAME resolved] Task Outputs/2026-05-20 - participant-research-sarah-chen.md`

Use the output template at `references/output-template.md` as the structure.

### Step 6: Write Receipt

Write receipt per [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md).

**File:** `[PATHS.INBOX]/[AGENT_NAME] Task Outputs/Receipt - Participant Research - {YYYY-MM-DD}.md`

```markdown
---
type: task_output_receipt
skill: meeting-participant-research
date: "YYYY-MM-DD"
artifact_url: "[PATHS.INBOX]/[AGENT_NAME] Task Outputs/{YYYY-MM-DD} - participant-research-{slug}.md"
---

# Receipt: Meeting Participant Research — {YYYY-MM-DD HH:MM}

**Artifact:** [[{YYYY-MM-DD} - participant-research-{slug}]]
**Produced by:** [AGENT_NAME]
**Participant:** {participant_name}
**Meeting context:** {meeting_context}
**Tier:** {tier}

{1-2 sentence summary of key findings and recommended closing angle.}
```

### Step 7: Offer People Note (Optional)

After confirming the brief was written, ask:

> "Want me to create or update a people note for {participant_name} in `40_Resources/People/`? That lets you track this relationship over time."

If yes: invoke `people-note-creator` skill. Do NOT duplicate its logic or write to the People folder directly.

### Step 8: Log to Session Scratch

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Created: [PATHS.INBOX]/[AGENT_NAME] Task Outputs/{YYYY-MM-DD} - participant-research-{slug}.md | {tier} brief for {participant_name}, {meeting_context}
```

---

## Guardrails

- Do NOT use `general-purpose` sub-agents for research — always use Scout.
- Do NOT re-run Scout's searches in primary context after Scout returns.
- Do NOT read user identity from `$USER` or `whoami` — identity comes from `[USER_NAME]` token and the profile file at `[PATHS.COMMAND_CENTER]/My Professional Profile.md`.
- Do NOT write to `40_Resources/People/` directly — delegate to `people-note-creator`.
- If Scout returns gaps, acknowledge them in the brief rather than filling with speculation.

**Ethical constraints:**
- **Public sources only.** No paid people-search aggregators (Spokeo, BeenVerified, etc.), no scraping behind logins.
- **Authentic-synergy bias.** Section 8 surfaces real overlap only. If overlap is thin, say so. The brief is not a manipulation tool.
- **Deep tier is gated.** Section 10 (civic/background) fires only when explicitly requested or when meeting context clearly warrants it (executive hires, partnerships, large deals). Do not run it for routine sales prep.
- **Internal-only output.** This brief is for [USER_NAME]'s preparation only. Do NOT share with the participant or third parties.

## References

- [research-delegation convention](./../_conventions/research-delegation.md) — Scout invocation pattern
- [task-outputs-receipt convention](./../_conventions/task-outputs-receipt.md) — artifact + receipt pattern
- [session-logging convention](./../_conventions/session-logging.md) — session log format
- [personalization convention](./../_conventions/personalization.md) — `[NAME]` token registry
- `references/output-template.md` — canonical one-pager structure
