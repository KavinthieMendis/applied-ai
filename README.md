# Applied AI (6COSC020W) — study repository

Lecture slides, tutorial sheets and notebooks for weeks 1–10, organised by week, plus an
**interactive study hub**: an "explained simply" page for every week (a picture and a
*Try it* widget for each concept) and a tutorial Q&A page whose answers stay hidden
until you have written your own attempt.

## Start here

Open **[`explainers/index.html`](explainers/index.html)** in a browser (double-click works;
no internet or install needed). Progress and your written attempts are saved in that
browser only (localStorage).

## Layout

```
weeks/
  week-01-intro-to-ai/                 lecture/ tutorial/            README.md
  week-02-search/                      lecture/ tutorial/            README.md
  week-03-adversarial-games/           lecture/ tutorial/            README.md
  week-04-agents-and-environments/     lecture/ tutorial/            README.md
  week-05-knowledge-representation/    lecture/ tutorial/            README.md
  week-06-engagement-week/             (no teaching)                 README.md
  week-07-machine-learning/            lecture/ tutorial/ support/   README.md
  week-08-neural-networks/             lecture/ tutorial/            README.md
  week-09-deep-learning-computer-vision/ lecture/ tutorial/ support/ README.md
  week-10-llms-generative-ai/          lecture/                      README.md
explainers/
  index.html                hub: one card per week, with your progress
  week-NN/explained.html    explained simply + interactive widgets
  week-NN/tutorial.html     tutorial questions, answers hidden until attempted
  assets/                   shared style.css, app.js, logic.js (week 5), data-iris.js (week 7)
resources/
  agent-bootstrap-prompt.md a downloaded template for setting up AI-assisted repos (reference only)
scripts/
  check-explainers.sh       headless check: every widget driven, JS errors and broken links reported
```

Each `weeks/*/README.md` lists every file in that week, what it is, and any quirks
(mislabelled weeks, empty downloads).

## Week ↔ topic map

The schedule comes from Lecture 1. Tutorials run *before* each week's lecture, so a
tutorial usually practises the **previous** week's lecture.

| Week | Lecture | Tutorial in that week's folder |
|---|---|---|
| 1 | Introduction & history of AI | Tutorial 1: discussion |
| 2 | Search | Tutorial 2: Jupyter & Python |
| 3 | Adversarial games | Search tutorial (A*, BFS/DFS notebook) |
| 4 | Agents & environments | Adversarial-games tutorial + Intelligent-agents tutorial |
| 5 | Knowledge representation & reasoning | KR tutorial (weeks 5–6) |
| 6 | Engagement week | — |
| 7 | Machine learning | ML tutorial + notebook |
| 8 | Neural networks | ANN tutorial + notebook |
| 9 | Deep learning & computer vision | CNN tutorial + notebook |
| 10 | LLMs & generative AI | none downloaded (hub has practice questions) |

## Housekeeping done when organising (30 Nov 2026)

- Files renamed to `Lecture-NN-…` / `Tutorial-NN-…` and moved with `git mv`, so history is kept.
- Exact duplicates (identical MD5) removed: `Applied_AI_Nov_26_final (1).pdf`,
  `Tutorial Week 3 Search (2).pdf`, `Tutorial Week 4 Adversarial Games(1) (1).docx`,
  `Tutorial Week 4 Agents (1).docx`, `Tutorial_CNN (1).ipynb`, `attachment (1).epub`.
- `Tutorial_2 (3).zip` extracted into `weeks/week-02-search/tutorial/`.
- Everything removed is recoverable from the initial commit (`ff1b9a8`).

## Checking the explainers

```bash
scripts/check-explainers.sh                          # needs Google Chrome
SHOTS=1 OUT=/tmp/shots scripts/check-explainers.sh   # also save screenshots
```
