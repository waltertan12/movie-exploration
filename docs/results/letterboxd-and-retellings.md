# Letterboxd films and known retellings

2026-12-26. Rules committed before the runs (`docs/plan.md`, steps 6 and 7). Rerun: `experiments/letterboxd.py`, `experiments/retellings.py`,
`experiments/subject_check.py`. Letterboxd: 86 films, 3,655 pairs. Retellings: 51 stories, 1,275 pairs.

**The method recognises the same story told in the same world. It does not detect a shared story when the setting changes.**

## Tests set before the run
p compares the listed pairs with shuffled film names. The control (Star Wars listed twice) ranks first on path, shape and snapped in both runs.

| test | listed pairs | shuffled | p | verdict |
|---|---|---|---|---|
| H4 again: 9 new similar pairs, shape | 0.032 | 0.006 | 0.21 | **not repeated** |
| H6 again: 9 new similar pairs, snapped | 0.133 | 0.111 | 0.006 | repeated, but see the subject check |
| H7: 6 retellings in the same world, snapped | 0.380 | 0.115 | 0.0001 | passes |
| H8: 11 retellings in a new world, snapped (limit 0.025) | 0.147 | 0.115 | 0.012 | passes as written, but see below |
| H8: the same, shape (limit 0.025) | 0.034 | 0.003 | 0.12 | fails |

Sequels matching at the same % did not repeat either: 0.003 for the five new ones, p = 0.87. They do match once snapped (0.172, p = 0.0001).

## Checks made after seeing the result
**Subject check.** Films on the same subject match anyway. This removes the part of the snapped score that whole-film likeness predicts.

| pairs | snapped, p | subject removed, p |
|---|---|---|
| same world (6) | 0.0001 | **0.0001** |
| new world (11) | 0.012 | 0.034 |
| new world, without the best three (8) | 0.55 | 0.89 |
| first similar (6) | 0.0001 | 0.18 |
| new similar (9) | 0.006 | 0.61 |
| first sequels (4) | 0.0001 | 0.002 |
| new sequels (5) | 0.0001 | 0.57 |

- "Similar" films match because they are about similar things. Nothing here shows that they share a sequence of events.
- H8 rests on three pairs: Double Indemnity / Body Heat (rank 10), Rear Window / Disturbia and Romeo + Juliet / West Side Story (11).
  Rear Window / Double Indemnity, which share no story, score 0.215, close to those three (0.253, 0.232, 0.230).
- The other eight are at chance. Hamlet / The Lion King ranks 721 of 1,275, Hamlet / The Northman 767.

The three best pairs were picked after seeing the scores, so removing them must lower the result. It shows where the result comes from, not that it is false.

## Data problems
- MovieSum has the 2002 Time Machine script under both 1960 and 2002. The first run scored them 1.000. Pair removed, test rerun.
- Checked every other film in both sets for shared 8-word runs: no other duplicate except the control.
- The 1996 Romeo + Juliet and the play share 16% of their 8-word runs, the two Macbeths 12%. Those two matches are partly the same words.
- Not in MovieSum: Seven Samurai, The Magnificent Seven, A Bug's Life. Subtitle files (.srt) would work.
