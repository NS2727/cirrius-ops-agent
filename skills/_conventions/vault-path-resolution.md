# Vault Path Resolution

Standard protocol for detecting the Obsidian vault root directory. Used by skills that need to read or write vault files (notes, COPs, engagement configs).

---

## Resolution Steps

### Step 1: Check CWD for Vault Directory Markers

Look for standard vault directories in the current working directory. Directory names vary by `vault.para_naming` in `.claude/cirrius-config.json` — space-separated (`"spaces"`, default) or underscored (`"underscores"`):

| `para_naming: "spaces"` (default) | `para_naming: "underscores"` |
|------------------------------------|------------------------------|
| `00 INBOX/` | `00_INBOX/` |
| `10 Command Center/` | `10_Command Center/` |
| `20 Projects/` | `20_Projects/` |
| `30 Areas/` | `30_Areas/` |
| `40 Resources/` | `40_Resources/` |
| `50 Log/` | `50_Log/` |
| `70 Archive/` | `70_Archive/` |

Check for **either** naming variant. If **any** of these directories exist in CWD, the vault root is CWD. Once vault root is found and `$VAULT` is set, read `.claude/cirrius-config.json` to confirm the naming convention.

### Path Tokens

After setting `$VAULT`, use `[PATHS.*]` tokens from the lexicon for all path references in skill execution — never hardcode folder names. Available tokens: `[PATHS.INBOX]`, `[PATHS.COMMAND_CENTER]`, `[PATHS.PROJECTS]`, `[PATHS.AREAS]`, `[PATHS.RESOURCES]`, `[PATHS.LOG]`, `[PATHS.TEMPLATES]`, `[PATHS.ARCHIVE]`.

### Step 2: Read `.vault-path` File

If CWD is not the vault, read the `.vault-path` file in the repository root. This file contains the absolute path to the vault root (one line, no trailing newline).

### Step 3: Error if Unresolved

If neither method resolves a vault root, stop execution with a clear error:

```
ERROR: Cannot resolve vault path. Either run from within the vault directory
or create a .vault-path file in the repo root containing the absolute vault path.
```

### Step 4: Set `$VAULT`

Store the resolved path in `$VAULT` for use in all subsequent file operations.

---

## Skills Using This Convention

| Skill | Context |
|-------|---------|
| meeting-setup | Resolves vault to find engagement configs and create meeting notes |
| obsidian-read-vault | Reads vault structure, areas, and projects |
| skill-creator | Loads reference files and vault templates |
| interaction-mapper | Reads vault people notes and writes interaction maps |
| vault-hygiene | Resolves vault to scan all .md files and write hygiene report |

---

## Skill Integration

Reference this convention in your SKILL.md instead of inlining the resolution steps:

```markdown
Resolve vault root per [vault-path-resolution convention](./../_conventions/vault-path-resolution.md). Set `$VAULT`.
```
