"""Find tests and exercises that may have gone stale after a lesson page changed (or the reverse).

A quest has up to three linked parts: the page (zones/<zone>/<slug>.qmd), its test bank (same name, .yml)
and the exercise files the page names (`exercises/...`). Git says when each last changed.
  bank      the page changed after its bank: the questions may no longer match the text.
  exercise  an exercise the page names changed after the page: the output or steps the page shows may differ.
A hit means "re-read the questions or re-run the exercise against the page", not "this is wrong".
After checking, record it so the warning clears until the page changes again:

  pixi run stale                 report every quest with something to re-check
  pixi run stale --require       exit 1 if any remain (a guard for CI)
  pixi run stale --ack QUEST...  record that the named quests (zone/slug) were re-checked at the page's current commit
  pixi run stale --ack-all       record every quest (only after re-checking them all)

Uncommitted changes count as newer than everything. Acknowledgements live in tools/stale_ack.yml.
"""
import re, subprocess, sys, time
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
ACK = ROOT / "tools" / "stale_ack.yml"


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def stamp(path):
    """(unix time, commit sha) of the last change to a file or folder; (now, 'dirty') if it has uncommitted changes."""
    rel = str(path.relative_to(ROOT))
    if git("status", "--porcelain", "--", rel): return time.time(), "dirty"
    out = git("log", "-1", "--format=%ct %H", "--", rel).split()
    return (int(out[0]), out[1]) if out else (0, "none")


def quests():
    for page in sorted((ROOT / "zones").glob("*/*.qmd")):
        yield f"{page.parent.name}/{page.stem}", page


def check():
    ack = yaml.safe_load(ACK.read_text()) if ACK.exists() else {}
    rows = []
    for qid, page in quests():
        pt, ps = stamp(page)
        if ack.get(qid) == ps: continue
        why = []
        bank = page.with_suffix(".yml")
        if bank.exists() and pt > stamp(bank)[0]: why.append("page is newer than its test bank")
        refs = {m.rstrip(".,;:)") for m in re.findall(r"exercises/[\w./-]+", page.read_text())}
        for r in sorted(refs):
            p = ROOT / r
            if not p.exists(): continue
            et = stamp(p)[0]
            if et > pt: why.append(f"{r} changed after the page")
        if why: rows.append((qid, ps, why))
    return rows, ack


def main():
    args = sys.argv[1:]
    rows, ack = check()
    if "--ack" in args or "--ack-all" in args:
        want = {qid for qid, _, _ in rows} if "--ack-all" in args else set(a for a in args if not a.startswith("--"))
        for qid, page in quests():
            if qid in want:
                ack[qid] = stamp(page)[1]
                if ack[qid] == "dirty": sys.exit(f"{qid} has uncommitted changes: commit first, then acknowledge")
        ACK.write_text("# Quests whose bank and exercises were re-checked at this page commit. Written by `pixi run stale --ack`.\n" + yaml.safe_dump(dict(sorted(ack.items()))))
        print(f"recorded {len(want)} quest(s)"); return
    for qid, _, why in rows: print(f"warn  {qid}: " + "; ".join(why))
    print(f"{len(rows)} quest(s) to re-check")
    if "--require" in args and rows: sys.exit(1)


if __name__ == "__main__":
    main()
