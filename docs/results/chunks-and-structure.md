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
