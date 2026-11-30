# Story framing and length

Why the story block may run to 8 sentences and 150 words, and what keeps it from harming learning. Revised 2026-11-30.

**Reading depth.** Only abstracts were read (Consensus free tier, 3 papers per search), plus search snippets for NN/g. Treat every claim as abstract-level until the primary sources are read. No source gives a sentence or word limit for optional story text. The 150-word cap is a judgement call by the maintainer.

## Narrative can help, mostly newcomers

- CONFIRMED (abstract): narrative instruction gave higher transfer than expository text in 109 undergraduates; students with less prior knowledge seemed to benefit most, those with more did as well with plain text. Tobler et al. 2025, Instructional Science. https://consensus.app/papers/details/w:187faba7-4538-43de-92d7-7d62913ed7bd/
- CONFIRMED (abstract): storytelling video raised retention and transfer in 56 students (quasi-experiment). Ginting et al. 2024, SAGE Open. https://consensus.app/papers/details/w:d313c967-d4de-4263-9d43-604f58c2b630/
- Descriptive only: scoping review of 104 K-12 narrative-centred studies. Hmelo-Silver et al. 2026, TechTrends. https://consensus.app/papers/details/w:6fd89654-982a-4a3b-b58d-13881e7b4fb4/
- Gamification effects are small to moderate (cognitive g = .49); game fiction moderated behavioural outcomes. Sailer and Homner 2019, Educational Psychology Review. https://consensus.app/papers/details/w:10b59e28-10fd-47e6-94d6-f2ab1292b61a/ A 2026 meta-analysis found competitive designs beat simpler narrative-based ones (Gyedu et al., SAGE Open). https://consensus.app/papers/details/w:5106d4d9-5b6f-4953-99d0-75011f18aed5/

Implication: the story is a modest aid to engagement and transfer. It carries nothing the lesson needs.

## Irrelevant story text can hurt

- CONFIRMED (abstract): seductive details (interesting but irrelevant material) reduce learning, with small to medium effects on retention and medium effects on transfer. Rey 2012, Educational Research Review (https://consensus.app/papers/details/w:067754e4-6342-456f-99c6-df34d267cb85/); Sundararajan and Adesope 2020, Educational Psychology Review (https://consensus.app/papers/details/w:0f80373e-7f11-402b-9849-f2e11ab7ced0/).
- CONFIRMED (abstract): the harm was larger when the details came at the start of a passage and smaller at the end. Harp and Mayer 1998, Journal of Educational Psychology. https://consensus.app/papers/details/w:eec337c3-9b1b-474e-a721-a5c68ca7253e/

Implication: the story sits first on the page, the riskiest position. Every sentence must move the plot or carry a lesson-relevant idea. The Gilded Concord (an outside villain no lesson taught) was dropped for this reason.

## Length

- Most web readers scan; exhaustive reading is rare; the first paragraphs and the first words of lines get the most attention. Nielsen Norman Group, F-shaped reading pattern. https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content-discovered/ (search snippet, page not read in full).
- UNCONFIRMED (inference): optional text can be longer when it is skippable, front-loaded and not needed for the lesson. A word cap resists gaming better than a sentence cap, since one sentence can run to 60 words.
- Rule: 3 to 8 sentences, 150 words or fewer, persona tabs not counted. Enforced by `tools/lint_story.py`.
