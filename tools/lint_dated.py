"""Lint the dates on research files that back vendor facts (retention, limits, install commands, tier names).
Run: pixi run dated [--require] [--today YYYY-MM-DD].
A research file carries `Checked YYYY-MM-DD` (any case, optional colon) in its first 15 lines.
Warns when a date is older than 183 days or missing. --require turns both into errors.
Dating a file means its sources were re-read: never add a date to a file you did not re-check."""
import re, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_AGE = timedelta(days=183)
CHECKED = re.compile(r"\bchecked:?\s+(\d{4})-(\d{2})-(\d{2})", re.I)
# Files with no vendor facts: story and style notes. Everything else under research/ needs a date.
EXEMPT = {"story-bible.md", "story-length.md", "terminology.md", "lesson-flow.md", "discarded-lore.md"}

def main(require, today):
    problems = 0
    for f in sorted((ROOT / "research").glob("*.md")):
        if f.name in EXEMPT or f.name == "remediation-plan.md": continue
        head = "\n".join(f.read_text().splitlines()[:15])
        m = CHECKED.search(head)
        rel = f.relative_to(ROOT)
        if not m:
            msg = "no 'Checked YYYY-MM-DD' line in the first 15 lines"
        else:
            try: d = date(*map(int, m.groups()))
            except ValueError: msg = f"bad date {m.group(0)!r}"
            else:
                if today - d <= MAX_AGE: continue
                msg = f"checked {d}, {(today - d).days} days ago (limit {MAX_AGE.days})"
        problems += 1
        print(f"{'' if require else 'warning: '}{rel}: {msg}")
    print(f"{problems} research file(s) undated or stale")
    return 1 if require and problems else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    today = date.fromisoformat(a[a.index("--today") + 1]) if "--today" in a else date.today()
    sys.exit(main("--require" in a, today))
