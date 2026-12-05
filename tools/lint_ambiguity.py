"""Flag wording that a no-context beginner could read two ways (issue: ambiguous text). Warnings by default.

Checks, on lesson prose only (story blocks, Lore, Related and code are skipped):
  dangling   "as above", "see below", "the above command": a pointer the reader cannot follow without scrolling (AGENTS.md check 8).
  pronoun    a sentence that opens "This is", "That means" with no noun to say what "this" is.
  overload   one page using two senses of the same word (lists in tools/ambiguity.yml).
  metaphor   a metaphor or shorthand word used with no literal meaning beside its first use (standing rule 7).
  acronym    an acronym with no expansion on the page and not in known_acronyms (standing rule 7).

  pixi run ambiguity            report warnings
  pixi run ambiguity --require  exit 1 if any warning remains (a guard for CI)
  pixi run ambiguity PATH...    check only these pages

A hit means "read this once for two meanings", not "this is wrong". Silence a real false positive by editing tools/ambiguity.yml.
"""
import re, sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_learner import body_of, strip_blocks  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / "tools" / "ambiguity.yml").read_text())
KNOWN = set(CFG["known_acronyms"])

DANGLING = re.compile(r"(?<!such )\b(as|see|shown|described|mentioned|listed|explained) (above|below|before|earlier)\b|\bthe (above|below) (command|code|figure|table|output|example|diagram|list|step|file)s?\b", re.I)
PRONOUN = re.compile(r"(?:^|[.!?:] +|\n)(?:(?:This|That) (?:means?|can|could|will|would|does|do|has|have|lets?|makes?|helps?|gives?|keeps?|shows?|explains?)|(?:This|That|These|Those) (?:is|are|was|were) (?:not|also|why|because|true|false|likely|safe|fine|enough|too|how|often|usually|still|only))\b")
ACRONYM = re.compile(r"(?<![-\w])[A-Z][A-Z0-9]{1,4}s?(?![-\w])")


def prose(text):
    """Body text with code fences, inline code, links' targets, HTML and heading markers removed."""
    text = re.sub(r"^(```|~~~).*?^\1", "", text, flags=re.S | re.M)
    text = re.sub(r"^ {4,}(```|~~~).*?^ {4,}\1", "", text, flags=re.S | re.M)
    text = re.sub(r"`[^`\n]*`", "", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"<[^>\n]+>", "", text)
    text = re.sub(r"\{[^}\n]*\}", "", text)
    return text


def defined_acronyms(raw):
    """Acronyms the page expands: 'RAG (retrieval...)' or 'retrieval-augmented generation (RAG)'."""
    out = set(re.findall(r"\b([A-Z][A-Z0-9]{1,5})s?(?: \d)? \(", raw))
    out |= set(re.findall(r"\(([A-Z][A-Z0-9]{1,5})s?\)", raw))
    out |= set(re.findall(r"\(([A-Z][A-Z0-9]{1,5}), (?:short for|or|also)\b", raw))
    return out


def check(f):
    raw = f.read_text()
    text = prose(body_of(raw))
    rel = str(f.relative_to(ROOT))
    hits = []
    for pat, why in ((DANGLING, "dangling pointer"), (PRONOUN, "unanchored 'this'")):
        for m in pat.finditer(text):
            hits.append((why, text[max(0, m.start() - 20):m.end() + 40].replace("\n", " ").strip()))
    for word, senses in CFG["overloaded"].items():
        found = [i for i, s in enumerate(senses) if re.search(s, text, re.I)]
        if len(found) > 1:
            hits.append(("overloaded word", f"'{word}' has {len(found)} senses on this page; say which each time or use two words"))
    full = prose(strip_blocks(re.sub(r"\A---.*?---\n", "", re.split(r"\n::: ?\{\.ao-lore\}", raw)[0], flags=re.S), ("ao-story", "ao-key")))  # the Before-you-start line may define a word
    for term in CFG["metaphors"]:
        m = re.search(r"\b" + term + r"\b", full, re.I)
        text_ = full
        if m:
            near = text_[m.end():m.end() + 90]
            close = text_[max(0, m.start() - 12):m.start()]
            before = text_[max(0, m.start() - 30):m.start()]
            if not (re.search(r"[(—–]", close) or re.search(r"[(—–]|\bis (a|an|the)\b|\bmeans\b|\bi\.e\.", near) or re.search(r"\*\*$", before) or "**" in text_[m.start() - 2:m.end() + 2]):
                hits.append(("metaphor without a literal meaning", f"'{m.group(0)}': {text_[max(0, m.start() - 30):m.end() + 40]!r}".replace("\n", " ")))
    have = defined_acronyms(raw) | KNOWN
    seen = set()
    for m in ACRONYM.finditer(text):
        a = m.group(0).rstrip("s") if m.group(0).endswith("s") and m.group(0)[:-1].isupper() and len(m.group(0)) > 2 else m.group(0)
        if a in have or a in seen or m.group(0) in have: continue
        if re.fullmatch(r"[ACGTUN]+", a) or re.fullmatch(r"[A-Z][0-9]+[A-Z]?", a): continue  # sequences, labels such as S36 or R7
        if len(a) >= 4 and re.search(r"\b" + a.lower() + r"\b", text): continue  # a placeholder or heading word in capitals
        seen.add(a)
        hits.append(("acronym with no expansion", f"{a}: {text[max(0, m.start() - 30):m.end() + 30]!r}".replace("\n", " ")))
    return rel, hits


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    files = [Path(a).resolve() for a in args] or sorted((ROOT / "zones").rglob("*.qmd")) + [ROOT / "background.qmd", ROOT / "overview.qmd"]
    n = 0
    for f in files:
        rel, hits = check(f)
        for why, ctx in hits:
            print(f"warn  {rel}: {why}: {ctx[:130]}"); n += 1
    print(f"{n} warning(s) in {len(files)} page(s)")
    if "--require" in sys.argv and n: sys.exit(1)


if __name__ == "__main__":
    main()
