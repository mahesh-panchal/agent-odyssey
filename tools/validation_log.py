"""Summarise the exercise validation log for the course developer.
Run: pixi run validation [--require].

One file per quest in research/validation/<quest-id>.yml:

  quest: prompts-and-context-keep-an-llm-wiki
  entries:
    - step: "Steps 7 and 8: ingest and lint"   # the exercise step that was run
      status: warn                             # pass | warn | fail
      date: 2026-12-03
      environment: "OpenCode v2.4.1, ollama/qwen3:4b"
      runs: 1
      outcome: "One sentence on what happened."
      record: research/llm-wiki-run.md         # optional: the full run record

Status:
  pass  the exercise worked correctly the first time, or in every run when it is flaky.
  warn  it passed at least once and also failed at least once.
  fail  it never worked.

Lesson pages never show these results. A learner sees an expected result next to the step only
when it helps them compare (an undated "You should see ..." line).
Errors (exit 1): a bad file, status, date or missing field; with --require, also any hands-on quest with
no entry and any `fail` entry. Warnings: `warn` entries and hands-on quests with no entry."""
import sys
from datetime import date
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
STATUS = ("pass", "warn", "fail")
FIELDS = ("step", "status", "date", "environment", "runs", "outcome")

def main(require):
    world = yaml.safe_load((ROOT / "zones.yml").read_text())
    quests = {q["id"] for g in world["gates"].values() for q in g.get("quests", [])}
    practice = yaml.safe_load((ROOT / "practice.yml").read_text()) or {}
    errors, counts, notable, seen = 0, dict.fromkeys(STATUS, 0), [], set()
    def err(msg):
        nonlocal errors
        print(f"validation: {msg}"); errors += 1
    for f in sorted((ROOT / "research" / "validation").glob("*.yml")):
        data = yaml.safe_load(f.read_text()) or {}
        qid = data.get("quest")
        if qid != f.stem or qid not in quests:
            err(f"{f.name}: `quest` must equal the file name and be a quest id"); continue
        seen.add(qid)
        for i, e in enumerate(data.get("entries") or [], 1):
            where = f"{f.name} entry {i}"
            miss = [k for k in FIELDS if e.get(k) in (None, "")]
            if miss: err(f"{where}: missing {', '.join(miss)}"); continue
            if e["status"] not in STATUS: err(f"{where}: status must be {' | '.join(STATUS)}"); continue
            if not isinstance(e["date"], date): err(f"{where}: date must be YYYY-MM-DD"); continue
            if not isinstance(e["runs"], int) or e["runs"] < 1: err(f"{where}: runs must be a whole number"); continue
            if e["status"] == "warn" and e["runs"] < 2: err(f"{where}: warn needs at least 2 runs (one pass, one fail)"); continue
            if e.get("record") and not (ROOT / e["record"]).exists(): err(f"{where}: record {e['record']} not found"); continue
            counts[e["status"]] += 1
            if e["status"] != "pass": notable.append((e["status"], qid, e["step"], e["outcome"].strip()))
    missing = sorted(q for q in quests if (practice.get(q) or {}).get("practice") == "hands-on" and q not in seen)
    for s, q, step, out in sorted(notable):
        print(f"{'' if s == 'fail' else 'warning: '}{s.upper()} {q} ({step}): {out}")
    for q in missing:
        print(f"{'' if require else 'warning: '}{q}: hands-on quest with no validation entry")
    print(f"validation log: {counts['pass']} pass, {counts['warn']} warn, {counts['fail']} fail; "
          f"{len(missing)} hands-on quest(s) with no entry")
    bad = errors or (require and (counts["fail"] or missing))
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main("--require" in sys.argv[1:]))
