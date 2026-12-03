# Plugin hook run

Checked 2026-12-03 on Claude Code 2.1.335. `exercises/instructions-skills-and-hooks/hello-hook` has a `SessionStart` hook that appends a line to `~/odyssey-scratch/hello-hook.log`. `claude plugin validate` passed. `claude -p "Say hi in three words." --plugin-dir <path>` run from `~/odyssey-scratch` replied and the log held one line. No permission rule applied and no prompt appeared (`-p` cannot answer one). The interactive path (first-run trust prompt, if any) was not run. Used in `bundle-a-plugin.qmd`.
