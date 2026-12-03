# Acceptance audit, 2026-12-03

Checked 2026-12-03.

Four no-context reader agents each read a group of quest pages, ran the commands they could without an agent or paid calls, and named for each page the step that shows its claim. Reports covered all 47 quests, with the Worries page skimmed. They did not run the agent-dependent steps (anything needing `claude` or `opencode`), so those were judged by reading.

## Fixed after the audit

- Free Is Not Free: the `curl` body held a literal `MODEL_NAME` that `export` never filled. It now uses a heredoc that expands `$MODEL_NAME`.
- Keep Secrets Out of Reach: dropped a promised "worked reading of Mistral's terms" that no page holds.
- `setup.sh` was never linked where later quests used it. Nine pages now link it.
- Carry Context and Park Ideas asked the agent to fix a `ZeroDivisionError` the learner never saw. `setup.sh` now builds `empty.fa`, and the steps run `python3 gc.py empty.fa` first.
- Ground Truth used `python`, which is missing on many machines. Now `python3`.
- Test the Skill: `skill-triggers` refers to `reads.fa`, which no scaffold made. It now has `case.yaml` and `make-reads.sh`. Run once: score 1.00, Skill fired, $0.11.
- Login Node Manners: the file-count step compared 9 with 7. It now builds 3,000 small files.
- Same Every Time: added a step that plants a wrong but valid label in the cache.
- Dry Run First: names the layer it means, lists the commands that create the data files, and explains pixi in one line.
- Jobs, Not Jam: removed "this quest is read-only" beside an exercise that uses a live agent.
- Connect an MCP Server: the step now points at the injected line in the tool output the learner can see.
- Knowledge graph: added the `hops=1` result, which shows the graph's answer matches simple RAG at `-k 5` on this small collection.

## Fixed in a second pass

- Bundle a Plugin: a `hello-hook` plugin whose hook writes a file with no prompt (`research/plugin-hook-run.md`).
- Keys on Shared Ground: a deny rule on a fake key blocks the Read tool, tested on the course's own fake folder instead of the learner's real settings (`research/permission-rule-tests.md`).

## Still open

- Which Instructions Apply: no step. Claims about the system prompt, the instructions file and hooks are told only. Keep as reading.
- Know Your Tools, Script Model or LLM, Keep an LLM Wiki, Teach and Share the Load, Name the Fears, Meet the Guilds: explanation pages with no step. Deliberate for the first four trunk and branch pages (reasons in `practice.yml`).
- Plan Before You Edit: "plan mode may be only an instruction" is told, not shown.
- Where Machines Fail, Tokens Not Letters, Write the Brief, Keep a Paper Trail, Choose What to Hand Over, Pick Your Model, Write an Instructions File, Advice or Enforcement, Connect an MCP Server: the live step shows the claim only if the model errs on that run. Each page says so and gives the course's own run.
- Turn Mistakes into Tests: the transcripts are hand-written, so "with beats without" is shown on made-up data. Case 4 cannot fail.
- OpenCode routes: still unrun on several pages.
- Spend Fewer Tokens: cache lifetimes are told only.
- The Context Window: compaction and context rot are told only (Spend Fewer Tokens shows compaction).

## Second audit (2026-12-03): the pages that gained steps this session

Five fresh readers (one per page, page and quiz bank only) listed each central claim and the step that shows it. Pages: Name the Fears, Script Model or LLM, Know Your Tools, Teach and Share the Load, Keep an LLM Wiki.

Fixed from the reports: Name the Fears (habit defined, tally and agreement format named, solo route); Script Model or LLM (Ollama must be running, `diff`, `awk` and the blank last line explained, the repeat-run claim stated as no guarantee); Know Your Tools (expected refusal shown, a small model may invent, flags explained, "next part" reference removed); Teach and Share the Load (clone path and `--reset`, soft-masked defined, all three output lines, the empty-file crash added, a decision-log step); Keep an LLM Wiki (the version difference in the fixture stated, `grep -i`, `git add -A` with `git diff --staged`, git identity, the unrun index, log and query stated, goal reworded).

Left open, by decision or scope: Know Your Tools sections 2 to 5 (harness, hook, effort, evals) are told and not shown; Script Model or LLM claims about counting and arithmetic are in a table with no step; Keep an LLM Wiki has no query step and no RAG comparison; some quiz questions on these pages test one-line definitions (vector search, GFF and BED, wrong calculations); Name the Fears habits are not shown to work on that page (the linked lessons do that). Not re-run: the wiki exercise with the amended wording.
