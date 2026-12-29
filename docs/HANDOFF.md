# Handoff

_2026-12-28. Overwrite when the state changes._

**Works:** `list`, `plot` and `compare` with the real model. Pages are written to `out/`, which is not in git.
**GitHub:** public repo `waltertan12/movie-exploration`, site at https://waltertan12.github.io/movie-exploration/ (three pages, `experiments/deploy.sh`). No licence file has been chosen. **Pages:** `pages.md`.
**Missing:** `story_trajectory.py` (D-006). **To review:** the similarity score (D-005).

**Findings:** `results/letterboxd-and-retellings.md`. The earlier shape finding did not hold up.

**Chunks and structure:** `results/chunks-and-structure.md`. Scenes and size make no detectable difference. All films share a faint common order.
New pages use scene chunks. The film pages from before still use 200-word windows.

**Groups:** `results/film-groups.md`. Content groups are real but soft, trajectory groups are not.

## Next, if Walter wants
0. Repeat S1 and S4 on a few hundred new MovieSum films. Write the rule first.
1. Match events instead of wording: have Haiku summarise each chunk as a setting-free plot beat, embed that, and rerun the retelling lists. Write the rule first.
2. Local alignment (Smith-Waterman), which can match a moved stretch that snapping cannot.
3. Acts: find act-like blocks in each film's self heatmap, then align block to block.
4. Characters: presence over time, or a heatmap built only from one character's scenes.
5. Seven Samurai, The Magnificent Seven and A Bug's Life need .srt files from Walter.
