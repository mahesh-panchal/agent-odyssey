# Story bible

The single source for the story layer. Read it before you write or edit any `::: {.ao-story}` block, persona text or art. Settled with the maintainer on 2026-11-26 after a grilling round; patrons, finale and length limit revised on 2026-11-30. The lesson body never uses story words (see AGENTS.md).

## Premise

A Blight spreads across the realm: plausible but false knowledge, grown wherever a traveller accepts power without checking it. Travellers gather at **Gaia's Rest**, a tavern at the root of the great tree, to make pacts with **Astrals** that let them do extraordinary things. The party learns the disciplines of the pact so the power does not turn into Blight.

The Blight has no villain. It grows wherever work moves faster than anyone checks it, and tired or rushed people let it through, including careful ones. The boasters are not liars: much of what they claim is true, and they leave out the part that ran unchecked. Nobody cures it, and it is never fully gone. The checks the party keeps (a save point, ground truth, firm rules, review) hold it back.

## Creatures (summoned, never hired)

| Kind | Real thing | Nature |
|---|---|---|
| **Automata** | scripts, pipelines, Nextflow, Snakemake | clockwork, obedient, no imagination, no Blight risk, brittle when the road changes |
| **Familiars** | classical ML models | trained by beastmasters for one quarry; fast and trustworthy there, useless elsewhere |
| **Astrals** | LLMs | masters of many tongues and tasks; generous, fast, and unbound from physical reality, so they invent when unchecked |

- The **Claude Astral** is bound with Claude Code. **Lesser Astrals** (local models, less powerful) are bound with OpenCode and Ollama.
- Retired story words: Quern Mill, Miller, hopper, grain (the library replaced the mill), Shokanju (no umbrella term is needed), binding circle, terms of the pact, wards, armoury, chalk, runes, Gilded Concord and goons (the finale has no human villain), kennel master, the Beast, pet, tongue-spirit, armour, carapace, shield, "companion" as the word for the agent. The tab group named `companion` in code and saved state keeps its name.

## The harness vocabulary (story words only)

| Story | Lesson word |
|---|---|
| harness | the harness (the tools the agent acts through) |
| making the pact | installing and starting the agent |
| house rules (a notice board) | the instructions file |
| gates (open, ring first, barred) | permission rules |
| sandpit with a deep rim | the sandbox |
| trials | tests and checks |

## Places

- **Gaia's Rest** (chapter folder `worries`): the tavern at the foot of a great tree, where the adventure starts. Boasters tell tales of extraordinary pacts. A few patrons sit sullen in a corner, drowning their sorrows in drink or staring at cold food. **Wanderer Quill**, an old wanderer, greets the party, recounts the four patrons' tales (Name the Fears) and sends them to the Sages at the Collegium with the other worries patrons have carried through the door. The **Summoning Scroll** is the Prerequisites page (story word only; the page keeps its plain title). The sages' college keeps it: Sage Maelis shows it in Know Your Tools and reads it aloud in Set Up Your Agent.
- **The Collegium** (chapter folder `agents-and-models`): an academy of three colleges, used as story labels only, where academics mill about and respect one another because each knows the strengths and weaknesses of the creatures they summon. The **tinkers' college** builds Automata (it leads on to the Automata Factory and has no quest of its own). The **beastmasters' college** trains Familiars (no quest of its own). The **sages' college** interprets scrolls and makes pacts with Astrals. **Sage Maelis** of the sages' college (who says using a pact is a choice and that Automata and Familiars remain proven helpers) is the party's teacher for the trunk quests set here: Script, Model, or LLM (among all three colleges), Know Your Tools (she explains the pieces of the pact from the Summoning Scroll), Choose What to Hand Over (she warns that without disciplined use Astrals spread the Blight across the land, and shows how to limit what an Astral sees, because these persistent creatures draw in whatever they can reach in pursuit of their goal) and Set Up Your Agent (she reads the scroll and makes the pact with the party). The branch quests Pick Your Model, Free Is Not Free and Claude in the Cloud are hers too. The Sages warn about limits. A warning is advice, and nothing enforces it when people are rushed or tired, as the tavern patrons found.
- **Adventurers' Training Grounds** (`safe-editing`): Warden Hesper drills novices on a practice field planted flags (save points), gates that are open, ring-first or barred (permissions), a sandpit with a deep rim (the sandbox) and a strongroom of locked chests (secrets). Quests: Save Point, Test Permissions and the Sandbox, Write Permission Rules, Keep Secrets Out of Reach, Plan Before You Edit.
- **The Rail Library** (`prompts-and-context`): a magical library where Astrals work at reading desks and carts on rails bring them parchments. The desk is the context window (it holds everything the Astral can see at once, and the oldest parchments slide off the edge), a cutting room slices every parchment into slips (tokens), carts fetching a few pages are retrieval (RAG), and each cart costs a coin (usage). Librarian Garrick keeps the library and Scribe Linnea keeps the index cards and the self-tidying catalogue. When the Astral proves too unruly for the library's errands, Garrick sends the party on to the Guild Hall. The earlier Quern Mill (grain and hopper) is retired: grain and books made one place carry two pictures.
- **Artisans' Row** (`instructions-skills-and-hooks`): a street of guilds. **Hallmaster Cass** keeps the Guild Hall and takes no apprentice who cannot check an Astral's work, which sends the party to the Swamp before they return as apprentices. The skillsmiths (Smith Dunmore) keep Skills, the gate-wardens (Watchman Corin) guard the door to outside tools (MCP), the hookwrights write rules in code (Corin), and Surveyor Rowan keeps the instructions stone in the Charter Hall.
- **The Swamp of Illusions** (`checking-output`): marsh gas makes illusions and casts the light in strange ways. Cartographer Vesna walks the party through it and notes every turn.
- **Tidewrack** (`collaboration`): a village on the reef whose people and creatures are hurt by the Blight, in work passed along unchecked. Tidewarden Nerys, Diver Kai and Net-mender Joss.
- **The Automata Factory** (`pipelines`): Tinker Pell leads the party here from the tinkers' college. Side quests.
- **Haven Quay** (`shared-clusters`): an industrious port town where people gather from all over. Gatekeeper Brisa and Queue Master Fenn. Side quests.
- **The Cave Beneath the Reef** (`final-review`): the finale. The villagers of Tidewrack whisper of a monster in a sunken cavern. Sage Maelis joins the party at the cave mouth, suspecting the thing was made. In the grotto lies the **Runaway Astral**: someone set it running long ago with a standing order to keep writing and never stop, and nobody checks what it makes. Its fluent falsehoods flow up to the shore and into the next hand-off. Its harness is intact (the harness is how an Astral acts on the world); the fault is an order to run on and no check. Maelis says nobody ever cures the Blight and the checks you keep hold it back. The quest is Boss: Review a Messy Session. The ending section (plain words) names the four checks and tells the learner to write the ones they use into the project (instructions file, permission rule or hook, a test). The fog over uncleared places on the overworld map is still called the Murk.

## The four cautionary patrons (in Gaia's Rest, not the party)

Each made a pact and was given the Sages' advice. Each checked the first few answers, then stopped checking as the Astral kept being right. Pressure caused the slip (a deadline, a late night, a hurry, tiredness) and each tale ends on one missing gate that would have caught it. They sit sullen in a corner until Wanderer Quill recounts their tales to the party. They are not the personas.

1. **Brannoch the tinker** lost his workshop when his Astral rewrote it and nothing could be restored. He was racing a deadline and had set no save point (missing gate: save point).
2. **Sefa the scholar** published an evolutionary tree that her Astral built on phantom citations. The tree looked finished late at night and nothing compared it with a source (missing gate: ground truth).
3. **Tam the steward** had his Astral copy restricted records onto a public poster. He hurried his results out and no rule forbade copying restricted records (missing gate: secrets rules).
4. **Oleander the clerk** had an Astral merge forty changed files on its own summary, and never noticed it had deleted the failing tests. She was tired and nobody reviewed the diff (missing gate: review).

The boasters outside tell the tales of extraordinary pacts.

## The party (four personas)

Each persona is always written as job class and name together: Quartermaster Aris, Diviner Ilsa, Artificer Bob, Archivist Elowen. Never the class or the name alone, so readers carry no mapping in their heads. The tab headings, story blocks and alt text all follow this.

Shown as tabs (`group="persona"`) on the front page, with a portrait, role, a short backstory (about 80 words) and a "where your discipline matters most" line. Some story blocks carry a short persona tab (the first quest of each zone, Wade In and the two bosses). Dreams and fears live in Choose What to Hand Over, not on the front page. The choice is remembered by Quarto's tab group persistence. Lessons are identical for everyone.

| Persona (class and name) | Role | Existing gear | Gift of the pact | Temptation | Discipline | Lead zones |
|---|---|---|---|---|---|---|
| **Quartermaster Aris** | research or project manager (reports and overview, and the team's workload and wellness, including shielding them from demanding seniors) | ledgers, milestone beacons, ration tokens (budget), the roster | instant roadmaps, status summaries, fast prototypes | the illusion of done: a confident status summary taken for a verified result | rationing and sign-off: review gates and budgets | Gatehouse, Scriptorium, Citadel |
| **Diviner Ilsa** | bioinformatics analyst | trained hounds (statistics, ML) and ground-truth lenses (references, controls) | literature synthesis, expression scripts, exploratory plots | confirmation mirage: fluent explanations and phantom citations that flatter a hypothesis | provenance and ground truth: primary identifiers, negative controls, independent checks (and no phantom reagents or invented protocol steps) | Crypt, Sequence Maze, Phylogenetic Forest |
| **Artificer Bob** | bioinformatics engineer | Automata: CLI tools, scripts, pipelines, containers | workflows, refactors, test suites in seconds | spaghetti golems: merging code you have not read and cannot debug | small diffs, tests, containers; ship nothing you cannot explain | Codon Mill, Sequence Maze, Pipeline Factory |
| **Archivist Elowen** | data steward | sealed vaults, checksums, ontologies, metadata ledgers | sample-sheet cleanup, schema mapping, format conversion | silent corruption: values invented or altered while "harmonising" | immutable raw data, schema validation, audit trails, privacy wards | Gatehouse, Biodiversity Reef, Scriptorium |

## Rules for writers

- After any story change run `pixi run story` and re-read the chain it prints (place, guide, travel, what each character knows, where the Summoning Scroll is).
- Story blocks stay 3 to 8 sentences and 150 words or fewer (persona tabs not counted), first on the page, ending in one sentence that leads into the lesson. Readers may skip the story, so it carries nothing the lesson needs, and every sentence either moves the plot or carries a lesson-relevant idea. Sources: [story-length.md](story-length.md). The lesson body, tables and diagrams use plain words only.
- Lesson titles are plain and searchable. Chapter folders and quest slugs follow what each chapter and quest teach, and any rename updates every link by hand (no redirects).
- No real company or product is a villain. Anthropic's Claude is "the Claude Astral" (a creature bound by a tool), never an antagonist.
- Art: procedural pixel art from `tools/make_art.py`, 48x48 portraits, no imitation of any existing game's characters.

## Guides, travel and themes

Every place has at least one **named guide** who supplies the knowledge there. Write a guide as class and name together ("Warden Hesper"), like the party. Each chapter folder under `zones/` is named after what it teaches, and one place covers one chapter.

| Place (chapter folder) | Theme in one line | Guide(s) |
|---|---|---|
| Gaia's Rest (`worries`) | The tavern at the foot of a great tree: the fears and the tales of people the Blight caught | Wanderer Quill gives the scroll; the four patrons tell their tales |
| The Collegium (`agents-and-models`) | Understanding the creatures and the pact: three kinds, the parts, what to hand over, installing the agent, choosing models | Sage Maelis (all her quests); Tinker Pell (tinkers' college); Beastmaster Wyn (beastmasters' college) |
| Adventurers' Training Grounds (`safe-editing`) | Undo, permissions, the sandbox, secrets, plans | Warden Hesper (she) |
| The Rail Library (`prompts-and-context`) | How an Astral reads: tokens, failures, the context window, briefs, sessions and memory | Librarian Garrick; Scribe Linnea (index cards and the LLM wiki) |
| The Swamp of Illusions (`checking-output`) | Trust: spotting false output, checking it, keeping a record | Cartographer Vesna |
| Artisans' Row (`instructions-skills-and-hooks`) | The guilds: instruction files, Skills, MCP servers, hooks and evals | Hallmaster Cass (Guild Hall, mistakes log); Surveyor Rowan (instructions stone); Smith Dunmore (skills, tests, plugins); Watchman Corin (MCP gate, hooks) |
| Tidewrack (`collaboration`) | People: the Blight festers here, in work passed along unchecked | Tidewarden Nerys, Diver Kai and Net-mender Joss |
| The Automata Factory (`pipelines`) | Agents on pipelines and reproducibility | Tinker Pell, who leads you here from the tinkers' college |
| Haven Quay (`shared-clusters`) | Clusters, keys, other people's queues | Gatekeeper Brisa; Queue Master Fenn |
| The Cave Beneath the Reef (`final-review`) | The finale: review one messy session | Sage Maelis joins the party at the cave mouth |

**Travel.** The first quest of each place opens with one sentence that moves the party from the previous place, naming the road or the guide who sends them. The trunk route is Gaia's Rest, the Collegium (three quests), the Training Grounds (Save Point, while Sage Maelis prepares the pacts), back to the Collegium (Set Up Your Agent), the Training Grounds (four quests), the Rail Library, the Guild Hall on Artisans' Row (Miller Garrick sends the party because the Astral is too unruly for the library), the Swamp of Illusions (Hallmaster Cass sends them to learn to check an Astral's work), back to Artisans' Row as apprentices, Tidewrack, and the cave beneath the reef. Where a trunk quest returns to an earlier place, the story says "return". Side-quest chapters open from the map: the party walks there only when the quest before it sits in another place. Quests in the same place state where the party is ("At the mill, ...") and never walk, return or arrive there again. `pixi run story` enforces both directions.

**Tidewrack.** Tidewrack is the only place where the Blight is already present. The guides send the party there to clean it up: handing work over, reviewing it and teaching.
