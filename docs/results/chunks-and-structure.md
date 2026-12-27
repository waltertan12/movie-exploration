# Chunking and shared structure

2026-12-26. Rules committed before the runs (`docs/plan.md`, steps 8 and 9).

## Cutting at scenes instead of every 200 words: no detectable difference
Rerun: `experiments/scene_chunks.py`. Chunks that mix part of one scene with another fall from 57% to 7%. Known pairs do not stand out more.

| 41 listed pairs, snapped, against the old windows | median change | mean size of change | p |
|---|---|---|---|
| old windows moved by 100 words (control) | -0.06 | 0.30 | 0.88 |
| cut at scenes | -0.06 | 0.31 | 0.12 |

Unit: standard deviations of all pairs. Scenes move scores as much as any other re-cut does.
- H6, H7 and H8 keep their verdicts under all three cuts. So does the H4 failure. "Subject removed" also stays the same for each group.
- A single pair's rank is not solid: Pulp Fiction / Jackie Brown is 334, 174 or 732 of 3,655 depending on the cut. The very top ranks hold.
- More films get a mixed result on the shuffle check with scenes (10 of 86, against 5). A likely reason: old neighbouring chunks often shared a scene.
- Scenes stay the default, since they are not worse and each chunk reads as a scene.

## Chunk size: 200, 500, 1,000 and mixed do equally well
Rerun: `experiments/structure.py`. 111 stories, 6,105 pairs (the plan said 110, a miscount). Mean snapped score of known pairs, in standard deviations of all pairs:

| words | chunks per film | similar | sequels | same world | new world | against 200, p (limit 0.017) |
|---|---|---|---|---|---|---|
| 200 | 115 | 1.14 | 2.33 | 9.35 | 1.31 | |
| 500 | 48 | 1.23 | 2.39 | 9.78 | 1.32 | 0.12 |
| 1,000 | 25 | 1.25 | 2.41 | 9.77 | 1.22 | 0.35 |
| mixed | | 1.21 | 2.28 | 9.94 | 1.36 | 0.08 |

All three lean slightly higher than 200, none past the limit. No size makes Hamlet / The Lion King stand out (rank 2,406 to 3,808). 200 stays, for readable points.

## Structure shared by all films: a faint common order, no act breaks, no story types
Null: each film turned round in time by its own random amount. Limit p < 0.0125, judged at 200 words.

| test | real | turned | p | verdict |
|---|---|---|---|---|
| S1 common content by position | 0.0179 | 0.0006 | 0.0005 | **passes** |
| S1 without first and last 10% | 0.0099 | 0.0006 | 0.0005 | **passes** |
| S2 one common shape | 0.0036 | 0.0000 | 0.0095 | passes, but see below |
| S3 a few types of shape | 0.136 | 0.142 | 0.97 | fails |
| S4 act breaks at 25, 50, 75% | 0.079 | 0.001 | 0.047 | fails |

S4 has p = 0.007 at 1,000 words. The plan says other sizes do not rescue a failed test, so it needs new films.

### Checks made after seeing the result (`common_arc.py`, `arc_controls.py`, `arc_page.py`)
- **It predicts unseen films.** Match each moment of a film to the average of the other films, without its sequels and retellings. Matched and true
  position correlate 0.51 on average and above 0 in 99% of films. An average learned from turned films gives 0.00 [-0.21, 0.21].
- Removing INT., NIGHT, FADE IN and similar tags changes little (0.50 to 0.49 with half the films held out). Without the first and last 10%: 0.39 and 0.37.
- Removing the share of dialogue keeps most of S1 (0.0179 to 0.0150).
- **S2 comes only from the ends.** Without the first and last 10% the common shape is 0.0000.
- **It is mostly two halves.** The average story splits in two blocks at about 55 to 60%. Within a block the order is weak.
- Reading of the most typical scenes: places and crowds, introductions and work, then small talk, arguments, then night, violence, aftermath. This is interpretation.
- Least typical: Barry Lyndon and The Godfather, at about 0.

### Limits
The effect is reliable but small: 0.018 in cosine, against 0.1 to 0.5 for retellings. The films are mostly famous, English-language and picked by us.
