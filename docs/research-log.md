# Research log

Append only.

## 2026-12-26: pipeline built up to the embedding step
- MovieSum is open: 2,200 films, all parse. Two have no speaker cues (Lock, Stock and Two Smoking Barrels, The Four Feathers).
- EmbeddingGemma returned 401, because this machine has no Hugging Face login. Stopped there. No real path exists.
- *Pulp Fiction*: 151 chunks, 26 characters masked by Haiku for $0.003.
- Masking limit: Haiku leaves out some people who are only talked about (Bonnie, Antwan, Floyd). A clearer
  prompt did not fix it. Left as is, not tuned further on one film.
- Page checked in Chromium with synthetic vectors: all four plots, 3D rotate, hover, click, slider, shuffle, light and dark.
  Bugs found and fixed: smoothing slider ignored its default, plots B and C shared one camera, 3D clicks did nothing.
- Not tested: the real model call and the vector cache.

## 2026-12-26, evening: first real paths and the similar-films test
- Model access granted. *Pulp Fiction* differs from shuffled order on both checks (speed 1.18 against 1.42). Its vector cache works.
- Compare mode built at Walter's request, with one shared PCA and a picker to overlay any two films.
- 21 films compared. Control passed. Sequels match, similar films mostly do not: `results/similar-films.md`.

## 2026-12-26, late: shape and whole-film similarity
- Sequels match on content over time, similar films on shape: `results/shape-and-content.md`.
- PC1 of the 21-film page is partly script format (r = -0.64 with dialogue share), not only story.
- Process error: commit 2 of step 4 was made with one failing test. The test used random walks, which share a drift shape.
  Real unrelated films do not. Test data fixed in the next commit, the score is unchanged.
- Added plots E (components over time) and F (where two films match).

## 2026-12-26, night: heatmaps and snapping
- Heatmaps G and H use the full vectors, not PCA. Snapping is dynamic time warping within 15%.
- Similar films match once snapped (H6), and the Pulp Fiction opening / ending prediction passed: `results/heatmaps-and-snapping.md`.

## 2026-12-26, late night: Letterboxd films and known retellings
- H4 (similar films share a shape) was not repeated. H6 (snapped) was, but shared subject explains it.
- Same-world retellings match strongly. New-world retellings pass the written rule through three pairs: `results/letterboxd-and-retellings.md`.
- MovieSum has the 2002 Time Machine script under both years. Found because the score was exactly 1.000. Pair removed, test rerun.
- Names are now asked for in parallel and the model loads once: 86 films take about 3 minutes. Embedding runs on the GPU.

## 2026-12-26, 22:30: scene chunks, chunk sizes, shared structure
- Cutting at scenes, and 500, 1,000 or mixed words, do not separate known pairs detectably better than 200.
- First structure not chosen by hand: a common order of content in two halves, which also places films left out of the average.
  No common act breaks or story types: `results/chunks-and-structure.md`.

## 2026-12-27: film groups
- Content groups are more distinct than chance and repeatable. Trajectory groups are neither. The one timing signal came from sequels and remakes: `results/film-groups.md`.

## 2026-12-27: trajectory groups again, plain words, subtracting averages
- Three more trajectory measures give no real groups. Plain words agree with embeddings on which films are close (0.81), not on the groups (0.25).
- Subtracting a film's average is what separates trajectory from content: same-world retellings go from 4.5 to 9.4 sd. `results/film-groups.md`.

## 2026-12-28: public site, one story page
- `experiments/story_page.py`: any two of 111 stories, seven presets, scene chunks. Ranks among 6,105 pairs: Carrie 1, Terminator 10, Romeo + Juliet / West Side Story 12,
  Dances with Wolves / Avatar 16, Star Wars IV / VII 18, Hamlet / The Lion King 3,798.
