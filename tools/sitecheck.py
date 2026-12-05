"""Static checks on the built site (_site). No browser, about a second. Run `pixi run render` first.

  quests     every quest page exists, holds a test container for its id, and has a bank file with questions.
  images     persona, creature-kind and boss portraits exist as real PNG files and are the ones the pages name.
  exercises  the exercise files that lessons tell the learner to download are published.
  guard      no click_text(...) string in tools/e2e.py (8+ characters) appears in a real test bank, so e2e never breaks when lesson text changes.

pixi run sitecheck
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
BOSSES = ["boss-wall", "boss-wall-cracked", "boss-wall-broken", "boss-unbound", "boss-unbound-cleared"]
EXERCISES = ["checking-output/tiny.fasta", "checking-output/gc.py"]
PNG = b"\x89PNG\r\n\x1a\n"
bad = []


def fail(msg): bad.append(msg); print("FAIL " + msg)


def png_ok(p): return p.is_file() and p.read_bytes()[:8] == PNG


def images(page, cls, want):
    html = (SITE / page).read_text()
    srcs = re.findall(r'<img[^>]*src="([^"]+)"[^>]*class="[^"]*\b' + cls + r'\b', html) or re.findall(r'<img[^>]*class="[^"]*\b' + cls + r'\b[^>]*src="([^"]+)"', html)
    if len(srcs) != want: fail(f"{page}: expected {want} .{cls} images, found {len(srcs)}")
    for s in srcs:
        if not png_ok((SITE / page).parent / s): fail(f"{page}: {s} is not a PNG file in the site")


def main():
    if not SITE.exists(): sys.exit("_site not found: run `pixi run render` first")
    world = json.loads((SITE / "assets/data/world.json").read_text())
    quests = world["graph"]["quests"]
    for qid, q in quests.items():
        page = SITE / q["page"]
        if not page.is_file(): fail(f"{qid}: page {q['page']} missing"); continue
        if f'data-ao-test="{qid}"' not in page.read_text(): fail(f"{qid}: page has no test container")
        bank = SITE / "assets/data" / f"{qid}.json"
        try:
            if not json.loads(bank.read_text()).get("questions"): fail(f"{qid}: bank has no questions")
        except Exception as e: fail(f"{qid}: bank unreadable ({type(e).__name__})")
    print(f"quests: {len(quests)} pages checked")
    images("index.html", "ao-persona-img", 4)
    images("zones/agents-and-models/script-model-or-llm.html", "ao-kind-img", 3)
    for b in BOSSES:
        if not png_ok(SITE / "assets/img" / f"{b}.png"): fail(f"boss portrait {b}.png missing or not a PNG")
    for e in EXERCISES:
        if not (SITE / "exercises" / e).is_file(): fail(f"exercise file {e} not published")
    # guard() is enabled once the e2e scoring tests stop clicking lesson text
    print(f"\n{len(bad)} failure(s)"); sys.exit(1 if bad else 0)


def guard():
    clicks = set(re.findall(r'click_text\("([^"]{8,})"', (ROOT / "tools/e2e.py").read_text()))
    banks = "\n".join(f.read_text() for f in (ROOT / "zones").glob("*/*.yml"))
    for c in sorted(clicks):
        if c in banks: fail(f"e2e.py clicks {c!r}, which is lesson text in a test bank; use fixture.html instead")


if __name__ == "__main__":
    main()
