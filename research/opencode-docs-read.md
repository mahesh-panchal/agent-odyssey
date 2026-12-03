# OpenCode documentation read

Checked 2026-12-03. Pages at https://opencode.ai/docs/ (rules, commands, tui, compaction, mcp-servers, plugins, permissions, tools), read by a subagent. The docs describe OpenCode V2. The installed version is v2.4.1, and nothing here was run.

- Instructions: `AGENTS.md` first. `CLAUDE.md` is the fallback per directory, and `~/.claude/CLAUDE.md` the fallback for the global file. Order: global, then each `AGENTS.md` up from the working directory, then the `instructions` config entries. Files combine, with no conflict resolution (docs/rules).
- TUI: `/new`, `/sessions`, `/undo`, `/redo`, `/btw` (side question, not added to the conversation). No fork command and no export or share command found (docs/tui). `/sessions` page returned 404.
- Compaction is automatic. Defaults: `compaction.auto` true, `compaction.keep.tokens` 15000, `compaction.buffer` 15 percent. Manual compaction is an API call, not a slash command (docs/compaction).
- MCP: Code Mode through the `execute` tool by default, `codemode: false` per server for direct tools. No tool-search feature found, no token-cost figures (docs/mcp-servers, docs/tools). `opencode mcp list` and `/mcps` list servers.
- Plugins add hooks. The hook event names were not verified: the build-a-plugin page returned 404.
- Not found: a token or window-usage display in the TUI.

Used in park-ideas-for-later, the-context-window, carry-context-between-sessions, which-instructions-apply, too-many-tools-too-many-agents and spend-fewer-tokens.
