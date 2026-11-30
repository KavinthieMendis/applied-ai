# Notes for AI assistants working in this repo

Study repo for the Applied AI module. Human entry point: `README.md`. Interactive hub: `explainers/index.html`.

## Conventions
- Course material lives in `weeks/week-NN-topic/{lecture,tutorial,support}/`; each week has a `README.md` listing its files. Use `git mv` when moving files; never delete course files without asking.
- Explainer pages: `explainers/week-NN/explained.html` and `tutorial.html`. Every page loads `../assets/style.css` and `../assets/app.js`; no external libraries, fonts or network calls (pages must work from `file://`).
- `app.js` builds the top bar, contents sidebar and pager from `<body data-week data-kind>` and the `<h2>`s, so pages contain only `<main class="content">`. Add a new week to `WEEKS` in `app.js` and to the hub's `info` map in `explainers/index.html`.
- **Every concept gets a picture and a "Try it" widget** (`<figure class="widget">` with `.w-title`, controls, an SVG, `.w-live` (aria-live) and a `.w-notice` "what to notice"), placed before the section's `.callout.recap`. Use only CSS colour variables (both themes), label every control, and seed randomness with `AAI.rng(seed)`.
- Tutorial questions: `<article class="qa" id="…">` with question text, optional `.qa-hint`, and the answer in `.qa-a` (hidden until the student writes ≥ 15 characters or ticks "answered on paper").
- Truth: numbers on pages come from the lecture/tutorial files or are computed and checked; mark illustrative values as illustrative; never present run-dependent notebook results as exact.

## Verify after changes
`scripts/check-explainers.sh`: loads each page with `?selftest` (clicks every widget control, unlocks every Q&A) and fails on any JS error or broken local link.
