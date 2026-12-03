"""Lint practice.yml: every quest says what the learner does (hands-on, paper, discussion or reading).
Run: pixi run practice [--require].
Errors: a quest missing from practice.yml, an id that is not a quest, an invalid value, a trunk quest marked
`reading` with no `reason`. A reason starting "pending:" marks planned work (research/remediation-plan.md):
a warning by default, an error with --require."""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
VALUES = ("hands-on", "paper", "discussion", "reading")

def main(require):
    world = yaml.safe_load((ROOT / "zones.yml").read_text())
    quests = {q["id"]: q for g in world["gates"].values() for q in g.get("quests", [])}
    practice = yaml.safe_load((ROOT / "practice.yml").read_text()) or {}
    bad, pending = 0, []
    def err(msg):
        nonlocal bad
        print(f"practice.yml: {msg}"); bad += 1
    for qid in quests:
        if qid not in practice: err(f"{qid}: no entry")
    for qid, e in practice.items():
        if qid not in quests: err(f"{qid}: not a quest in zones.yml"); continue
        if not isinstance(e, dict) or e.get("practice") not in VALUES:
            err(f"{qid}: practice must be one of {' | '.join(VALUES)}"); continue
        reason = (e.get("reason") or "").strip()
        if e["practice"] == "reading" and quests[qid].get("trunk") and not reason:
            err(f"{qid}: trunk quest marked reading needs a reason")
        if reason.startswith("pending:"):
            pending.append((qid, reason))
            if require: err(f"{qid}: {reason}")
    if pending and not require:
        for qid, reason in pending: print(f"warning: {qid}: {reason}")
    counts = {v: sum(1 for e in practice.values() if isinstance(e, dict) and e.get("practice") == v) for v in VALUES}
    print(f"{len(quests)} quests: " + ", ".join(f"{n} {v}" for v, n in counts.items()) + f"; {len(pending)} pending")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main("--require" in sys.argv[1:]))
