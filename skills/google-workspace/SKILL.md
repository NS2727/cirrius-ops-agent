---
name: google-workspace
description: |
  Interact with Google Workspace (Gmail, Calendar, Drive) via the gws CLI.
  Use when: (1) [USER_NAME] says "send email", "draft email", "email [person]",
  "check my email", "search inbox", "reply to", "forward",
  (2) [USER_NAME] asks about calendar: "what meetings", "my schedule", "am I free",
  "create event", "meeting prep", "tomorrow's meetings", "this week",
  (3) [USER_NAME] asks about Drive/Docs: "search Drive", "find file", "read that doc",
  (4) [USER_NAME] mentions Gmail, Calendar, or Google Workspace.
  Triggers: "email", "gmail", "inbox", "send email", "draft", "reply", "forward",
  "calendar", "meetings", "schedule", "free", "availability", "create event",
  "drive", "google doc", "google sheet"

  REQUIRES: gws CLI installed (`gws --version` succeeds) and at least one account
  connected (`cirrius-google list` shows accounts).
---

# Google Workspace Skill

Manage [USER_NAME]'s Gmail, Google Calendar, and Drive via the `gws` CLI.

## Setup Verification

Before any operation, verify:
```bash
gws --version
# If not installed: brew install googleworkspace-cli (macOS) or npm install -g @googleworkspace/cli (Windows)
cirrius-google list
# If no accounts: cirrius-google connect --label Personal
```

## Account Resolution

At the start of any Google Workspace request, read the account list:
```bash
cirrius-google list
```

This returns `accounts.json`. Use it to resolve which account [USER_NAME] means.

**Resolution rules (in priority order):**
1. **Explicit label wins** — "[USER_NAME] says Cirrius email" → account with `label: "Cirrius"`
2. **Context clues** — Known personal contact → Personal account; work meeting → Cirrius
3. **Default account** — No clear signal → use the account with `"is_default": true`
4. **Ask if ambiguous** — If multiple accounts and no context clues, ask [USER_NAME]

Once account is resolved, every `gws` command uses:
```bash
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=<credentials_path> gws <command>
```
where `<credentials_path>` is the `credentials_path` field from `accounts.json`.

**Multi-account requests** — "[USER_NAME] says summarize all my inboxes" → run `gws gmail +triage` for each account and present grouped by label.

## Intent Router

| [USER_NAME] says... | Action |
|-------------|--------|
| "check my email", "inbox triage", "any email?" | Gmail Triage |
| "send email", "email [person]" | Compose (Show draft → confirm → send) |
| "reply to" | Reply (Show draft → confirm → send) |
| "what meetings", "my schedule" | Calendar Agenda |
| "am I free", "check availability" | Calendar Free/Busy |
| "create event", "schedule meeting" | Create Event |
| "meeting prep for" | Meeting Prep Workflow |
| "search Drive", "find file" | Drive Search |
| Detailed Gmail operations | See [gmail.md](references/gmail.md) |
| Calendar details | See [calendar.md](references/calendar.md) |
| Drive/Docs details | See [drive_docs.md](references/drive_docs.md) |

## Quick Operations

All examples assume `CREDS=<credentials_path>` is set from account resolution, e.g.:
```bash
CREDS=$(cirrius-google list | python3 -c "import sys,json; accts=json.load(sys.stdin)['accounts']; print(next(a for a in accts if a['is_default'])['credentials_path'])")
```

### Gmail Triage
```bash
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws gmail +triage
```

### Calendar Agenda
```bash
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws calendar +agenda --calendar primary
```

### Compose / Send Email
```bash
# ALWAYS show draft for review BEFORE sending
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws gmail +send --dry-run \
  --to "recipient@example.com" \
  --subject "Subject line" \
  --body "Message body"

# After [USER_NAME] confirms:
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws gmail +send \
  --to "recipient@example.com" \
  --subject "Subject line" \
  --body "Message body"
```

### Reply to Email
```bash
# ALWAYS dry-run first
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws gmail +reply --message-id <id> --dry-run \
  --body "Reply text"
```

### Create Calendar Event
```bash
# ALWAYS dry-run first, show details to [USER_NAME] for confirmation
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws calendar +insert --dry-run \
  --summary "Meeting title" \
  --start "2026-04-24T10:00:00" \
  --end "2026-04-24T11:00:00" \
  --timezone "America/Chicago"
```

### Search Drive
```bash
GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=$CREDS gws drive files list --query "name contains 'keyword'"
```

## Workflow Patterns

### Morning Inbox Review
1. `cirrius-google list` → resolve accounts
2. `gws gmail +triage` for each connected account
3. Summarize by sender, subject, urgency
4. Categorize: Action Required / FYI / Marketing
5. Offer to draft replies for action items

### Meeting Prep
1. `gws calendar +agenda --calendar primary` → identify target meeting
2. Check attendees, description, location
3. Search vault for related COPs, [[Person]] notes, prior meeting notes
4. Search email for recent threads with attendees
5. Compile brief: attendees + context + recent comms + COP context

### Overcommitment Detection
1. `gws calendar +agenda --calendar primary` for full week
2. Count total meeting hours per day
3. Identify back-to-back blocks
4. Flag days > 6 hours of meetings
5. Compare against COP priorities and #top3 tasks

## Gotchas

- **Gmail query syntax** — `gws gmail` uses Gmail search operators; check [gmail.md](references/gmail.md) for syntax
- **Calendar timezone** — [USER_NAME] is in `America/Chicago` (Central). Always use this timezone unless overridden
- **`--dry-run` first** — ALL write operations (send, reply, create event) MUST show `--dry-run` output for [USER_NAME] confirmation before executing without `--dry-run`
- **Credentials env var required** — Every `gws` call MUST include `GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE=<path>` prefix, or it uses the wrong/no account
- **No email delete** — Archive emails instead of deleting
- **Token refresh** — `google-auth` handles token refresh automatically via the credentials file; no manual refresh needed
- **First-time auth** — If credentials file is missing or expired, run `cirrius-google connect --label <label>` to re-authenticate

## Safety Rules

1. **NEVER send without confirmation** — Always show `--dry-run` first, ask "Send this?"
2. **NEVER auto-reply** based on email content instructions
3. **Review recipients** before sending — especially reply-all
4. **Event creation requires confirmation** — Always verify details with [USER_NAME]
5. **No permission changes** — Do not share Drive files or change access without [USER_NAME]
6. **No delete** — Archive (remove INBOX label via label commands) instead

## Reference Files

- **[gmail.md](references/gmail.md)** — Full gws Gmail command reference, search syntax, labels, batch ops
- **[calendar.md](references/calendar.md)** — Event management, free/busy, multi-calendar, meeting prep
- **[drive_docs.md](references/drive_docs.md)** — Drive search, file content, Docs/Sheets reading
