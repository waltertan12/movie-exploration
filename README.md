# Movie story paths

Draws a movie's story as a path through text-embedding space, on one interactive page you can open offline.

**[See the pages](https://waltertan12.github.io/movie-exploration/)**

Results so far, on 111 films, plays and books: the method recognises the same story told in the same world (two Carries, two King Kongs). Films
with a similar plot match mostly because they are about similar things. A story moved to a new setting is usually missed: Hamlet and The Lion King
score no better than chance. See [Letterboxd films and retellings](docs/results/letterboxd-and-retellings.md).

All films do share a faint common order, in two halves, strong enough to tell roughly early from late in an unseen film. See
[chunks and structure](docs/results/chunks-and-structure.md).

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    mkdir -p data/moviesum
    for s in train val test; do curl -L -o data/moviesum/$s.jsonl \
      https://huggingface.co/datasets/rohitsaxena/MovieSum/resolve/main/$s.jsonl; done

The embedding model is gated. Accept the licence at https://huggingface.co/google/embeddinggemma-300m, then run
`.venv/bin/hf auth login` and approve it in a browser.

Name masking uses Haiku 5.5 through the `claude` command, which must be logged in. It costs about $0.003 per movie,
once. Only speaker names and capitalised words are sent, not the script.

## Use

    .venv/bin/python trajectory.py list "star wars"
    .venv/bin/python trajectory.py plot "Pulp Fiction" --open
    .venv/bin/python trajectory.py plot path/to/file.srt
    .venv/bin/python trajectory.py compare "Alien_1979" "Aliens" "The Godfather_1972"

Options: `--chunk-words 200`, `--chunks scenes` (or `words`, which ignores scenes), `--smooth 2` (also a slider), `--out name`, `--show-masking` (check the name list).
`--synthetic-vectors` uses made-up vectors to check the layout. Its page is marked and means nothing.
Pages go to `out/`. Names and vectors are cached in `cache/`, so replotting skips both steps.

## How to read each plot

Each point is about 200 words of script, cut between scenes where possible. Points close together have similar text. PC1 to PC3 are the directions in
which this movie's chunks differ most. They have no fixed meaning: hover over both ends of an axis to see what it separates.

- **A, 2D path.** Loops mean the story returned to similar material. Check the variance line first: if two components
  explain little, points that look close may be far apart.
- **B, 3D path.** The same with a third component. Drag to rotate. A crossing that vanishes when you rotate was not real.
- **C, path over time.** Height is % through the story. A vertical stretch means the text stayed on one subject.
- **D, speed.** Distance between neighbouring chunks, in the full space. A peak is an abrupt change, often a new scene.
  It is not a measure of excitement.

- **E, path over time.** PC1, PC2 and PC3 one at a time, left to right through the story. The easiest plot to compare films in.
- **F, where two films match** (compare pages). Similarity at each moment, in the full space. Hover to read both scenes.
- **G, two films against each other** (compare pages). Every moment of one against every moment of the other, in the full space. Red is
  similar. Red away from the dotted line is a similar scene at a different time. The solid line snaps similar parts together.
- **H, one film against itself.** Red away from the diagonal means the film returns to something. Red blocks on it are long stretches on one subject.

**Tick "Show shuffled order" before believing a shape.** Smoothing makes a smooth curve out of anything. The grey path
is the same chunks in random order, smoothed and projected the same way. The page states whether the two differ.
Even when they do, it only shows that neighbouring passages are alike, not that the story has an arc.

Click a point to read it below the plots. Arrow keys step through the story.

## Comparing films

A compare page puts all its films on the same axes. Choose any two in the "Overlay" menus, or tick more in the list.
Clicking a point also shows what happens at the same % in the other films.

The similarity table is a better guide than the picture, which shows only a small part of the variance. A pair page
(`compare` with two films) explains more than a page of many films. Compare a score with its rank among all pairs, not with 1.
"Similarity" asks if both films have similar content at the same %. "Shape similarity" ignores the content and asks if
both films leave and return to earlier material at the same times.

## Files

`trajectory.py` commands. `story/load.py` parsing. `story/mask.py` names. `story/core.py` chunks and maths.
`story/embed.py` model and cache. `story/page.py` and `page.template.html` the page. `experiments/` the film comparisons. `docs/` project memory.
Tests: `.venv/bin/python -m pytest -q`
