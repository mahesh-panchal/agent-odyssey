# LLM wiki build run (Keep an LLM Wiki)

Checked 2026-12-03.

Fixture: `exercises/prompts-and-context/mini-wiki/` (two invented aligner READMEs, one invented meeting note that disagrees on a default). Setup builds `~/odyssey-scratch/wiki` with `CLAUDE.md` and `AGENTS.md` copies of `schema.md`.

RUN 2026-12-03, OpenCode v2.4.1, `ollama/qwen3:4b` (default 262144 context), non-interactive `opencode run`, one run each:
- "Ingest raw/fastmap-readme.md following the rules in AGENTS.md": read the source, listed takeaways, wrote no file (241 s).
- Asked for one file (`wiki/sources/fastmap-readme.md`): wrote it with source names on each claim (283 s).
- "Create wiki/fastmap.md ...": read the summary, listed takeaways and asked "Would you like me to proceed?" (the schema's wait rule). No file (177 s).
- Meeting-note step: wrote `wiki/sources/lab-benchmark-2026.md` and a `wiki/fastmap.md` holding only the 30 default, no source link, and "previously documented as 40 in the README". The README says 20 (345 s).
- Lint: "No contradictions, unsourced claims, or orphan pages found" (172 s).

Used in the quest's "What a run showed". The page keeps this as one run. Not run: Claude Code route, interactive TUI route, sources beyond the three.
