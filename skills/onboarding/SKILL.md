---
name: onboarding
description: |
  Agent-guided onboarding flow for new Cirrius consultants. Walks [USER_NAME] through personalization, vault setup, and integration configuration in a conversational step-by-step flow.
  Use when: (1) [USER_NAME] says "onboard me", "walk me through setup", "set up my environment",
  (2) A new Cirrius consultant is configuring their agent for the first time,
  (3) [USER_NAME] says "configure integrations", "give me a tour", "show me around".
triggers: ["/onboarding", "walk me through setup", "set up my environment", "configure integrations", "onboard me", "show me around", "give me a tour", "walk me through the daily workflow"]
inputs: []
outputs: ["<vault>/.claude/cirrius-config.json"]
---

# /onboarding — Cirrius Agent Onboarding

Guide a new or returning consultant through complete Cirrius Ops Agent setup. Detects existing configuration and skips already-configured steps unless the user wants to reconfigure.

## Execution

### 0. Detect Existing Configuration

Check for existing setup state:
- Read `<vault>/.claude/cirrius-config.json` — if present, greet user by name and offer to reconfigure or skip to integrations
- Check `<vault>/.claude/settings.local.json` — note which integrations are already configured
- If no vault is detected, start from Step 1

If the trigger phrase was `"show me around"`, `"give me a tour"`, or `"walk me through the daily workflow"` AND existing config is found:
> "Hey [USER_NAME]! Your vault is already set up. Want me to jump straight to the daily workflow demo? I can show you daily notes, task capture, and meeting notes — about 5 minutes."

If yes → skip to Step 4b.
If no → present the normal returning-user menu below.

If existing config found:
> "Welcome back, [USER_NAME]! I see you already have a Cirrius config. Would you like to:
> 1. **Add new integrations** (skip to Step 3)
> 2. **Re-verify all integrations** (run verification pass)
> 3. **Start fresh** (reconfigure everything)"

### 1. Personalization

Prompt for identity values:

| Prompt | Config Key | Default |
|--------|-----------|---------|
| "What's your first name?" | `user.name` | — |
| "Full name?" | `user.full_name` | — |
| "Cirrius email?" | `user.email` | — |
| "What name would you like for your AI agent?" | `agent.name` | — (required) |
| "Your role at Cirrius?" | `user.cirrius_role` | Senior Consultant |
| "Role tag (lowercase, for Obsidian tags)?" | `user.cirrius_role_tag` | Derive from role |
| "Slack user ID? (right-click your name in Slack → Copy member ID)" | `user.slack_user_id` | Skip if unknown |

Agent name has no default — personalizing it makes the agent feel like a true coworker rather than a generic system.

Write values to `<vault>/.claude/cirrius-config.json`. If config already exists, merge — don't overwrite fields the user doesn't change.

### 2. Vault Setup

Propose vault path:
> "I'll set up your Obsidian vault at `~/CirriusVault/`. Is that okay, or would you like a different path?"

**NEVER suggest `~/Documents/`** — macOS TCC permissions and iCloud sync cause real problems.

Based on the user's response, invoke `cirrius-vault-init`:
- **New vault**: `cirrius-vault-init <vault-path>` (the script handles template seeding)
- **Existing Cirrius vault**: `cirrius-vault-init --update <vault-path>`
- **Existing personal vault**: Warn about conflicts, suggest separate path

After vault init, remind user to open Obsidian and add the vault.

**Then walk them through enabling required community plugins.** Several core skills (daily notes, task surfacing, HTML deliverables, diagrams) depend on these — without them, generated content renders as raw text. Tell the user:

> "Once your vault is open in Obsidian, go to **Settings → Community plugins**. If they're restricted, click **Turn on community plugins**. Then click **Browse** and install these three:
>
> - **Tasks** by Clare Macrae — renders task checkboxes with due dates (required for daily notes and Inbox Tasks)
> - **HTML Reader** by Nuthrash — opens `.html` deliverables natively in the vault (meeting insights, weekly status reports, pre-reads)
> - **Excalidraw** by Zsolt Viczian — renders `.excalidraw` diagram files
>
> After installing each, toggle it to **Enabled** under Community plugins. Tell me when all three are enabled."

Wait for the user to confirm before proceeding.

### 3. Integration Setup

Walk through each integration one at a time. For each:
1. Explain what it does (one sentence)
2. Provide the token/credential page link
3. **Default — in-editor entry:** Tell the user:
   > "Open `~/.cirrius-ops-agent/.env` in your editor and replace `KEY_NAME=placeholder` with your real value. Tell me when done — I'll verify the format without echoing it."
4. After user says done, verify without echoing:
   ```bash
   python3 -c "
   import re, pathlib
   try:
       env = pathlib.Path('~/.cirrius-ops-agent/.env').expanduser().read_text()
       m = re.search(r'^KEY_NAME=(.+)\$', env, re.MULTILINE)
       print('set' if m and m.group(1) not in ('', 'placeholder', 'your_value') else 'missing')
   except Exception:
       print('missing')
   "
   ```
   Report "KEY_NAME is set (value looks valid)" or "KEY_NAME still appears to be a placeholder — please check the file."
   Substitute `KEY_NAME` with the actual variable for each integration (e.g., `CLICKUP_API_TOKEN`, `HARVEST_API_TOKEN`). Check `.env.example` for the exact placeholder string for each key and include it in the not-in list.
5. **Fallback — chat paste (user must opt in):** If the user prefers to paste inline, accept it and write it to `.env`. First warn:
   > "I can accept the value here if you'd prefer — note that it will live in this session's transcript."
6. The user can say "skip" to defer any integration

**Integration checklist:**

#### 3a. ClickUp
- **Purpose**: Task management, time tracking, docs
- **Token page**: app.clickup.com → avatar (bottom-left) → Settings → Apps → API Token
- **Config location**: Root `.env` (`CLICKUP_API_TOKEN`)
- **MCP setup**: `claude mcp add clickup -- npx -y mcp-remote https://mcp.clickup.com/mcp`

#### 3b. Google Workspace (Gmail, Calendar, Drive, Docs, Sheets)
- **Purpose**: Email, calendar sync, document management
- **Setup**: Follow OAuth flow via `claude mcp add google-workspace`
- **Config location**: `.claude/settings.local.json` MCP entry

#### 3c. Harvest
- **Purpose**: Time tracking and budget monitoring for pre-reads and status reports
- **Token page**: id.getharvest.com/developers
- **Config location**: 1Password — "Cirrius Agent Services" vault, item: "Harvest", fields: `api_token` + `account_id`
- **Setup steps**:
  1. Install `op` CLI if not present: `brew install 1password-cli` (macOS) / `winget install AgileBits.1Password.CLI` (Windows)
  2. Enable desktop app integration: 1Password → Settings → Developer → Enable desktop app integration
  3. Create vault item: 1Password → "Cirrius Agent Services" vault → New Item → API Credential → Name: "Harvest", add fields: `api_token` (value: token from Harvest), `account_id`
  4. Verify: `op read "op://Cirrius Agent Services/Harvest/api_token"` — should print your token
- **Legacy fallback**: If `op` is not installed, scripts fall back to `HARVEST_API_TOKEN` / `HARVEST_ACCOUNT_ID` environment variables

#### 3d. Salesforce
- **Purpose**: CRM data access for consulting engagements
- **Setup**: OAuth web flow via `sf` CLI
- **Steps**:
  1. Install `sf` CLI if not present: `brew install salesforce/cli/sf` (macOS) / `npm i -g @salesforce/cli` (Windows)
  2. Authenticate: `sf org login web --alias cirrius-prod --set-default`
     - Your browser will open to Salesforce. Log in, approve access, then return.
  3. Verify: `sf org list` — should show `cirrius-prod` as default
- **Multi-org**: For sandbox/UAT, add `sf org login web --alias cirrius-sandbox`; pass `--target-org cirrius-sandbox` to skill commands
- **Note**: Only needed if your engagements involve Salesforce

#### 3e. Lucidchart
- **Purpose**: Diagram creation from transcripts and notes
- **Setup**: Follow MCP setup at setup/mcp-setup.md
- **Note**: Optional — skip if not using Lucid

#### 3f. Slack Plugin (search, send, post content)

> "Would you like to set up Slack access for your agent? This lets [AGENT_NAME] search Slack messages for context, send updates to channels or threads, and post agent-generated content like weekly status reports. Takes about 2 minutes."

**If yes:**
- Install the Slack by Salesforce plugin:
  - **Via Claude Desktop (recommended):** Claude Desktop → Customize → Plugins → search "Slack by Salesforce" → Install
  - **Via CLI (experimental — identifier unverified):**
    ```bash
    claude plugin install slack-by-salesforce   # verify exact ID at claude.com/plugins/slack first
    ```
- Tell the user: *"Your browser will open to approve Slack permissions. Approve for your Cirrius Slack workspace, then tell me when you're done."*
- After user confirms: run `claude plugin list` to verify "Slack by Salesforce" appears in the output
- Offer smoke test: *"Try asking me 'any recent messages in #general?' to verify it works."*

**If no / defer:**
- Note the user can add it later: *"You can follow `setup/SETUP.md#slack-plugin-integration` when you're ready, or run `/onboarding` and choose 'Add new integrations'."*

#### 3g. GitHub CLI (authentication)
- **Purpose**: PR submission, branch management, and repo workflow for cirrius-ops-agent contributors
- **Verify install**: `gh --version` — should succeed (installed by bootstrap installer)
- **Auth**: Run `gh auth login`
  > "Let's authenticate `gh` with your GitHub account. I'll run `gh auth login` — your browser will open. Approve access, then come back and let me know when it's done."
- **Verify**: `gh auth status` — should show "Logged in to github.com"
- **Smoke test**: `gh repo list CirriusSolutions --limit 5` — should return visible org repos
- **Config location**: No config file — `gh` stores credentials in the system keychain
- **If auth fails**: Run `gh auth status` to check state. If not logged in, retry `gh auth login --hostname github.com`. If smoke test returns 0 repos, check org membership at github.com/orgs/CirriusSolutions/people — the user may need an invite.
  > "No problem — let's check the state. Run `gh auth status`. If it shows you're not logged in, we'll retry the login flow. If it shows you're logged in but the org repo list is empty, you may need to accept a CirriusSolutions org invite."

#### 3h. GitHub Integration connector (optional)
- **Purpose**: Attach repo files to Claude Chat, sync repos into Claude Projects, browse repos in remote Claude Code — does NOT add local agent tools (that's `gh`); cloud surfaces only.
- **How to enable**: Claude Desktop → Customize → Connectors → Web → GitHub Integration → Connect → complete browser OAuth
  > "Want to also enable the GitHub Integration in Claude Desktop? It lets you attach files from your repos when chatting, and syncs repos into Projects for codebase context — takes about 30 seconds. Skip if you don't use Claude Chat or Projects with GitHub repos."
- **Skip condition**: If user says no or is unsure, defer — this is purely additive

### 4. Scheduled Jobs & Mobile Access

Scheduled jobs (daily note, weekly status reports, etc.) run via **Claude Routines** in the Claude Desktop app. Mobile/off-laptop access uses Claude Code's `/remote-control`. A routine-setup training doc with recommended prompts is forthcoming.

### 4b. First-Use Tour (Optional)

> "[USER_NAME], you're all set up. Want me to show you around? I can walk you through creating today's daily note, capturing a quick task, and logging a meeting note — about 5 minutes. Or we can skip this and dive straight in."

**If yes — run three mini-demos in sequence:**

1. **Daily note** — Invoke `/daily-note`. Let it run to completion. After it finishes:
   > "That's your daily note for today. It'll appear at `50_Log/Daily Notes/` and can be regenerated anytime with `/daily-note`."

2. **Task capture** — Invoke the capture-to-inbox skill with this input:
   `Quick note: test my Cirrius agent setup`
   After it's captured:
   > "That's how fast task capture works. Anything you say with 'quick note', 'capture this', or 'remind me to...' goes straight to your inbox."

3. **Meeting note stub** — Create a meeting note for an example meeting using the obsidian-meeting-note skill:
   - Title: "Agent Demo Meeting"
   - Date: today
   - Attendees: [USER_NAME]
   - Purpose: "Explore Cirrius agent capabilities"
   After the note is created:
   > "That's your first meeting note. Use 'create meeting note' or 'log a meeting' any time — or feed it a transcript and I'll extract the key points and action items."

After all three demos:
> "Tour done. Your vault has real content now — a daily note, a task in your inbox, and a meeting note. Proceeding to verification."

Log per [session-logging convention](./../_conventions/session-logging.md).

```
[YYYY-MM-DD HH:MM] ACTION ([AGENT_NAME]) Completed first-use tour | daily note + task + meeting note created
```

**If no / defer:**
> "No problem. You can ask me 'walk me through the daily workflow' whenever you're ready, and I'll run the same demo."

Proceed to Step 5.

### 5. Verification Pass

First, verify the Cirrius CLI tools are on PATH:

```bash
cirrius-doctor
```

- If it runs and shows green/yellow/red output → PATH is set up correctly
- If `command not found` → the symlink step may not have run or completed. Run manually:
  ```bash
  ln -sf ~/.cirrius-ops-agent/plugin/bin/cirrius-doctor ~/.local/bin/cirrius-doctor
  # (or /usr/local/bin/cirrius-doctor if /usr/local/bin is writable and preferred)
  ```

Then for each configured integration, run a test call and report status:

| Integration | Live-State Check | Expected |
|-------------|-----------------|----------|
| ClickUp | `grep -E "^CLICKUP_API_TOKEN=.+" ~/.cirrius-ops-agent/.env` | Non-empty, non-placeholder value |
| Google Workspace | `claude mcp list 2>/dev/null \| grep -i google \| head -50` | Entry present in MCP list |
| Harvest | `op read "op://Cirrius Agent Services/Harvest/api_token" 2>/dev/null && echo "ok"` | Prints "ok" (exit 0) |
| Salesforce | `sf org list --json 2>/dev/null \| python3 -c "import sys,json; d=json.load(sys.stdin); print('ok' if d.get('result',{}).get('nonScratchOrgs') or d.get('result',{}).get('scratchOrgs') else 'none')" 2>/dev/null \|\| echo "error"` | `ok` (at least one org authenticated) |
| Slack Plugin | `claude plugin list 2>/dev/null \| grep -i slack` | "Slack by Salesforce" in output |
| Lucidchart | `claude mcp list 2>/dev/null \| grep -i lucid \| head -50` | Entry present |
| GitHub CLI | `gh auth status 2>&1` | Shows "Logged in to github.com" |

**Report format:**
- If the check passes: `[configured]`
- If the check finds a placeholder or empty value: `[placeholder — edit ~/.cirrius-ops-agent/.env]`
- If the integration was skipped: `[skipped]`

Only run checks for integrations the user attempted during Step 3. If a check finds a placeholder value, do NOT re-run the integration step automatically — report the state and ask if the user wants to fix it now. These commands may take a few seconds if MCP servers are remote.

### 6. Completion

> "You're all set, [USER_NAME]! [AGENT_NAME] is ready to work. Here are some things to try:
> - `cirrius-doctor` — Run a health check anytime to verify your setup
> - `/prime` — Load your vault context (do this at the start of each session)
> - `/daily-note` — Generate today's daily note
> - `/cop-manager` — Manage your COPs
> - Recurring jobs (daily note, weekly review, etc.) run via Claude Routines in Claude Desktop — a routine-setup training doc is forthcoming
> - `/memory-curate` (or `/dream`) — Monthly Memory Bank audit: remove stale entries, detect mis-homed context, roll up themes
> - Ask me anything about your projects, tasks, or schedule.
>
> Need help later? Three prompts I always understand:
> - **"What can you do?"** — I'll list my skills and how to invoke them
> - **"Teach me [skill or concept]"** — I'll explain it with a concrete example from your vault
> - **"Walk me through [workflow]"** — I'll demo it step by step"

## Guardrails

- NEVER suggest `~/Documents/` for vault path
- NEVER echo credential values back into the chat — verify via exit code or format check only
- If an integration fails verification, suggest troubleshooting but don't block the rest
- Detect and skip already-configured integrations unless user wants to reconfigure
- Keep the conversational flow natural — don't dump all steps at once
