"""End-to-end checks: plays the real site with real key events. Run: pixi run e2e (renders first)."""
import json, shutil, sys, tempfile, time
from pathlib import Path
from browser import Browser, serve

ROOT = Path(__file__).resolve().parent.parent
tmp = Path(tempfile.mkdtemp(prefix="ao-e2e-"))
site = tmp / "site"; shutil.copytree(ROOT / "_site", site)

import fixture
fixture.build(site)

srv = serve(site, 8765); B = Browser(); base = "http://127.0.0.1:8765/"
fails = []
START = time.time(); BUDGET = 60   # seconds; the periodic review in REVIEW.md acts when a run goes over
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  [{extra}]" if extra and not cond else ""))
    if not cond: fails.append(name)

try:
    # --- map ---
    B.go(base + "index.html")
    pos = lambda: B.js("JSON.stringify(AO.debug.pos())")
    check("map starts at Basecamp (3,8)", pos() == '{"x":3,"y":8}', pos())
    B.press("ArrowRight"); B.press("ArrowRight")
    check("hero walks right 2 tiles", json.loads(pos())["x"] == 5, pos())
    for _ in range(6): B.press("ArrowLeft")
    check("hero stops at the tree wall (x=1 is leftmost walkable)", json.loads(pos())["x"] == 1, pos())


    check("map hides unreached gates by default", B.js("document.getElementById('ao-reveal').getAttribute('aria-pressed')") == "false")
    B.js("document.getElementById('ao-reveal').click()")
    check("Show the whole map toggle flips", B.js("document.getElementById('ao-reveal').getAttribute('aria-pressed')") == "true")
    B.js("document.getElementById('ao-reveal').click()")

    # --- a veiled gate refuses Enter ---
    B.js("localStorage.clear()"); B.go(base + "index.html")
    for k, n in (("ArrowUp", 2), ("ArrowRight", 14), ("ArrowUp", 4), ("ArrowRight", 1)):
        for _ in range(n): B.press(k, 0.08)
    B.press("Enter", 1.2)
    check("Enter on a veiled gate stays on the map", B.js("location.pathname").endswith("index.html") or B.js("location.pathname") == "/", B.js("location.pathname"))
    # --- walk to the Crypt from Basecamp: reload resets to start (3,8) ---
    B.go(base + "index.html"); B.js("document.getElementById('ao-reveal').click()")
    for k, n in (("ArrowUp", 2), ("ArrowRight", 14), ("ArrowUp", 4), ("ArrowRight", 1)):
        for _ in range(n): B.press(k, 0.08)
    check("hero reaches the Crypt gate (18,2)", pos() == '{"x":18,"y":2}', pos())
    B.press("Enter", 1.2)
    check("Enter on the open gate opens its quest", B.js("location.pathname").endswith("save-point.html"), B.js("location.pathname"))
    # --- quest scoring, on fixture-choice (4 choice questions; "Qn right" is correct, "Qn wrong" is not) ---
    FC = base + "fixture-choice.html"
    # A partly right run (only round 1 right first time) still clears the quest, with XP in proportion and a result line on the Blight scale.
    B.js("localStorage.clear()"); B.go(FC)
    B.click_text("Q1 right"); B.click_text("Next")
    for n in (2, 3, 4): B.click_text(f"Q{n} wrong"); B.click_text(f"Q{n} right"); B.click_text("Next" if n < 4 else "See result")
    res = B.js("document.querySelector('[data-ao-test]').textContent")
    check("a partly right run clears the quest with XP in proportion and says how far the Blight receded", "scratched" in res and "25%" in res and B.js("!!AO.state.passed['fixture-choice']") and B.js("AO.state.xp") == 125, res + " xp=" + str(B.js("AO.state.xp")))
    # A learner who cannot answer a question can move on: Next Question appears after a wrong try and the score stays at zero.
    B.js("localStorage.clear()"); B.go(FC)
    check("before any answer Next Question is hidden", B.js("[...document.querySelectorAll('button')].filter(b=>b.textContent.includes('Next')).every(b=>getComputedStyle(b).display==='none')"))
    B.click_text("Q1 wrong")
    check("wrong answer shows its misconception", "Misconception 1" in B.js("document.querySelector('.ao-fb').textContent"))
    B.click_text("Next")
    check("Next Question after a wrong try moves on to round 2 without solving round 1, and the score stays at zero", "Round 2 of" in B.js("document.querySelector('[data-ao-test]').textContent") and B.js("AO.state.xp") == 0, B.js("document.querySelector('[data-ao-test]').textContent")[:120])
    B.js("localStorage.clear()"); B.go(FC)
    B.click_text("Q1 wrong"); B.click_text("Q1 right")
    check("correct answer still explains why the others are wrong", B.js("!!document.querySelector('.ao-why') && document.querySelector('.ao-why').textContent.includes('Misconception 1')"))
    check("after a wrong try the Reasoning drop-down is open", B.js("document.querySelector('.ao-why summary').textContent") == "Reasoning" and B.js("document.querySelector('.ao-why').open") is True)
    check("the question button says Next Question", B.js("document.querySelector('.ao-next-btn').textContent").startswith("Next Question"))
    B.click_text("Next")
    for n in (2, 3, 4): B.click_text(f"Q{n} wrong"); B.click_text(f"Q{n} right"); B.click_text("Next" if n < 4 else "See result")
    res = B.js("document.querySelector('[data-ao-test]').textContent")
    check("a run with nothing right first time leaves the Blight unscathed and the quest uncleared", "remains unscathed" in res and "Fight again" in res and not B.js("!!AO.state.passed['fixture-choice']"), res)
    B.click_text("Fight again")
    B.click_text("Q1 right")
    check("a correct first try leaves the Reasoning drop-down closed", B.js("document.querySelector('.ao-why summary').textContent") == "Reasoning" and B.js("document.querySelector('.ao-why').open") is False)
    check("XP rises while answering, before the quest is cleared", B.js("AO.state.xp") > 0 and not B.js("!!AO.state.passed['fixture-choice']"), B.js("AO.state.xp"))
    B.click_text("Next")
    for n in (2, 3, 4): B.click_text(f"Q{n} right"); B.click_text("Next" if n < 4 else "See result")
    res = B.js("document.querySelector('[data-ao-test]').textContent")
    check("a fully correct run has no bracketed text, passes and awards the full XP", "100% right first time." in res and "(" not in res.split("100% right first time.")[1].split("Quest XP")[0] and B.js("AO.state.xp") == 500 and B.js("!!AO.state.passed['fixture-choice']"), res + " xp=" + str(B.js("AO.state.xp")))
    # Later checks need one real cleared quest and 500 XP: record it directly.
    B.js("localStorage.clear()"); B.go(base + "zones/safe-editing/save-point.html"); B.js("AO.pass('safe-editing-save-point', 500)"); B.go(base + "zones/safe-editing/save-point.html")
    B.press("m", 1.0)
    check("M key returns to the map from a quest page", B.js("location.pathname").endswith("index.html") or B.js("location.pathname") == "/", B.js("location.pathname"))
    check("Map button is the first HUD item", B.js("document.querySelector('#ao-hud').firstElementChild.textContent.includes('Start Here')"))
    B.cmd("Emulation.setDeviceMetricsOverride", width=320, height=600, deviceScaleFactor=1, mobile=True); B.go(B.js("location.href")); import time; time.sleep(0.5)
    HUDW = "(() => { const h=document.getElementById('ao-hud').getBoundingClientRect(); return JSON.stringify({sw:document.documentElement.scrollWidth, iw:innerWidth, over:[...document.querySelectorAll('#ao-hud button, #ao-hud a, #ao-hud span')].filter(e=>{const r=e.getBoundingClientRect(); return r.width>0 && (r.right>h.right+0.5||r.left<h.left-0.5)}).length}) })()"
    hw = json.loads(B.js(HUDW))
    check("HUD fits a 320px phone without sideways scroll or overflow", hw["sw"] <= hw["iw"] and hw["over"] == 0, str(hw))
    rep = json.loads(B.js("(() => { const a=document.getElementById('ao-report'); if(!a) return '{}'; const r=a.getBoundingClientRect(); return JSON.stringify({href:a.href, right:r.right, iw:innerWidth, w:r.width}) })()"))
    check("Report an issue link prefills the page URL and fits a 320px phone", "issues/new" in rep.get("href", "") and "body=Page%3A%20http" in rep.get("href", "") and rep.get("w", 0) > 0 and rep.get("right", 999) <= rep.get("iw", 0) + 0.5, str(rep))
    B.cmd("Emulation.setDeviceMetricsOverride", width=1280, height=900, deviceScaleFactor=1, mobile=False)
    # --- path graph: shared helper loads, finale starts locked, next quest follows the trunk ---
    B.go(base + "index.html", 1.0)
    check("path graph loads and the finale gate starts locked", B.js("AO.path.load().then(() => AO.path.finaleUnlocked() === false && AO.path.quest('final-review-review-a-messy-session').branch === 'finale')") is True)
    check("next quest follows the trunk, not zones.yml order", B.js("AO.path.load().then(() => AO.path.nextQuest().id)") == "worries-name-the-fears", B.js("AO.path.load().then(() => AO.path.nextQuest().id)"))
    # Three progress states, injected in the page only (restored afterwards, never saved).
    probe = """AO.path.load().then(G => {
      const old = AO.state.passed, rule = G.finale.requires.branches, f = G.finale.id;
      const build = (nb, withFinale) => { const p = {}; G.trunk_order.forEach(id => p[id] = true);
        rule.of.slice(0, nb).forEach(b => Object.keys(G.quests).forEach(id => { const q = G.quests[id]; if (q.branch === b && !q.optional) p[id] = true; }));
        if (withFinale) p[f] = true; return p; };
      const run = (nb, wf) => { AO.state.passed = build(nb, wf); const n = AO.path.nextQuest();
        return { unlocked: AO.path.finaleUnlocked(), next: n && n.id, nextBranch: n && G.quests[n.id] && G.quests[n.id].branch }; };
      const out = { f: f, short: run(rule.any - 1, false), full: run(rule.any, false), done: run(rule.any, true) };
      AO.state.passed = old; return JSON.stringify(out); })"""
    st = json.loads(B.js(probe))
    check("finale stays locked with the trunk and one branch too few", st["short"]["unlocked"] is False and st["short"]["next"] != st["f"], json.dumps(st["short"]))
    check("trunk plus the needed branches unlocks the finale and points to it", st["full"]["unlocked"] is True and st["full"]["next"] == st["f"], json.dumps(st["full"]))
    check("after the finale the next quest returns to a branch", st["done"]["next"] not in (None, st["f"]) and st["done"]["nextBranch"] not in ("trunk", "finale"), json.dumps(st["done"]))
    B.go(base + "zones/checking-output/boss-review-large-output.html", 1.0)
    check("boss fight shows a name and HP bar", B.js("!!document.querySelector('.ao-boss progress')") and "Wall of Output" in B.js("document.querySelector('.ao-boss').textContent"))
    check("Wall portrait loads and shows full health", B.js("(()=>{const i=document.querySelector('img.ao-boss-img');return !!i && i.complete && i.naturalWidth>0 && /boss-wall\\.png$/.test(i.getAttribute('src'))})()"))
    boss_state = B.js("AO.exportCode()")
    boss_q = json.loads(B.js("fetch('/assets/data/checking-output-boss-review-large-output.json').then(r=>r.json()).then(b=>JSON.stringify(b.questions[0]))"))
    B.click_text(next(o["text"] for o in boss_q["options"] if o.get("correct")))
    check("first correct hit keeps the full-health Wall portrait", B.js("/boss-wall\\.png$/.test(document.querySelector('img.ao-boss-img').getAttribute('src'))"))
    B.js("AO.importCode(%s)" % json.dumps(boss_state))
    B.go(base + "index.html", 1.0)
    check("front page has the four persona tabs", B.js("(()=>{const t=[...document.querySelectorAll('.panel-tabset .nav-link')].map(e=>e.textContent.trim());return ['Quartermaster Aris','Diviner Ilsa','Artificer Bob','Archivist Elowen'].every(n=>t.includes(n))})()"))
    B.js("[...document.querySelectorAll('.panel-tabset .nav-link')].find(e=>e.textContent.trim()==='Diviner Ilsa').click()")
    B.go(base + "zones/agents-and-models/choose-what-to-hand-over.html", 1.0)
    check("persona choice carries to a later page", B.js("[...document.querySelectorAll('.panel-tabset .nav-link.active')].map(e=>e.textContent.trim()).includes('Diviner Ilsa')"))
    B.js("localStorage.setItem('quarto-persistent-tabsets-data', JSON.stringify({persona:'Diviner'}))")
    B.go(base + "index.html", 1.0)
    check("a saved persona tab that no longer exists still leaves one tab selected and its pane visible", B.js("document.querySelectorAll('.panel-tabset .nav-link.active').length===1 && [...document.querySelectorAll('.panel-tabset .tab-pane')].some(e=>e.offsetHeight>0)"))
    B.js("localStorage.removeItem('quarto-persistent-tabsets-data')")
    B.go(base + "zones/agents-and-models/script-model-or-llm.html", 1.0)
    check("story key sits under the story block", B.js("(()=>{const s=document.querySelector('.ao-story');return !!s && !!s.nextElementSibling && s.nextElementSibling.classList.contains('ao-storykey') && s.nextElementSibling.textContent.includes('Astral')})()"))
    # --- Continue block: Next button follows the path, Related links sit apart ---
    B.go(base + "zones/worries/name-the-fears.html", 1.5)
    check("Continue block labels the link Next lesson", B.js("(document.querySelector('.ao-nextsteps [rel=next]')||{}).textContent||''").startswith("Next lesson:"))
    check("Continue block offers Next to the following quest", B.js("(document.querySelector('.ao-nextsteps [rel=next]')||{}).href||''").endswith("script-model-or-llm.html"), B.js("(document.querySelector('.ao-nextsteps [rel=next]')||{}).href||''"))
    saved_state = B.js("AO.exportCode()"); B.js("localStorage.clear()"); B.go(base + "zones/worries/name-the-fears.html", 1.5)
    check("uncleared quest says so and links to its Battle", B.js("(document.querySelector('.ao-nextsteps .ao-uncleared a')||{}).getAttribute('href')") == "#ao-battle" and B.js("!!document.getElementById('ao-battle')"))
    B.js("AO.pass('worries-name-the-fears', 0)"); B.go(base + "zones/worries/name-the-fears.html", 1.5)
    check("cleared quest has no uncleared notice", B.js("!document.querySelector('.ao-nextsteps .ao-uncleared')"))
    B.js("AO.importCode(%s)" % json.dumps(saved_state)); B.go(base + "zones/worries/name-the-fears.html", 1.5)
    check("Related lessons list is separate from the Continue block", B.js("!!document.querySelector('.ao-related') && !document.querySelector('.ao-nextsteps').contains(document.querySelector('.ao-related'))"))
    # --- quest log ---
    open0 = B.js("document.getElementById('ao-logbtn').getAttribute('aria-expanded')")
    B.click_text("Quest Log"); open1 = B.js("document.getElementById('ao-logbtn').getAttribute('aria-expanded')")
    check("quest log toggles", open0 != open1, f"{open0}->{open1}")
    B.click_text("Quest Log")
    check("quest log shows cleared quest and story", "✔" in B.js("document.getElementById('ao-log').textContent") and "Save Point" in B.js("document.getElementById('ao-log').textContent"))
    # --- touch: the log has its own close button; the map has on-screen controls ---
    B.js("AO.state.prefs.log = true; AO.save()"); B.go(base + "index.html", 1.5)
    check("quest log has a close button", B.js("!!document.querySelector('#ao-log .ao-log-close')"))
    B.js("document.querySelector('#ao-log .ao-log-close').click()")
    check("close button hides the quest log", B.js("document.getElementById('ao-log').hidden") is True)
    moved = B.js("(function () { var seen = false; ['up','down','left','right'].forEach(function (d) { var a = JSON.stringify(AO.debug.pos()); document.querySelector('[data-ao-move=' + d + ']').click(); if (a !== JSON.stringify(AO.debug.pos())) seen = true; }); return seen; })()")
    check("map has on-screen controls", B.js("document.querySelectorAll('[data-ao-move]').length") == 5)
    check("on-screen buttons move the hero", moved is True)
    B.js("AO.state.prefs.log = false; AO.save()"); B.go(base + "zones/worries/name-the-fears.html", 1.5)
    # --- save/load round trip ---
    code = B.js("AO.exportCode()"); B.js("localStorage.clear()"); B.go(base + "index.html")
    check("fresh state has no XP", B.js("AO.state.xp") == 0)
    B.js("AO.importCode(%s)" % json.dumps(code))
    check("save code round-trips", B.js("AO.state.xp") == 500)
    # --- honour item: bonus XP once, no farming; character sheet renders ---
    B.js("localStorage.clear()"); B.go(base + "zones/instructions-skills-and-hooks/write-an-instructions-file.html", 1.0)
    B.js("document.querySelector('.ao-honour input').click()")
    xp1 = B.js("AO.state.xp"); B.js("document.querySelector('.ao-honour input').click()"); B.js("document.querySelector('.ao-honour input').click()")
    check("honour item gives bonus XP exactly once", xp1 == 150 and B.js("AO.state.xp") == 150, f"{xp1}/{B.js('AO.state.xp')}")
    B.go(base + "character.html", 1.0)
    check("character sheet shows skill tree, wards and level", all(B.js("document.getElementById('ao-character').textContent.includes(%s)" % json.dumps(t)) for t in ("Skill tree", "Wards", "Rank")))
    check("skill tree has a leaf per open quest", B.js("document.querySelectorAll('.ao-tree circle').length") >= 15, B.js("document.querySelectorAll('.ao-tree circle').length"))
    check("skill tree nodes are links; fresh tree has a ready node and locked nodes", B.js("document.querySelectorAll('.ao-tree a.ao-node[href]').length") >= 40 and B.js("document.querySelectorAll('.ao-tree .st-ready').length") >= 1 and B.js("document.querySelectorAll('.ao-tree .st-locked').length") >= 10, B.js("document.querySelectorAll('.ao-tree a.ao-node').length"))
    B.js("AO.pass('worries-name-the-fears', 0)"); B.go(base + "character.html", 1.0)
    check("skill tree marks a cleared quest with a tick and its count", B.js("document.querySelectorAll('.ao-tree .on .ao-tick').length") == 1 and B.js("document.querySelector('.ao-tree').getAttribute('aria-label')").startswith("Skill tree: 1 of"), B.js("document.querySelector('.ao-tree').getAttribute('aria-label')"))
    B.js("AO.pass('agents-and-models-script-model-or-llm', 0)")   # same gate as Choose What to Hand Over, so one cleared quest folds
    B.go(base + "zones/agents-and-models/choose-what-to-hand-over.html", 1.5)
    check("quest page lists its location with cleared quests folded and one next quest marked", B.js("!!document.querySelector('.ao-here-done')") and B.js("document.querySelectorAll('.ao-here-next').length") <= 1 and B.js("document.querySelector('.ao-nextsteps').textContent.includes('In this location')"), B.js("document.querySelector('.ao-nextsteps').textContent.slice(0, 200)"))
    check("location minimap draws one linked node per quest of the gate, with NEXT or HERE text", B.js("document.querySelectorAll('.ao-minimap svg a').length") == 7 and B.js("!!document.querySelector('.ao-minimap svg a[aria-current=page]')") and B.js("document.querySelector('.ao-minimap svg').getAttribute('aria-labelledby')") is not None and B.js("!!document.querySelector('.ao-here-text')"), B.js("document.querySelectorAll('.ao-minimap svg a').length"))
    B.js("localStorage.clear()"); B.go(base + "index.html", 1.5)
    check("home zone list shows n of m cleared per zone", B.js("document.querySelectorAll('.ao-zone-progress').length") >= 8 and "0 of 1 cleared" in B.js("document.querySelector('.ao-zone-progress').textContent"), B.js("document.querySelector('.ao-zone-progress') && document.querySelector('.ao-zone-progress').textContent"))
    # --- other question types ---
    B.js("localStorage.clear()"); B.go(base + "fixture.html")
    if B.js("[...document.querySelectorAll('ol li')].map(l=>l.firstChild.textContent.trim()).join(',')") == "one,two,three":
        B.js("document.querySelectorAll('ol li')[0].querySelectorAll('button')[1].click()")   # shuffle happened to be correct: break it
    B.click_text("Check order"); check("order: wrong order explains", "doesn’t" in B.js("document.querySelector('.ao-fb').textContent") or "not right" in B.js("document.querySelector('.ao-fb').textContent") or "goes second" in B.js("document.querySelector('.ao-fb').textContent"), B.js("document.querySelector('.ao-fb').textContent"))
    check("order: a wrong first check gives partial credit when some items sit in place", B.js("(()=>{const cur=[...document.querySelectorAll('ol li')].map(l=>l.firstChild.textContent.trim());const n=cur.filter((t,i)=>t===['one','two','three'][i]).length;const fb=document.querySelector('.ao-fb').textContent;return n>0?fb.includes('Partly right'):!fb.includes('Partly right')})()"))
    # DOM reorder does not change the engine's array; drive the real buttons instead:
    for _ in range(10):
        txt = B.js("[...document.querySelectorAll('ol li')].map(l=>l.firstChild.textContent.trim()).join(',')")
        if txt == "one,two,three": break
        want = ["one", "two", "three"]; cur = txt.split(",")
        i = next(i for i in range(3) if cur[i] != want[i]); j = cur.index(want[i])
        B.js(f"document.querySelectorAll('ol li')[{j}].querySelectorAll('button')[0].click()")
    B.click_text("Check order"); ok = B.click_text("Next")
    check("order: correct order accepted (not first try)", ok)
    B.js("[...document.querySelectorAll('select')].forEach(s=>{s.value='deny'; })")   # rm is in the right bin, ls is not
    B.click_text("Check sorting")
    check("sort: wrong bins show misconceptions", "ls only reads" in B.js("document.querySelector('.ao-fb').textContent"))
    check("sort: one of two bins right gives partial credit", "Partly right: 50%" in B.js("document.querySelector('.ao-fb').textContent"), B.js("document.querySelector('.ao-fb').textContent"))
    B.js("[...document.querySelectorAll('select')].forEach(s=>{s.value=s.getAttribute('aria-label').includes('rm')?'deny':'allow'; })")
    B.click_text("Check sorting"); B.click_text("Next")
    B.click_text("1"); check("faulty-line: fine line explained", "fine" in B.js("document.querySelector('.ao-fb').textContent"))
    B.click_text("2"); B.click_text("Next")
    B.js("[...document.querySelectorAll('select')].forEach(s=>{s.value=s.getAttribute('aria-label').includes('a')&&!s.getAttribute('aria-label').includes('b')?'B':'A'; })")
    B.click_text("Check matches")
    check("match: wrong pair shows its misconception", "a is A" in B.js("document.querySelector('.ao-fb').textContent"), B.js("document.querySelector('.ao-fb').textContent"))
    # --- progress along the trunk: sidebar counts and the map pointer follow saved progress (issue 6) ---
    W = json.loads(B.js("fetch('/assets/data/world.json').then(r=>r.json()).then(w=>JSON.stringify(w))"))
    trunk, nodes = W["graph"]["trunk_order"], W["graph"]["quests"]
    # --- smoke test: a real bank answers through its real page. The answer is read from the bank, never written here. ---
    for qid in trunk:
        bank = json.loads(B.js("fetch('/assets/data/%s.json').then(r=>r.json()).then(b=>JSON.stringify(b))" % qid))
        if bank["questions"][0]["type"] == "choice": break
    else: qid = None
    check("a trunk quest opens with a choice question for the smoke test", qid is not None)
    if qid:
        right = next(o["text"] for o in bank["questions"][0]["options"] if o.get("correct"))
        B.js("localStorage.clear()"); B.go(base + nodes[qid]["page"], 1.0)
        B.click_text(right)
        check("real quest page: the bank's correct answer is accepted and explained (" + qid + ")", B.js("(()=>{const f=document.querySelector('.ao-fb');return !!f && f.classList.contains('ok') && f.textContent.includes('Correct')})()"), B.js("(document.querySelector('.ao-fb')||{}).textContent"))
    for idx in (0, 3, 4, trunk.index("prompts-and-context-tokens-not-letters"), len(trunk) - 1):
        done = trunk[:idx]
        B.js("localStorage.clear()"); B.go(base + "index.html", 0.6)
        B.js("%s.forEach(id => AO.state.passed[id] = true); AO.save()" % json.dumps(done))
        B.go(base + "index.html", 1.0)
        want_gate = W["gates"][nodes[trunk[idx]]["gate"]]
        pointer = B.js("document.getElementById('ao-next').textContent")
        check("trunk step %d: map points to %s and the gate is open" % (idx, want_gate["name"]), want_gate["name"] in pointer and want_gate["status"] == "open", pointer)
        summaries = B.js("[...document.querySelectorAll('#ao-log details > summary')].map(s => s.textContent)")
        wrong = []
        for g in W["gates"].values():
            qs = [q["id"] for q in g.get("quests", [])]
            if not qs or W["graph"]["finale"]["id"] in qs: continue      # the finale gate is locked by its own rule
            req = [q for q in qs if not nodes[q].get("optional")]
            n = sum(q in done for q in qs)
            suffix = " ✔" if req and all(q in done for q in req) else (" (%d/%d cleared)" % (n, len(qs)) if n else "")
            if g["name"] + suffix not in summaries: wrong.append((g["name"], suffix.strip(), [t for t in summaries if t.startswith(g["name"])]))
        check("trunk step %d: every sidebar location count matches saved progress" % idx, not wrong, wrong)
    # --- overview page: one card per quest, grouped, each with a summary; one labelled figure; start button ---
    B.js("localStorage.clear()"); B.go(base + "overview.html", 1.5)
    cards = B.js("document.querySelectorAll('ul[data-ao-group] li').length")
    check("overview shows one card with a summary for every quest", cards == len(W["graph"]["quests"]) and B.js("[...document.querySelectorAll('ul[data-ao-group] li')].every(l=>l.querySelector('a') && l.querySelector('p').textContent.length>40)"), cards)
    check("overview groups are all filled", B.js("[...document.querySelectorAll('ul[data-ao-group]')].every(u=>u.children.length>0)"))
    check("overview has one labelled figure and a start button", B.js("document.querySelectorAll('figure.ao-fig svg[role=img][aria-labelledby]').length") == 1 and B.js("!!document.querySelector('#ao-start-next a')"))
    # --- read aloud: speaks the story and the lesson, skips code, tests and Lore (speech is stubbed) ---
    B.js("localStorage.clear()"); B.go(base + "zones/prompts-and-context/where-machines-fail.html", 1.0)
    check("read aloud button is on a quest page", B.js("!!document.querySelector('.ao-readbar .ao-read-play')"))
    B.js("""window.__said = []; const s = window.speechSynthesis;
      s.speak = u => { window.__said.push(u.text); setTimeout(() => u.onend && u.onend(), 0); }; s.cancel = () => {};
      document.querySelector('.ao-read-play').click()""")
    time.sleep(1.5)
    said = B.js("window.__said.join(' ')") or ""
    check("read aloud speaks the story and the lesson", "boaster" in said and "Where a model fails" in said, said[:120])
    check("read aloud skips code, the test, Lore and Related lessons", "grep -o n" not in said and "Lost in the Middle" not in said and "Spot Hallucinations" not in said and "Related lessons" not in said and "Further reading" not in said, said[-200:])
    check("read aloud offers a voice choice or hides it when the browser has none", B.js("!!document.querySelector('.ao-read-voice')") and B.js("(document.querySelector('.ao-read-voice').options.length > 0) === !document.querySelector('.ao-read-voice').hidden"))
    B.js("localStorage.clear()"); B.go(base + "index.html", 1.0)
    B.js("""window.__said = []; const s = window.speechSynthesis;
      s.speak = u => { window.__said.push(u.text); setTimeout(() => u.onend && u.onend(), 0); }; s.cancel = () => {};
      document.querySelector('.ao-read-play').click()""")
    time.sleep(1.5)
    said = B.js("window.__said.join(' ')") or ""
    check("landing page narrates the welcome and the story, and skips the map controls", "This is the start" in said and "Gaia" in said and "Text-only list" not in said and "Overview (what the course teaches" not in said and "Walk up" not in said, said[-250:])
    check("read aloud ends back at idle", B.js("document.querySelector('.ao-read-play').textContent") == "Narrate this")
finally:
    B.close(); srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)

took = time.time() - START
print(f"\n{len(fails)} failure(s); {took:.0f}s for the browser run (budget {BUDGET}s)")
if took > BUDGET: print(f"WARN  e2e is over its {BUDGET}s budget: run the e2e review in REVIEW.md")
sys.exit(1 if fails else 0)
