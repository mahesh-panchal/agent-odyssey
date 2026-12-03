# Letter-counting run behind Tokens, Not Letters

Checked 2026-12-03. A run on the maintainer's machine. Nothing here is third-party material.

## Setup

- Sequences: random A/C/G/T from Python `random.seed(7)`. `long-read.txt` is 200 bases with 45 G. `long-read-400.txt` is 400 bases with 105 G. Both are written by `exercises/scratch-project/setup.sh`, and `grep -o G FILE | wc -l` confirms the counts.
- Endpoint: Ollama `/api/chat` on localhost, `stream: false`, `think: false`, `temperature: 0.7`, `num_predict: 20`.
- Prompt: `How many times does the letter G appear in this sequence? Reply with only the number.` followed by the sequence.
- Three runs per cell. Thinking was off, so reasoning models were not tested in their reasoning mode.

## Results

| Model | Bases | True G | Answers |
|---|---|---|---|
| `ministral-3:8b` | 60 | 12 | 33, 17, 6 |
| `ministral-3:8b` | 200 | 45 | 11, 12, 13 |
| `ministral-3:8b` | 400 | 105 | 13, 56, 31 |
| `gemma4:12b-mlx` | 60 | 12 | 9, 9, 10 |
| `gemma4:12b-mlx` | 200 | 45 | 33, 29, 28 |
| `qwen3.6:35b-mlx` | 200 | 45 | 12, 20 (two runs) |
| `qwen3.6:35b-mlx` | 400 | 105 | 42, 46 (two runs) |

Every answer was wrong. Answers varied between runs of the same model.

## Not tested

- `qwen3:4b`, the model the course's local route installs. It was not on the machine. The page tells learners to repeat on the 400-base file if their model counts correctly.
- Thinking mode. One `gemma4:12b-mlx` run with thinking on for the 200-base sequence did not finish inside 100 seconds, so it gave no answer.
- Claude models.

## Used in

- `zones/prompts-and-context/tokens-not-letters.qmd`, the "What the course's own test runs gave" callout and the quiz question on three differing answers.
