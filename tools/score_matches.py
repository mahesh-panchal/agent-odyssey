"""Score matching questions for ambiguous overlap (issue #22). Pure standard library, no model calls.

For each `match` question it runs four checks and reports the share that pass (0-100):
  lure   one per statement: no wrong answer shares more wording with the statement than its own answer does.
  twin-answers   no two answers are near-duplicates (cosine similarity below --twin).
  twin-statements   no two statements are near-duplicates.
  scope  the longest answer is at most --scope times the words of the shortest, counting the shortest as at least 4 (a long answer reads as a catch-all).

Similarity is TF-IDF cosine over lower-cased, lightly stemmed words, with idf taken from every matching question in the course. Words in more than half the items on one side of a question are ignored there.
It sees shared wording only. A pair that overlaps in meaning but not in words needs a person (or the audit prompt in issue #22).

  pixi run matchscore            report every question under --min, plus the course score
  pixi run matchscore --all      report every question
  pixi run matchscore --require  exit 1 if any question is under --min (a guard for CI)
"""
import argparse, math, re, sys
from collections import Counter
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
STOP = set("a an and are as at be but by can do does for from has have how if in is it its of on or so that the their them then there "
           "these they this to up was we what when which who why will with you your not no only own one it's".split())

def words(text):
    out = []
    for w in re.findall(r"[a-z0-9][a-z0-9_.+-]*", text.lower()):
        w = w.rstrip(".-+")
        if w in STOP or len(w) < 2: continue
        for suf in ("ing", "ed", "es", "s"):
            if w.endswith(suf) and len(w) - len(suf) >= 4: w = w[:-len(suf)]; break
        out.append(w)
    return out

def load():
    qs = []
    for f in sorted((ROOT / "zones").glob("*/*.yml")):
        for i, q in enumerate(yaml.safe_load(f.read_text()).get("questions", [])):
            if q.get("type") == "match":
                qs.append((f"{f.relative_to(ROOT)} q{i+1}", q))
    return qs

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min", type=float, default=75, help="question score below this is reported (default 75)")
    ap.add_argument("--twin", type=float, default=0.5, help="cosine at or above this makes two answers or statements twins (default 0.5)")
    ap.add_argument("--scope", type=float, default=3.0, help="longest/shortest answer word ratio above this is a catch-all risk (default 3)")
    ap.add_argument("--all", action="store_true", help="report every question")
    ap.add_argument("--require", action="store_true", help="exit 1 if any question scores under --min")
    a = ap.parse_args()

    qs = load()
    docs = [words(p[side]) for _, q in qs for p in q["pairs"] for side in ("left", "right")]
    df = Counter(w for d in docs for w in set(d)); N = len(docs)
    idf = lambda w: math.log((1 + N) / (1 + df[w])) + 1
    def vec(text, drop=()):
        tf = Counter(w for w in words(text) if w not in drop); v = {w: c * idf(w) for w, c in tf.items()}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / n for w, x in v.items()}
    cos = lambda u, v: sum(x * v.get(w, 0) for w, x in u.items())

    results = []
    for where, q in qs:
        P = q["pairs"]; notes = []; passed = total = 0
        common = lambda side: {w for w, c in Counter(w for p in P for w in set(words(p[side]))).items() if len(P) >= 3 and c > len(P) / 2}
        L = [vec(p["left"], common("left")) for p in P]; R = [vec(p["right"], common("right")) for p in P]
        for i, p in enumerate(P):
            own = cos(L[i], R[i]); j, best = max(((j, cos(L[i], R[j])) for j in range(len(P)) if j != i), key=lambda t: t[1])
            total += 1
            if best > own: notes.append(f"lure: '{p['left']}' shares more wording with '{P[j]['right']}' ({best:.2f}) than with its own answer ({own:.2f})")
            else: passed += 1
        for name, V, key in (("twin-answers", R, "right"), ("twin-statements", L, "left")):
            total += 1; pairs = [(cos(V[i], V[j]), i, j) for i in range(len(P)) for j in range(i + 1, len(P))]
            s, i, j = max(pairs)
            if s >= a.twin: notes.append(f"{name}: '{P[i][key]}' and '{P[j][key]}' overlap ({s:.2f})")
            else: passed += 1
        total += 1; n = [len(p["right"].split()) for p in P]
        if max(n) / max(min(n), 4) > a.scope: notes.append(f"scope: longest answer has {max(n)} words, shortest {min(n)}")
        else: passed += 1
        results.append((100 * passed / total, where, notes))

    course = sum(s for s, _, _ in results) / len(results)
    low = [r for r in results if r[0] < a.min]
    for s, where, notes in sorted(results):
        if s < a.min or a.all:
            print(f"{s:5.1f}  {where}")
            for n in notes: print(f"         {n}")
    print(f"\n{len(results)} matching questions; course score {course:.1f}/100; {len(low)} under {a.min:g}")
    if a.require and low: sys.exit(1)

main()
