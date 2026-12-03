# Skill eval run (partial)

Run 2026-12-03 on Claude Code 2.1.335: `claude plugin eval . --case duplicate-reported --scaffold --allow-tools Bash --runs 3 --max-cost-usd 2 --no-publish --trust-plugin`, in a copy of `exercises/instructions-skills-and-hooks/fasta-tools`.

- Case: `evals/duplicate-reported` (scaffold builds `isolates.fa` with the header `iso7` twice; the prompt does not name the Skill; a `regex` grader checks that the reply names `iso7` as duplicated; a `tool_used` grader checks the Skill loaded).
- Result: the two completed with-plugin runs scored 1.00 each and the Skill fired once in each, at about $0.12 a run. The remaining four runs (one with-plugin, three without) ended on "You've hit your 5-hour limit" and were not graded. No without-plugin result exists, so there is no delta. Total cost $0.32.
- Re-run once the limit resets, then record the delta here and add the report to the quest as a captured transcript.
- Format source: https://code.claude.com/docs/en/plugin-evals. `scaffold_script` lives in `case.yaml` (`context.scaffold_script`), the script sits in the case folder, and it runs only with `--scaffold`. Bash needs `--allow-tools Bash`.
