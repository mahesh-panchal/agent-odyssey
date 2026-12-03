# Meet the Guilds install run

Checked 2026-12-03.

RUN 2026-12-03, Claude Code 2.1.336, in `~/odyssey-scratch/guilds`:
- `claude mcp add demo -- python3 .../demo-mcp/server.py` then `claude mcp list`: `demo ... - ✔ Connected` among the other configured servers. It writes to `~/.claude.json` under the project entry; `claude mcp remove demo` removed it (a later list had no `demo`).
- `claude --plugin-dir .../fasta-tools plugin details fasta-tools`: Skills (1) check-fasta, Hooks (0), MCP servers (0), always-on about 58 tokens.
- `claude --plugin-dir .../hello-hook plugin details hello-hook`: Hooks (1) SessionStart, "harness-only, no model context cost", always-on about 0 tokens.
Not run: the in-session `/skills`, `/mcp` and `/hooks` commands, the OpenCode route.
