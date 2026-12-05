"""Build inputs for independent ambiguity reviews. It calls no model: a person or a fresh subagent does the reading.

  pixi run reviewpack blind QUEST       question-only pack and a separate key (reviewers answer without seeing the key)
  pixi run reviewpack compare KEY A...  compare one or more reviewers' answer files with the key
  pixi run reviewpack defend QUEST      one prompt per wrong option: argue it is correct, and report any that holds
  pixi run reviewpack paraphrase QUEST  numbered paragraphs for a no-context paraphrase and two-readings test

QUEST is a path or zone/slug, for example safe-editing/save-point. Output goes to .review/<zone>-<slug>/ (ignored by git).
Give the reviewer only the .md file it names. Never give it key.json, the .yml bank or the page, except for `paraphrase`, which uses the page text.
"""
import json, random, re, sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_ambiguity import prose  # noqa: E402
from lint_learner import body_of  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
L = "ABCDEFGHIJKLMNOP"


def resolve(arg, ext):
    p = Path(arg)
    if p.suffix: p = p.with_suffix(ext)
    else: p = ROOT / "zones" / (arg + ext) if not arg.startswith("zones/") else ROOT / (arg + ext)
    if not p.exists(): sys.exit(f"not found: {p}")
    return p.resolve()


def outdir(p):
    d = ROOT / ".review" / f"{p.parent.name}-{p.stem}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def blind(p, seed):
    rnd = random.Random(seed)
    qs = yaml.safe_load(p.read_text())["questions"]
    md = ["# Blind review", "",
          "Answer each question from its wording alone, as a careful reader who has never seen the lesson. Do not look for a key.",
          "Reply with one JSON object. Question number maps to: a letter (choice), a list of letters in order (order),",
          "an object of item number to letter (sort, match), or a line number (faulty-line).",
          "After the JSON, list every question where two answers seemed defensible, with a sentence on why.", ""]
    key = {}
    for n, q in enumerate(qs, 1):
        t = q["type"]; md += [f"## {n}. {q['prompt']}", ""]
        if t == "choice":
            o = q["options"][:]; rnd.shuffle(o)
            md += [f"{L[i]}. {x['text']}" for i, x in enumerate(o)]
            key[n] = [L[i] for i, x in enumerate(o) if x.get("correct")][0]
        elif t == "faulty-line":
            md += [f"{i+1}. {x['text']}" for i, x in enumerate(q["lines"])]
            key[n] = [i + 1 for i, x in enumerate(q["lines"]) if x.get("faulty")][0]
        elif t == "order":
            items = q["items"][:]; order = list(range(len(items))); rnd.shuffle(order)
            md += [f"{L[i]}. {items[j]}" for i, j in enumerate(order)]
            key[n] = [L[order.index(j)] for j in range(len(items))]
        elif t == "sort":
            md += ["Bins: " + "; ".join(f"{L[i]} = {b}" for i, b in enumerate(q["bins"])), ""]
            items = q["items"][:]; rnd.shuffle(items)
            md += [f"{i+1}. {x['text']}" for i, x in enumerate(items)]
            key[n] = {str(i + 1): L[q["bins"].index(x["bin"])] for i, x in enumerate(items)}
        elif t == "match":
            pairs = q["pairs"][:]; rights = [x["right"] for x in pairs]; rnd.shuffle(rights)
            md += ["Statements:"] + [f"{i+1}. {x['left']}" for i, x in enumerate(pairs)] + ["", "Answers:"] + [f"{L[i]}. {r}" for i, r in enumerate(rights)]
            key[n] = {str(i + 1): L[rights.index(x["right"])] for i, x in enumerate(pairs)}
        md.append("")
    d = outdir(p)
    (d / "blind.md").write_text("\n".join(md))
    (d / "key.json").write_text(json.dumps(key, indent=1))
    print(f"wrote {d / 'blind.md'} (give this to reviewers) and {d / 'key.json'} (keep back)")


def compare(keyf, answers):
    key = json.loads(Path(keyf).read_text())
    runs = [json.loads(Path(a).read_text()) for a in answers]
    bad = 0
    for n, want in key.items():
        got = [r.get(n) for r in runs]
        miss = [i + 1 for i, g in enumerate(got) if g != want]
        if miss:
            bad += 1
            print(f"q{n}: key {want}; reviewer(s) {miss} answered differently: {[got[i - 1] for i in miss]}")
    print(f"{bad} of {len(key)} question(s) read differently from the key by at least one of {len(runs)} reviewer(s)")
    if bad: print("Reword each of these, or check the key. Then re-run with a fresh reviewer.")


def defend(p):
    qs = yaml.safe_load(p.read_text())["questions"]
    md = ["# Defend the wrong answers", "",
          "For each wrong option below, write the strongest one-sentence argument that it is a correct answer to its question.",
          "Then say whether your argument holds for a careful reader. Reply 'ambiguous' for each one that holds, with the sentence that would fix it.", ""]
    n = 0
    for i, q in enumerate(qs, 1):
        if q["type"] == "choice":
            for o in q["options"]:
                if not o.get("correct"):
                    n += 1; md += [f"### {n}. Question {i}: {q['prompt']}", f"Option to defend: {o['text']}", f"Other options: " + "; ".join(x["text"] for x in q["options"] if x is not o), ""]
        elif q["type"] == "faulty-line":
            for x in q["lines"]:
                if not x.get("faulty"):
                    n += 1; md += [f"### {n}. Question {i}: {q['prompt']}", f"Line to defend as the faulty one: {x['text']}", ""]
    d = outdir(p); (d / "defend.md").write_text("\n".join(md))
    print(f"wrote {d / 'defend.md'} ({n} options to defend)")


def paraphrase(p):
    text = prose(body_of(p.read_text()))
    paras = [re.sub(r"\s+", " ", x).strip() for x in re.split(r"\n\s*\n", text)]
    paras = [x for x in paras if len(x.split()) >= 8 and not x.startswith("|") and not x.startswith("#")]
    md = ["# Paraphrase and two-readings test", "",
          "You are a bioinformatician who is new to LLMs and has not seen this course. For each numbered paragraph:",
          "1. Restate it in one sentence of your own.",
          "2. Name any word you could not define from the page, and any 'this', 'it' or 'they' whose referent you had to guess.",
          "3. Give a second reading of the paragraph if one exists. If none exists, write 'one reading'.", ""]
    md += [f"{i}. {x}\n" for i, x in enumerate(paras, 1)]
    d = outdir(p); (d / "paraphrase.md").write_text("\n".join(md))
    print(f"wrote {d / 'paraphrase.md'} ({len(paras)} paragraphs)")


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 2 or a[0] not in ("blind", "compare", "defend", "paraphrase"): sys.exit(__doc__)
    if a[0] == "compare": return compare(a[1], a[2:])
    seed = int(next((x.split("=")[1] for x in sys.argv if x.startswith("--seed=")), 1))
    if a[0] == "paraphrase": return paraphrase(resolve(a[1], ".qmd"))
    (blind if a[0] == "blind" else defend)(*((resolve(a[1], ".yml"), seed) if a[0] == "blind" else (resolve(a[1], ".yml"),)))


if __name__ == "__main__":
    main()
