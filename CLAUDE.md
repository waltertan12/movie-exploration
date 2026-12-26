# movie-exploration

A small local tool that draws a movie's story as a path through text-embedding space.
The docs are the project's memory. `docs/README.md` says which file holds what.

## Start of a session
1. Read `docs/HANDOFF.md`.
2. Run `python3 ../loop-transformer/scripts/lock.py show` before using the GPU. The machine is shared.
3. After a context compaction, update `docs/HANDOFF.md` first.

## Rules
- Run Python with `.venv/bin/python`. Run tests with `.venv/bin/python -m pytest -q`.
- Use only `google/embeddinggemma-300m`. If access fails, stop and tell Walter. Do not switch models.
- Compute speed in the full embedding space. Never compute it from plot coordinates.
- Do not tune settings until a path looks good. Write the rule in `docs/plan.md` before the run.
- Say so when a path looks no different from the shuffled one.
- Never report a page made with `--synthetic-vectors` as a result.
- Judge similarity by the score and its rank, not by eye. The plots show a small share of the variance.
- Write a card in `docs/decisions.md` for a choice that changes what a result means.
- Before changing the page, read `../loop-transformer/docs/ui-guidelines.md`.
- `data/`, `cache/` and `out/` are not in git.
