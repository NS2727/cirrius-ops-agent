# Calendar Reference (gws CLI)

## Helper Commands

| Command | Purpose |
|---------|---------|
| `gws calendar +agenda --calendar primary` | Today and upcoming events (primary calendar only) |
| `gws calendar +insert --summary ... --start ... --end ... --timezone ...` | Create event |

## Raw Commands

| Command | Purpose |
|---------|---------|
| `gws calendar events list --calendar-id primary` | List events |
| `gws calendar events get --calendar-id primary --event-id <id>` | Event details |
| `gws calendar freebusy query --time-min ... --time-max ...` | Free/busy check |

## Timezone

Always specify `--timezone America/Chicago` (Central) unless [USER_NAME] specifies otherwise.

## Write-Op Policy

Always `--dry-run` first, show to [USER_NAME], confirm before creating.
