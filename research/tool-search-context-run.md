# Tool search and /context run

Checked 2026-12-03 on Claude Code 2.1.335, `claude -p "/context"` in a scratch folder, with the maintainer's connected MCP servers.

| `ENABLE_TOOL_SEARCH` | Total | System tools | MCP tools | Deferred rows |
|---|---|---|---|---|
| true | 17.4k | 1.6k | 665 | MCP 23k, system 17.8k (not counted in the total) |
| false | 61.4k | 22.7k | 23.7k | none |

Used in `too-many-tools-too-many-agents.qmd`. The numbers depend on the connected servers.
