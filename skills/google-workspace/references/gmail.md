# Gmail Reference (gws CLI)

## Helper Commands

| Command | Purpose |
|---------|---------|
| `gws gmail +triage` | Inbox triage (unread, prioritized) |
| `gws gmail +send --to ... --subject ... --body ...` | Compose and send |
| `gws gmail +reply --message-id ... --body ...` | Reply to message |

## Raw Commands

| Command | Purpose |
|---------|---------|
| `gws gmail messages list --query "is:unread"` | List messages matching query |
| `gws gmail messages get --id <id>` | Read a specific message |
| `gws gmail labels list` | List all labels |
| `gws gmail labels modify --message-id <id> --remove INBOX` | Archive message |

## Search Query Syntax (Gmail operators)

| Operator | Example | Meaning |
|----------|---------|---------|
| `is:unread` | `is:unread newer_than:1d` | Unread in last day |
| `from:` | `from:boss@company.com` | From specific sender |
| `subject:` | `subject:invoice` | Subject contains |
| `has:attachment` | `has:attachment newer_than:7d` | Has attachment |
| `to:` | `to:me` | Sent to you |
| `newer_than:` | `newer_than:2d` | Within last N days |
| `older_than:` | `older_than:1y` | Older than N years |
| `label:` | `label:important` | Has specific label |
| `in:` | `in:sent` | In specific mailbox |
| `is:starred` | `is:starred` | Starred messages |

## Write-Op Policy

Always use `--dry-run` first. Show output to [USER_NAME]. Wait for confirmation. Then re-run without `--dry-run`.
