# Upstream: saadmaz/IIT-L6-Year4

A public repo from a student in the **previous cohort (2025–26)** of this module. It contains
all their Level-6 modules; only the folder `Applied AI - 6COSC020C.1/` is relevant here.

**This repo is the standard.** Upstream files are imported selectively, renamed and filed into our
`weeks/…` structure. Nothing is merged wholesale, and upstream versions never replace ours.

Last reviewed upstream commit: `d15bfdb`

## How it's wired

| What | Where |
|---|---|
| Remote | `upstream` → `https://github.com/saadmaz/IIT-L6-Year4.git` |
| Local branch | `upstream-main`, tracking `upstream/main` (the whole upstream repo, untouched; unrelated history) |
| File mapping | `scripts/upstream-map.tsv` (upstream path → our path) |
| Check for updates | `scripts/upstream-sync.sh`: fetches and lists new or changed Applied AI files, mapped or not |

Updating later:
```bash
scripts/upstream-sync.sh                     # what changed upstream since the commit above?
git checkout upstream-main -- "Applied AI - 6COSC020C.1/<path>"   # take one file…
git mv "Applied AI - 6COSC020C.1/<path>" weeks/…/<NewName>          # …and file it our way
# then add the pair to scripts/upstream-map.tsv and bump "Last reviewed upstream commit" above
git branch -f upstream-main upstream/main    # keep the local mirror branch current
```

## Imported (30 files, 30 Nov 2026)

New material we didn't have: past papers and mocks (`exam-prep/past-papers/`), the Week 10
tutorial and notebooks, Week 11 (reinforcement learning, a lecture we didn't have), Week 12
revision lecture, official Week 8 solutions, the missing `Tut5search.ipynb`, the guided
tutorials, the previous-year coursework spec and the module software guide. Full list:
`scripts/upstream-map.tsv`. Interactive Q&A pages for the past papers are in
`explainers/exam-prep/`.

Notes on what was found while importing:
- **Answer keys are not fully reliable.** The 2021 paper's key has wrong answers (Q4, Q9, Q12, and a
  flawed Q15), and `ICT-2025-questions-graded-student-attempt.pdf` is a *student's* graded
  attempt, not a key. Every answer on the exam-prep pages was worked out independently; where a
  key disagrees, the page says so and why.
- **Week 8 solutions corrected our explainer.** The notebook doesn't normalise pixels, so its
  official run reached ≈ 0.81 test accuracy, and its best settings were a *smaller* learning
  rate with *more* epochs. `explainers/week-08/tutorial.html` now follows the official solution.
- **Previous-year week order differs** (agents was week 2, search week 3, adversarial week 4,
  KR week 5). Files were filed by *topic* into our week folders, not by their old week number.

## Deliberately not imported

| Upstream | Why not |
|---|---|
| Other modules (FYP, Entrepreneurship, Usability; ~690 MB) | Not this module. Still available on `upstream-main`. |
| `Coursework/<three named students>/` notebooks, video script, viva notes | Other students' assessed work. Copying or reusing it risks plagiarism/collusion findings for your own coursework, so it's kept out of the study tree. |
| Previous-year versions of lectures we already have (L1, Search, Adversarial, Agents, KR, ML, NN, CV `Nov_24` + 20 MB pptx, LLM) and their tutorial sheets/notebooks | Ours are this year's versions (the standard). The notebooks were checked: the code is identical apart from titles. |
| `Week 03/aima-data/` (113 MB) | Generic AIMA datasets; get them from github.com/aimacode/aima-data if a notebook needs them. |
| Exact duplicates (Tutorial 1, Tutorial 2 docx, Tutorial_CNN.ipynb, the Agents lecture) | Identical bytes already here. |
