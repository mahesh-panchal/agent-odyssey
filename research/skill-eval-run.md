# Skill eval run

Checked 2026-12-03.

Run 2026-12-03 on Claude Code 2.1.335: `claude plugin eval . --case duplicate-reported --scaffold --allow-tools Bash --runs 3 --max-cost-usd 2 --no-publish --trust-plugin`, in a copy of `exercises/instructions-skills-and-hooks/fasta-tools`.

- Case: `evals/duplicate-reported` (scaffold builds `isolates.fa` with the header `iso7` twice; the prompt does not name the Skill; a `regex` grader checks that the reply names `iso7` as duplicated; a `tool_used` grader checks the Skill loaded).
- First attempt (same day): two with-plugin runs scored 1.00, then the account hit its 5-hour limit and four runs were not graded.
- Full run after the limit reset: three with-plugin runs and three without, all 1.00, Δ 0.00, Skill fired in 3 of 3 with-plugin runs, $0.69 total. The model finds the duplicate with `grep` without the Skill, so this case cannot show the Skill helps. The report is `exercises/instructions-skills-and-hooks/eval-report/report.html`.
- Format source: https://code.claude.com/docs/en/plugin-evals. `scaffold_script` lives in `case.yaml` (`context.scaffold_script`), the script sits in the case folder, and it runs only with `--scaffold`. Bash needs `--allow-tools Bash`.
