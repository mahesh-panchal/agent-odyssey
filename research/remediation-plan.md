# Remediation plan: make each central claim something the learner sees

Source: an audit on 2026-12-03 by readers who read each page and did its steps. Most quests teach by reading plus a quiz. Claims such as "a model miscounts", "a deny rule is bypassed", "a hook is dodged" and "a restore leaves untracked files" are told and never shown. Decisions below were settled with the maintainer the same day.

## Principles

1. **Demonstrate by default.** A central claim the learner is only told gets a short step that shows it. Other claims are cut or softened to "the docs say".
2. **No account needed.** Required steps run on a laptop with the local model (`qwen3:4b`) or need no model. Slurm, cloud and paid calls stay optional or become a captured transcript.
3. **Captured transcripts** only where a live run is unsafe (a real secret, a real `~/.ssh`).
4. **Time budget.** Each new step replaces prose. A page still over 30 minutes splits into two quests.
5. **Quiz banks change with their page**, in the same commit. A quiz never tests a cut claim.

## Slice A: guards (first)

- `practice.yml`: each quest declares `practice: hands-on | paper | reading`. `pixi run practice` fails on a missing or invalid entry and on a trunk quest marked `reading` without a `reason`. A reason that starts `pending:` is a warning, and `--require` turns it into an error. Acceptance needs zero pending.
- `pixi run dated`: each research file that backs dated vendor facts carries `Checked YYYY-MM-DD` in its first lines. Older than 183 days is a warning. `--require` fails on stale or undated files. Dating a file means re-checking its sources. Each zone batch verifies and dates the research files it touches.
- Both run before `pixi run e2e`.

## Slice B: trunk, in this order

1. **Prompts and Context**
   - Tokens, Not Letters: required miscount step. Long repetitive sequence tested to fail on `qwen3:4b`. "If yours counts right, lengthen it." A captured wrong answer is the fallback.
   - Write the Brief: required rewrite-and-compare in plan mode. Cut the duplicated context-window section. Fix the "Put effort into the brief" heading.
   - RAG and Its Cousins: required k=3 versus `--all` run from `exercises/prompts-and-context/mini-rag`. The knowledge-graph quest states that its comparison is one question, one model, one run.
2. **Training Grounds**
   - Save Point: live break-and-restore. The untracked file stays behind.
   - Test Permissions and the Sandbox, Write Permission Rules: the `python3 -c "print(open('.env').read())"` bypass step. Captured transcript for the `~/.ssh` read gap.
   - Keep Secrets Out of Reach: find the fake key in a transcript from the scratch project.
3. **Instructions, Skills and Hooks**
   - Block Actions with a Hook: reword the command and watch it pass.
   - Write an Instructions File: a "never edit `raw/`" test.
   - Test the Skill: captured with-versus-without `report.html` to read and annotate. A second grader checks the output, not only that the Skill fired. The live run stays optional.
   - Advice or Enforcement: run one command against a deny rule, a hook and an instructions line.
4. **Checking Output and the finale**
   - Boss: Review Large Output: about 300-line agent diff with planted problems (a weakened test, an unexplained `awk` line, an unreported threshold change) and a stated review budget.
   - Finale: an unprompted "what would you check, in order" step before the questions, with a key. The first question stops naming its flaw. Add the `awk` line and "explain back".
5. **Collegium and collaboration**
   - Set Up Your Agent: ask for an edit in plan mode and see it refused.
   - Know Your Tools stays `reading`: it comes before any agent is installed. The `/status` and `/skills` step moved to Set Up Your Agent.
   - Send Small Changes, Review Agent-Written Work: one sample change with a weak and a good hand-off message to critique. Delete the promise of a notebook lesson. Keep the Jupytext and nbdime pointers in Lore.
   - Name the Fears, Script Model or LLM: stay `reading`, with reasons.

**Shared fixture.** One scratch project in `exercises/`: the FASTA tools, a fake `.env`, `gc.py`, and a setup script that runs `git init`. Each quest resets it with one command. No quest depends on another's state.

## Slice C: branches (last)

Cut or soften unproven claims. Cheap fixes, such as the Nextflow stub passage, ride along with slice B.

## Process

One branch and set of commits per zone. Each zone batch gets the AGENTS.md process: beginner pass, expert pass, scope pass, and a no-context beginner read. Run `pixi run learner --warn`, `banks`, `lore --require`, `story`, `practice`, `dated` and `e2e` before committing. Refresh the handoff memory after each batch.

## Acceptance

Fresh readers repeat the audit against `practice.yml` and the findings. A finding is closed only if the reader can name the step that shows the claim. Anything still open goes into one short second batch.

## Open items (not yet decided)

The audit found these and the plan has no fix for them yet. Their `practice.yml` reason is `pending: open item`.

- Where Machines Fail: ten failure modes asserted, none shown. Sycophancy ("are you sure?") and non-determinism ("run it twice") could each be a one-minute step.
- Spot Hallucinations: one optional one-liner. The learner never meets an invented reference or value.
- Keep a Paper Trail: only the changelog is practised. The other document types are catalogue.
- Spend Fewer Tokens: measures starting load only. Cache and compaction claims are unshown.
- Carry Context Between Sessions, Park Ideas for Later: no required step. Writing and testing a note is a bonus.
- Turn Mistakes into Tests: cases 2 to 4 in the worked table are never built.
- Too Many Tools: the page says tool search is on by default in Claude Code, which undercuts its opening.
- Test Permissions: the container route is optional and OpenCode-only.
- Choose What to Hand Over: steps 4 and 5 are barely exercised.
- Pick Your Model: "measure on your own task" is described and not part of the exercise.
- Claude in the Cloud: removing a file from git history is not taught.
- Login Node Manners: the main hands-on command needs Slurm.
- The OpenCode route is thin or untested on several pages.

## Status (2026-12-03)

Branch `remediation-evidence-steps`. Done and committed:

- Slice A: `practice.yml`, `pixi run practice`, `pixi run dated`.
- B1 Prompts and Context: Tokens, Not Letters, Write the Brief, RAG and Its Cousins, and the Knowledge Graph caveats.
- B2 Training Grounds: Save Point, Test Permissions, Write Permission Rules, Keep Secrets.
- B3 Instructions, Skills and Hooks: Block Actions with a Hook, Write an Instructions File, Advice or Enforcement.
- B4: Boss: Review Large Output (fixture `exercises/checking-output/agent-change.diff`), finale.
- B5: Set Up Your Agent, Send Small Changes, Review Agent-Written Work. Know Your Tools stays `reading`.

Changes from the plan:

- Save Point has no agent yet, so the learner plays the agent with shell commands.
- Test Permissions keeps its own `~/odyssey-scratch/leash` folder. It needs a clean folder with no git history.
- The `~/.ssh` read gap uses a harmless probe file in the home folder instead of a captured transcript. The probe is safe to run live.
- Write Permission Rules lost its `/bin/rm` and `bash -c` claim, which failed on Claude Code 2.1.335.

Still open:

- Test the Skill: captured with-versus-without report and a grader that checks the output. Needs a paid `claude plugin eval --scaffold --allow-tools Bash` run (cap the cost, use `--no-publish`). The case file format is in the docs agent's answer: `case.yaml` with `schema_version: "1.1"`, `name` and `context.scaffold_script`; a `regex` grader with `pattern`, `match` and `target`.
- Done since: Where Machines Fail, Spot Hallucinations, Too Many Tools, Turn Mistakes into Tests, Spend Fewer Tokens, Carry Context, Park Ideas, Keep a Paper Trail, Choose What to Hand Over, Pick Your Model, Claude in the Cloud, Login Node Manners (laptop steps). No trunk quest is `pending:`. OpenCode tabs now state what the docs say (`research/opencode-docs-read.md`). Commands are one per line, and `pixi run learner` rejects `&&` chains and long command lines.
- Still open: Test the Skill (paid eval, needs the maintainer's OK). Test Permissions container route (optional, OpenCode-only). Two OpenCode steps are marked "did not run" because `qwen3:4b` is not installed here. Login Node Manners `sbatch --test-only` needs Slurm.
- The open items above, then slice C (branches).
- Acceptance audit with fresh readers, and `pixi run e2e` (needs headless Chrome).
- Research files still undated: see `pixi run dated`.

## Update (2026-12-03, later)

- Test the Skill: the `duplicate-reported` eval ran (6 runs, $0.69). WITH 1.00, W/OUT 1.00, Δ 0.00, so the Skill adds nothing on that task. The quest now reads the captured report (`exercises/instructions-skills-and-hooks/eval-report/report.html`) and the quiz asks what a zero delta means. Record: `research/skill-eval-run.md`.
- Slice C (branches) done by adding evidence steps in place of softening: Connect an MCP Server (demo server with an injected note), Dry Run First (Snakemake dry run passes a wrong command), Same Every Time (cache against a varying stub), Jobs, Not Jam (fake `scancel` and the deny rule). Jobs, Not Jam also lost a false `/bin/rm` claim.
- Still reading or paper by design: Which Instructions Apply, Keep an LLM Wiki, Teach and Share the Load (branch); Review Agent-Written Work and the finale (paper); the trunk reading quests with reasons.
- Not run: the `scancel 101` approval prompt (needs an interactive session), `sbatch --test-only` (needs Slurm), the two OpenCode steps.
- Next: acceptance audit with fresh readers, then date the 23 research files after re-reading their sources.

