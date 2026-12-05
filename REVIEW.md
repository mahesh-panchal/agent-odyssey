# Review tactics

Living document. Update the tactics and the changelog whenever the build gains something new to review.

## Tiers (run in this order; cheap first)
1. **Build + validate**: `pixi run render` (bank validation fails the build on missing misconception text, bad bins, etc.).
2. **Behaviour**: `pixi run e2e` drives the built site with real key events (map walking, gates, quest scoring, every
   question type, quest log, save/load). Add a check here whenever a feature is added or a bug is fixed.
3. **Facts** (content quests; review these first): see Fact check below.
4. **Jargon**: see Jargon check below.
5. **Visual** (last): `pixi run shots` writes screenshots to `.shots/`. A fresh reviewer agent sees only the images and
   the checklist below (not the author's conclusions), so it is not anchored on what the author meant.
6. **Human review**: the team lead reads quests for tone and for what the team's own policies actually say.

## Fact check
- Every command, flag and config key traces to `research/*.md` with a source URL and read date, or is marked UNCONFIRMED.
  Facts come from official docs in `research/`, not from third-party material.
- The quest's "last verified" badge must match the research file.
- Labels:
  - "Verified: ran ..." only if the command was actually run.
  - Read from docs only: "Last verified (docs, not run): <tool> <version> on <date>".
  - Inference or experience: "General practice".
  - Anything unread: "Not checked:".

## Jargon check
- Every term of art is glossed at first use in the quest, or points to the Know Your Gear glossary
  (`zones/agents-and-models/know-your-tools.qmd`).

## Ambiguity check
Run in this order. Each step catches wording that a reader could take two ways.
1. `pixi run ambiguity` flags dangling pointers ("as above"), an unanchored "This means", two senses of one word on a page (lists in `tools/ambiguity.yml`), metaphors with no literal meaning and acronyms with no expansion. A hit means "read once for two meanings". Fix the page or tune `tools/ambiguity.yml`.
2. `pixi run matchscore --require` scores matching questions for overlapping wording.
3. `pixi run reviewpack paraphrase QUEST` writes numbered paragraphs. Give `.review/<zone>-<slug>/paraphrase.md` to a fresh agent with no other context. Rewrite any paragraph it paraphrases wrongly, reads two ways or cannot define a word in.
4. `pixi run reviewpack blind QUEST` writes `blind.md` and a separate `key.json`. Give only `blind.md` to two or more independent reviewers and save each JSON reply. Then `pixi run reviewpack compare .review/<zone>-<slug>/key.json reply1.json reply2.json`. Any question a careful reviewer answers differently from the key is ambiguous or mis-keyed.
5. `pixi run reviewpack defend QUEST` writes one prompt per wrong option. A wrong option that a reviewer can defend as correct needs rewording.

A reviewer who has seen the draft, the key or the bank does not count.

## Stale-test check
Run `pixi run stale` after any change to a lesson page, a test bank, an exercise or a research file.
1. It lists each quest whose page changed after its test bank, and each quest whose named exercise files changed after the page. Git dates both.
2. For each quest listed, re-read every question against the new page text and re-run the exercise. Check that the answer key, the output shown and the commands still match. Update whichever is out of date in the same commit.
3. Record the re-check with `pixi run stale --ack zone/slug`. The warning stays cleared until that page changes again. Never run `--ack-all` unless every quest was re-checked.
4. `pixi run dated` covers vendor facts that age with time. A bank question or hands-on step that quotes a version, limit, price or default is stale when its research file is older than the limit, so re-check it when `dated` warns.
5. `pixi run stale --require` fails on any quest left unchecked. Use it before a release.

## E2E rules
- e2e tests never click or match lesson text. Scoring, XP and result-line checks use `fixture.html` and `fixture-choice.html` (`tools/fixture.py`). The one real-content check reads its answer from the bank.
- Facts a file can prove (a page has a test, an image exists, an exercise file is published) belong in `tools/sitecheck.py`, which needs no browser.
- `pixi run sitecheck` fails if `tools/e2e.py` clicks text that appears in a real bank.

### Periodic e2e review
Run it before each release, after any batch of new quests or features, and whenever `pixi run e2e` prints the over-budget warning (the browser run budget is 60 seconds, set in `tools/e2e.py`). Last done 2026-12-05: 103s to 31s.
1. Time it: `pixi run python tools/e2e.py` prints the browser-run seconds. A run over budget needs cuts, not a bigger budget.
2. List what loops over quests or pages in the browser. Anything that visits every quest belongs in `tools/sitecheck.py`.
3. For each check, ask which tool already proves it: `pixi run banks` (bank shape), `sitecheck` (files and pages), `render` (pages build), `matchscore` and the lints. A check another tool covers is deleted.
4. Look for duplicates: two checks asserting the same behaviour in different states, or a check with no assertion.
5. Confirm no check depends on lesson text. `sitecheck` enforces it for clicks. Also read for matches on page text in `B.js` expressions.
6. Check that every new feature since the last review has one e2e check, and no feature has three.
7. Replace fixed sleeps with `B.go` polling. Keep `time.sleep` only where a key press needs a short delay.
8. Record the date and the new timing in this section.

## Lore check
- Every quest ends with a Lore block (2-8 items; format in `CONTRIBUTING.md`).
- Every link must appear in a `research/*.md` file (`research/lore-extra*.md` hold the expanded or maintainer-supplied ones).
- `pixi run lore --require` must report 0 problems. (The `lore` task already passes `--require`.) Warnings about repeated
  Why-read text mean: write quest-specific lines.
- Why-read lines are in our words, not copied.

## Third-party material
Ideas only: own words, credited, never copied.
- aihero.dev (Matt Pocock): topic list only; link out as further reading.
- GitHub Blog skills article (Andrea Griffiths): see `research/skills-portability.md`.
- claude.dev (Addy Osmani): claims are labelled secondary; confirm against official docs before use.

## Cloud rule
- Cloud agent sessions are for scripts and docs only. Never teach or run data analysis in one.
- No real or controlled data in a cloud repo.

## Visual checklist (for the reviewer)
- Is it obvious where to go and what to do within 5 seconds? Is the next step visible?
- Is any text clipped, overlapped by another element, or too small/low-contrast to read?
- Does the layout hold at 1400px and 600px wide? No horizontal scroll, no panel covering content.
- Do open, locked and cleared states look different without relying on colour alone?
- Does the art read as one consistent style? Anything confusing or ugly?

## Behaviour checklist (author)
- Keyboard-only path works for every interaction; arrows never fire while focus is in a widget.
- Wrong answers explain the misconception; scoring counts first-try only; retries reshuffle.
- State survives reload, export/import round-trips, and a missing/blocked localStorage does not break the page.

## Lessons that changed the tactics
- The first reviewer saw screenshots taken *before* new content landed. Always run `pixi run shots` immediately before a
  review (it re-renders first), and tell the reviewer which build it is looking at.
- A reviewer only sees states you photograph. `shots.py` now covers a fresh map, a mid-game (cleared) map, every
  question type, and narrow widths. Add a shot whenever a new visual state or question type appears.
- Reviewers judge what is visible, not behaviour. Behaviour (keys, scoring, save/load, every quest page loading) belongs in
  `pixi run e2e`. The first reviewer's most useful findings were about clarity (where do I go next?), so keep the
  "5 seconds" question in the checklist.
- Facts: where a claim can be run locally (e.g. `git restore .`), run it and say so in the badge ("Verified: ran...").
  Where it can only be read from docs, the badge says "docs, not run".

- Check that screenshots show the state their filename claims. Round 2's "wrong answer" shot clicked a random option and
  captured a correct one; the reviewer caught it. `shots.py` now clicks a known-wrong option and scrolls the quiz into view.
- Form controls need their own styling pass: unstyled `<select>`s rendered black-on-dark and were only spotted by looking
  at a screenshot of a sorting question.

- Bare fixture pages lack the site theme, so some defects (like a visible hidden button) only exist in the fixture. When a
  shot looks wrong, check it against the real page before fixing the site.
- Exercise data must be run, not assumed: the Maze's planted bug and the awk cross-check were executed and their real
  output is what the page shows.

- Review process (2026-11-17): review order is facts, jargon, then visual; added Lore, third-party and cloud checks; label rules restated.

## Changelog
- v1 (slice): tiers 1-3 added; e2e covers map, gates, quest scoring, 5 question types, quest log, save/load.
- v2: shots cover states and widths; e2e smoke-checks every quest page; Kennel and Crypt quests carry fact badges;
  cleared/open/locked map states reviewed.
- v3: second reviewer round fixed START/NEXT/CLEARED map labels, removed the key-hint toast, made the quest-log 'Now' follow
  the page, and styled feedback and form controls.
- v4: review items closed (explain text, HUD alignment, per-type shots). Sequence Maze added with a boss; e2e checks boss HUD
  and that exercise files are published. Next review round should look at the Maze pages and the boss in shots.
- v5: Basecamp, Forest, Reef, Crypt secrets quest, honour items, character sheet. Two independent reviewers (visual from
  screenshots; content from files). Fixed: stale-looking midgame shot state, honour label, secrets-page overclaims (env vars,
  local models), Claude Code-only claims scoped, distractor strawmen reduced in several banks, SVG label legibility.
  Still open: correct options tend to be longest/hedged across older banks; OpenCode docs describe V2 and the installed version
  was not checked; HUD companion/language selectors rely on Quarto tab sync only.
- v6: Map button first in the HUD, M/Esc returns to the map, correct answers now show why the others are wrong.
