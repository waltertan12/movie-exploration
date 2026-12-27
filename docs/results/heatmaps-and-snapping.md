# Heatmaps and snapping

**Note, 2026-12-26, later the same day: the snapped result was repeated on nine new pairs, but shared subject explains it.** See
`letterboxd-and-retellings.md`. The text below is unchanged.

2026-12-26. Rule and prediction committed before the run (`docs/plan.md`, step 5).
Rerun: `experiments/similar_films.py` and `experiments/pulp_fiction_return.py`.

**Letting one film run early or late makes similar films match, which they did not at fixed times.**

| score | six similar pairs | four sequels |
|---|---|---|
| same % (before) | 0.033, p = 0.11 | 0.096, p = 0.0001 |
| snapped, up to 15% early or late | **0.160, p = 0.0009** | **0.195, p = 0.0001** |
| gain from snapping | **0.128, p = 0.0002** | 0.099, p = 0.34 |

Shuffled names score 0.113 snapped and gain 0.095. So most of the rise is what snapping gives any two films. Only the part above that counts.
The control ranks first (0.884) and gains least (0.015), as it should. H6 passes.

**Pulp Fiction prediction passed.** The opening and the ending resemble each other more than 98.8% of comparable blocks.

## Checks made after seeing the result
- Limits of 5, 10, 15, 20 and 30%: the similar pairs pass at each (p < 0.005).
- Removing each film's average likeness to all others, in case some films match everything: still passes (p = 0.0002).

## What it does not show
- For four of the six similar pairs, sliding one film in time and snapping again does about as well (p 0.22 to 0.51). Star Wars
  IV / VII and Dances with Wolves / Avatar are the two where the order of events matters clearly. For the rest, the
  films share scenes, not a proven sequence of scenes.
- Snapping keeps order and stays within 15%. A scene that moved further is visible in the heatmap but is not snapped.
- It aligns similar text. It knows nothing about acts.

## Seen in the heatmaps (after the fact)
- Star Wars IV / VII, strongest match: the Falcon gun battle, at 70% in IV and 26% in VII (0.65). The same % hides it.
- Star Wars IV against itself: the Death Star battle is one solid block from about 79% to 99%.
- The Terminator / Terminator 2: the freeway chase at 90% matches the flood channel chase at 23% (0.65), and the factory endings match at 96% (0.61).
- Pulp Fiction: the apartment at 14% matches 72%, where the film shows that scene again from the bathroom (0.54), and the coffee
  shop at 99% (0.51).
