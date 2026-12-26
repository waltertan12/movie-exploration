# Movie story paths

Draws a movie's story as a path through text-embedding space, on one interactive page you can open offline.

**Status, 2026-12-26:** everything runs on real scripts up to the embedding step, which waits for access to the
model. No real path has been made yet. Compare mode is not built.

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    mkdir -p data/moviesum
    for s in train val test; do curl -L -o data/moviesum/$s.jsonl \
      https://huggingface.co/datasets/rohitsaxena/MovieSum/resolve/main/$s.jsonl; done

The embedding model is gated. Accept the licence at https://huggingface.co/google/embeddinggemma-300m, make a read
token at https://huggingface.co/settings/tokens, then run `.venv/bin/hf auth login`.

Name masking uses Haiku 5.5 through the `claude` command, which must be logged in. It costs about $0.003 per movie,
once. Only speaker names and capitalised words are sent, not the script.

## Use

    .venv/bin/python trajectory.py list "star wars"
    .venv/bin/python trajectory.py plot "Pulp Fiction" --open
    .venv/bin/python trajectory.py plot path/to/file.srt

Options: `--chunk-words 200`, `--smooth 2` (also a slider), `--show-masking` (check the name list).
`--synthetic-vectors` uses made-up vectors to check the layout. Its page is marked and means nothing.
Pages go to `out/`. Names and vectors are cached in `cache/`, so replotting skips both steps.

## How to read each plot

Each point is about 200 words of script. Points close together have similar text. PC1 to PC3 are the directions in
which this movie's chunks differ most. They have no fixed meaning: hover over both ends of an axis to see what it separates.

- **A, 2D path.** Loops mean the story returned to similar material. Check the variance line first: if two components
  explain little, points that look close may be far apart.
- **B, 3D path.** The same with a third component. Drag to rotate. A crossing that vanishes when you rotate was not real.
- **C, path over time.** Height is % through the story. A vertical stretch means the text stayed on one subject.
- **D, speed.** Distance between neighbouring chunks, in the full space. A peak is an abrupt change, often a new scene.
  It is not a measure of excitement.

**Tick "Show shuffled order" before believing a shape.** Smoothing makes a smooth curve out of anything. The grey path
is the same chunks in random order, smoothed and projected the same way. The page states whether the two differ.
Even when they do, it only shows that neighbouring passages are alike, not that the story has an arc.

Click a point to read it below the plots. Arrow keys step through the story.

## Files

`trajectory.py` commands. `story/load.py` parsing. `story/mask.py` names. `story/core.py` chunks and maths.
`story/embed.py` model and cache. `story/page.py` and `page.template.html` the page. `docs/` project memory.
Tests: `.venv/bin/python -m pytest -q`
