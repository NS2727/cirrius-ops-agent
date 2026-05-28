---
name: feature-submission
description: >
  Submit feature proposals, skill ideas, improvements, and bug fixes to the Cirrius Ops Agent
  GitHub repo (CirriusSolutions/cirrius-ops-agent). Guides the user through the contribution
  process aligned with CONTRIBUTING.md — formats submissions as GitHub Issues or prepares
  Pull Requests with proper branching, placeholders, and quality checks.

  Use when: (1) User says "submit a feature", "propose a skill", "I have an idea for the agent",
  (2) User wants to report a bug or suggest an improvement to the shared system,
  (3) User says "contribute", "submit to the repo", "open an issue", "create a PR",
  (4) User has built something in their vault and wants to share it with the team,
  (5) User says "feature submission", "skill proposal", "improvement request".

  Triggers: "submit feature", "propose skill", "new skill idea", "contribute to repo",
  "open issue", "feature request", "bug report", "improvement", "submit to cirrius ops agent",
  "share this skill", "contribute this"
---

# Feature Submission Skill

Submit contributions to the Cirrius Ops Agent system (CirriusSolutions/cirrius-ops-agent) following the established contribution workflow.

## Prerequisites

- `gh` CLI authenticated (`gh auth status`)
- Access to the CirriusSolutions/cirrius-ops-agent repo

## Workflow

### Phase 1 — Determine Submission Type

Ask the user what they want to submit:

| Type | GitHub Template | When to Use |
|------|----------------|-------------|
| **New Skill Proposal** | `skill-proposal` | New agent capability that doesn't exist yet |
| **Improvement / Bug Fix** | `improvement` | Fix or enhance something that already exists |
| **Ready-to-Go PR** | Pull Request | User has a working, tested prototype in their vault |

If unclear, ask: "Is this a new idea, an improvement to something existing, or do you have a working prototype ready to contribute?"

### Phase 2 — Gather Details

Based on submission type, collect the required information conversationally. Don't dump all questions at once — ask 2-3 at a time.

#### For New Skill Proposals:

1. **What should this skill do?** — Plain English description, what problem it solves
2. **Example trigger phrases** — What would a user say to activate it? (1-3 examples)
3. **Expected behavior** — Step-by-step what happens when triggered
4. **Who benefits?** — Everyone at Cirrius, specific role, or specific team?
5. **Prototype status** — Working version in vault? Partially built? Just an idea?

#### For Improvements / Bug Fixes:

1. **Type** — Bug fix, improvement, or documentation?
2. **What's the issue?** — Specific description of current behavior or gap
3. **Steps to reproduce** (bugs only) — How to trigger the problem
4. **Desired behavior** — What should happen instead?
5. **Affected files** — Which part of the system? (skills, commands, vault templates, setup, scheduler, etc.)

#### For Pull Requests (prototype ready):

1. **What does it do?** — 1-3 sentence summary
2. **Type of change** — New skill/command, improvement, bug fix, docs, vault template, other
3. **Files changed** — List the files the user modified or created
4. Run the **Quality Checklist** (see Phase 3)
5. **How to test** — Steps a reviewer would follow to verify it works

### Phase 3 — Quality Check (PRs only)

Before submitting a PR, walk through the quality checklist with the user:

- [ ] **No personal references** — No hardcoded names, emails, paths, or workspace-specific values
- [ ] **Uses placeholders** — `[AGENT_NAME]`, `[USER_NAME]`, `[CIRRIUS_EMAIL]`, etc. where needed
- [ ] **Tested in vault** — Used in their own vault and it works
- [ ] **Works for others** — A teammate who didn't build it could use it successfully
- [ ] **Follows conventions** — Matches existing skill/command patterns
- [ ] **No secrets** — No API keys, tokens, `.env` values, or credentials
- [ ] **Focused scope** — One feature or fix per PR

If any items fail, help the user fix them before submitting. Offer to scan their files for personal references or hardcoded values.

### Phase 4 — Submit

#### GitHub Issue (proposals and improvements):

Format the collected details into the appropriate template and submit via `gh`:

```bash
# Skill proposal
gh issue create \
  --repo CirriusSolutions/cirrius-ops-agent \
  --title "[Skill] <skill-name>" \
  --label "skill-proposal" \
  --body "<formatted body matching skill-proposal template>"

# Improvement / Bug fix
gh issue create \
  --repo CirriusSolutions/cirrius-ops-agent \
  --title "<descriptive title>" \
  --label "improvement" \
  --body "<formatted body matching improvement template>"
```

Use a HEREDOC for the body to preserve formatting:
```bash
gh issue create --repo CirriusSolutions/cirrius-ops-agent --title "[Skill] skill-name" --label "skill-proposal" --body "$(cat <<'EOF'
## What should this skill do?
...
EOF
)"
```

**After submission:** Share the issue URL with the user. Remind them that issues are triaged within 1 week.

#### Pull Request (ready prototypes):

Guide the user through the Git workflow:

1. **Ensure repo is cloned** — `~/GitHub/cirrius-ops-agent` or wherever they keep it
2. **Create feature branch from main:**
   ```bash
   cd <repo-path>
   git checkout main && git pull origin main
   git checkout -b feature/<descriptive-name>
   ```
3. **Copy files from vault to repo** — Help identify which files to copy and where they go in the repo structure. Remind user to genericize (replace personal values with placeholders).
4. **Stage, commit, push:**
   ```bash
   git add <specific-files>
   git commit -m "Add <skill-name> skill for <what it does>"
   git push origin feature/<descriptive-name>
   ```
5. **Create PR to main:**
   ```bash
   gh pr create \
     --repo CirriusSolutions/cirrius-ops-agent \
     --base main \
     --title "<concise title>" \
     --body "$(cat <<'EOF'
   ## What does this PR do?
   <summary>

   ## Type of change
   - [x] <type>

   ## Quality Checklist
   - [x] No personal references
   - [x] Uses placeholders
   - [x] Tested in my vault
   - [x] Works for others
   - [x] Follows conventions
   - [x] No secrets
   - [x] Focused scope

   ## How to test
   1. <step>
   2. <step>
   EOF
   )"
   ```

**After submission:** Share the PR URL. Remind them PRs are reviewed within 1 week.

### Phase 5 — Log

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION (Agent) Submitted <issue|PR> to cirrius-ops-agent: <title> | <URL>
```

## Repo Structure Reference

Where contributions go in the repo:

| Type | Location |
|------|----------|
| New skill | `.claude/skills/<skill-name>/SKILL.md` |
| New command | `.claude/commands/<command-name>.md` |
| Vault template | `plugin/vault-template/` |
| Setup improvements | `setup/` |

## Guardrails

- **Never commit directly to main or dev** — Always use feature branches and PRs
- **Never include secrets** — Scan for API keys, tokens, .env values before submitting
- **Never include personal data** — Scan for hardcoded names, emails, paths
- **Always use placeholders** — `[AGENT_NAME]`, `[USER_NAME]`, `[CIRRIUS_EMAIL]`, `[CIRRIUS_ROLE]`
- **Confirm before submitting** — Show the user the formatted issue/PR body and get approval before creating it
- **One submission per PR** — Keep PRs focused; split unrelated changes into separate PRs
