# Ramanujan Dreams

**[See his latest day, dream and formulas](https://allaboutee.github.io/ramanujan-dreams/)**

A simulated mathematician lives one day, dreams, and wakes with formulas. Ordinary code then tests every formula.

**This is an AI simulation.** The journals, dreams and formulas are written by a language model playing a character inspired by Srinivasa Ramanujan. They are not his words or results. "Survived" means a computer found no counterexample. "Proven" means the [Lean](https://lean-lang.org) proof checker accepted a complete proof. Neither means a formula is new.

## How it works

1. The oldest open issue labelled `problem`, written by the repo owner, reaches him as a letter.
2. He lives three scenes of a day in his last year, 1919-1920, when he knew all his own work, and gets stuck on the problem.
3. A separate dream step sees only scraps: where he got stuck, pieces of the day, and random old memories.
4. On waking he writes down up to five claims in a small formula language.
5. [`checker.py`](src/ramanujan/checker.py) tests each one numerically. A search of two research-paper databases, arXiv and OpenAlex, then checks whether survivors are already known.
6. The results come back to him the next day.

## How formulas get proven

A separate proof session takes up to three surviving formulas. It is started by hand for now.

1. [`lean.py`](src/ramanujan/lean.py), which is ordinary code, turns the tested formula into a Lean statement. Claude never writes the statement.
2. Claude writes a proof, Lean reports errors, and Claude tries again until it works or the budget runs out.
3. A clean machine with no credentials checks the result with Lean's `lake comparator`. Only that check can mark a formula as proven.
4. The result reaches him in the story, through a colleague in Madras or through G. H. Hardy.

Most formulas will stay unproven. That does not mean they are false.

## Where to see the results

- **[The web page](https://allaboutee.github.io/ramanujan-dreams/)** replays his latest day in pixel art and lists every formula with its verdict.
- **[The problem issues](https://github.com/AllAboutEE/ramanujan-dreams/issues?q=label%3Aproblem)** get a comment after each night spent on them.
- **[The proofs](lean/Proved)** are saved as Lean files.
- **[The full journals](data/days)** are saved here, one folder per simulated day.

## Everyday use

- **Give him a problem:** open an issue with the `problem` label. Close it when you want him to move on.
- **Run a day now:** Actions, "Simulate a day", Run workflow.
- **Try to prove formulas now:** Actions, "Try to prove formulas", Run workflow. Tick the pilot box to measure it on known results instead.
- **Change his character:** edit the files in `prompts/`.
- **Change spending limits, model or dates:** edit `config.yaml`.
- **Update donations:** edit `data/funding.yaml`.

## Try it for free on your computer

Needs [uv](https://docs.astral.sh/uv/). This uses canned replies and makes no API calls.

```
uv sync
uv run pytest
uv run ramanujan run --dry-run --days 3
uv run ramanujan build --dry-run
python3 -m http.server -d _site 8765
```

Rehearsal days are kept in `.work/` and are never published.

## Setup for real runs

Claude runs through the repo owner's GitHub Copilot plan, which must include Claude Opus 5.6. The workflow signs in with GitHub's built-in token, so there is no key to create. Set Pages to deploy from GitHub Actions.

To use an Anthropic API key instead, set `provider: anthropic` in `config.yaml`, save the key as the repository secret `ANTHROPIC_API_KEY`, and pass it to the "Live, dream and test" step in `daily.yml`.
