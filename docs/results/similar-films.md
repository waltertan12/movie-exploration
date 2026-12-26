# Do films known to be similar have similar paths?

2026-12-26. 21 films, 210 pairs, EmbeddingGemma, 200-word chunks, smoothing 2. The rule and film list were committed
before the run (`docs/plan.md`, step 3). Rerun: `.venv/bin/python experiments/similar_films.py`.

**Sequels: yes. Films people merely call similar: not shown, apart from Avatar / Dances with Wolves.**

| pair | similarity | rank of 210 | timing p |
|---|---|---|---|
| Control: Star Wars IV / the same film listed twice | 0.869 | 1 | 0.01 |
| The Terminator / Terminator 2 | 0.135 | 2 | 0.01 |
| Alien / Aliens | 0.124 | 3 | 0.01 |
| Dances with Wolves / Avatar | 0.118 | 4 | 0.01 |
| The Godfather / Part II | 0.084 | 10 | 0.01 |
| Star Wars IV / VII | 0.057 | 20 | 0.01 |
| Toy Story / Toy Story 3 | 0.043 | 38 | 0.02 |
| Goodfellas / Casino | 0.021 | 87 | 0.24 |
| Pulp Fiction / Jackie Brown | 0.014 | 114 | 0.52 |
| Sleepless in Seattle / You've Got Mail | -0.006 | 171 | 0.54 |
| Die Hard / Speed | -0.007 | 178 | 0.60 |

## Against the rule
- **Control passed.** The duplicate film ranks first.
- **H2 passed as written** (mean 0.058 against 0.018 with shuffled names, p = 0.0001). The sequels carry it (0.096,
  p = 0.0001). The six similar pairs alone do not pass (0.033, p = 0.11).
- **H3 is open.** Avatar / Dances with Wolves share a plot but not a world, and rank 4. That is one pair.
- **The timing check is weak evidence alone.** 21% of the 180 unlisted pairs also pass it, where 5% would be chance.
  Action films in general seem to share timing: Force Awakens / Terminator 2 ranks 7.

## Star Wars IV and VII
A real but modest match. VII is IV's third closest film, after the duplicate and Avatar. Terminator 2 is closer to VII than IV is.
The strongest matches are at recognisable points: the desert planet (about 9%), the Falcon (about 45%), and the attack
on the enemy base (81 to 84%). Picked out after seeing the result, so an observation, not a test.
The rank depends somewhat on smoothing: 21, 18, 20, 30 and 53 at smoothing 0, 1, 2, 4 and 8.

## Limits
- The 2D view of 21 films shows 7% of the variance, and the 3D view 10%. Judge similarity by the score, not by eye.
- One script per film, often a draft. Script formatting also affects the vectors.
- Similarity compares the same % of each script. The same events at a different pace score low.
- Against shuffled order, 19 of 21 films pass both checks. Goodfellas and Sleepless in Seattle pass only one:
  their plotted paths are not clearly different from shuffled ones.
