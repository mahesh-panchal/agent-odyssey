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

RERUN 2026-12-09, same setup, three full runs of the page's current steps (one file per prompt; "yes, go ahead" sent as a second `opencode run -c` message; commit between steps 5 and 6; steps 6 and 8 as on the page). Per-step times 13 to 292 s.
- Steps 4 and 5: all runs wrote both files with a source name on every claim. Run 1 wrote `sources/fastmap-readme.md` (outside `wiki/`) and its `wiki/fastmap.md` cited `sources/...`; runs 2 and 3 used `wiki/sources/`. No run waited for confirmation; the "yes" message made run 1 add `wiki/log.md`.
- Step 6: all runs kept both defaults in `wiki/fastmap.md` (20 for 1.4, 30 for 2.0) with source names. None wrote `(contradiction)`.
- Step 8: run 1 listed the 20-versus-30 contradiction and claimed the page was marked (it was not). Runs 2 and 3 reported no contradictions.
- The "40" claim from the first run did not appear.
Rating: both steps warn (three runs, mixed).
