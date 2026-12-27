# Shape, content and style

**Correction, 2026-12-26, later the same day: the shape finding below was not repeated on nine new pairs (p = 0.21), and sequels
matching at the same % was not repeated on five new ones (p = 0.87).** See `letterboxd-and-retellings.md`. The text below is unchanged.

2026-12-26. Same 21 films and 210 pairs as `similar-films.md`. Rules committed before the run (`docs/plan.md`, step 4).
Rerun: `.venv/bin/python experiments/similar_films.py`.

**Sequels repeat the content. Films with a similar plot repeat the shape.**

| score | asks | six similar pairs | four sequels |
|---|---|---|---|
| Path | same content at the same %? | 0.033, p = 0.11 | **0.096, p = 0.0001** |
| Shape | leaves and returns at the same times? | **0.098, p = 0.004** | 0.010, p = 0.37 |
| Whole film | same overall subject and voice? | **0.663, p = 0.0001** | **0.734, p = 0.0001** |

p compares the pairs with shuffled film names. The control pair ranks first on all three.

| pair | path rank | shape rank | whole-film rank |
|---|---|---|---|
| Star Wars IV / VII | 20 | 6 | 2 |
| Die Hard / Speed | 178 | 11 | 17 |
| Sleepless in Seattle / You've Got Mail | 171 | 15 | 7 |
| Goodfellas / Casino | 87 | 51 | 8 |
| Dances with Wolves / Avatar | 4 | 60 | 29 |
| Pulp Fiction / Jackie Brown | 114 | 168 | 6 |
| Alien / Aliens | 3 | 34 | 12 |
| The Terminator / Terminator 2 | 2 | 72 | 14 |
| Toy Story / Toy Story 3 | 38 | 98 | 4 |
| The Godfather / Part II | 10 | 170 | 5 |

H4 passes as written (all listed pairs, p = 0.01), carried by the similar pairs. H5 passes.

## Checks made after seeing the result
- Shape at 15 combinations of smoothing (1 to 6) and time gap (5 to 20%): the similar pairs pass 14, the sequels none.
- Unrelated films average about 0 on shape. Two pure random walks score about 0.8, so shape is only safe for paths
  that do not drift steadily. Read it against unrelated films.
- With the share of dialogue removed from the vectors, both results stay (similar on shape p = 0.001, sequels on path p = 0.0002).

## Content or style?
Mostly content, plus how the script is written. It cannot see directing, camera, acting, music or colour.
- The main axis of the 21-film page is partly format: PC1 correlates -0.64 with the share of dialogue in a chunk.
  One end is two people talking, the other is action description.
- Same-director pairs are close as whole films but not on the path. Goodfellas, Casino, Jackie Brown and Pulp Fiction
  sit together. Crime setting, swearing and voice could each explain it, and this test cannot separate them.

## Moments worth looking at (found after the fact)
- The Terminator and Terminator 2 match most at 95%: the factory and the steel mill (0.59, the highest of all pairs).
- Star Wars IV / VII match most at 9%, on the desert planet (0.43).
- Pulp Fiction / Goodfellas at 28 to 29%: Jackrabbit Slim's and the visit to Karen's home (0.44).
- Films resemble each other most in the first and last tenth, and least in the middle.

## Limits
Six and four pairs are few. Three scores were tried on three groups, so read p = 0.004 as promising, not settled.
