# Drive & Docs Reference (gws CLI)

## Drive Commands

| Command | Purpose |
|---------|---------|
| `gws drive files list --query "name contains 'keyword'"` | Search Drive |
| `gws drive files get --file-id <id>` | File metadata |
| `gws drive files download --file-id <id>` | Download file content |

## Docs / Sheets

`gws` operates on Drive files; for Docs/Sheets content, download the file and read locally, or use the raw API pass-through:
```bash
gws api get --path "/drive/v3/files/<id>/export?mimeType=text/plain"
```

## Policy

Drive is read-only by default. File sharing or permission changes require explicit [USER_NAME] approval.
