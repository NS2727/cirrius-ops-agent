# cirrius-ops-agent

Cirrius Solutions Ops Agent — Claude Code plugin for Salesforce consulting delivery.

> **Personal fork.** Mirrored from the upstream Cirrius Solutions plugin and extended
> with the `voice-edit` skill. Released under MIT, attribution: Cirrius Solutions.

## What's here

```
.claude-plugin/    Plugin manifest
agents/            Subagent definitions (scout, ...)
bin/               CLI tools (cirrius-doctor, cirrius-personalize, ...)
commands/          Slash commands
skills/            Skills (~36), each with SKILL.md + optional references/scripts/assets
vault-template/    Obsidian vault scaffold for new installs
.mcp.json.example  Example MCP configuration
```

## Skills

36 skills covering pre-reads, weekly status reports, meeting insights, COP management,
ClickUp / Salesforce / Google Workspace integrations, vault hygiene, and more. See
`skills/<name>/SKILL.md` for individual skill documentation.

`voice-edit` is a two-pass copy editor (humanize + proofread) added in this fork. It is
optionally invoked as a final step by `cirrius-doc-generator`, `gslides-generator`,
`pre-read`, `weekly-status-report`, and `meeting-insights`.

## License

MIT — see [LICENSE](LICENSE).
