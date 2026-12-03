# Script versus local model run (Script, Model, or LLM)

Checked 2026-12-03.

RUN 2026-12-03, Ollama with `qwen3:4b`, `cat names.txt | ollama run qwen3:4b --hidethinking "<prompt>" 2>/dev/null`:
- Eight known names: three runs gave identical output of 13 lines (12 names and a trailing blank line), about 75 s each. The awk script gave identical 12-line output on two runs.
- Without `--hidethinking`, `ollama run` printed the model's reasoning (400 to 590 lines) and terminal escape codes.
- Eleven names (adding `zebrafish`, `E. coli K-12`, `D. mel`): the script left the three unchanged. The model wrote `Danio rerio`, `Escherichia coli` and `Drosophila melanogaster`, one run, 16 lines.
- A temperature option or repeat runs that differ were not observed on this task.
