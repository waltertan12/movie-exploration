# Hypotheses

Written 2026-12-26, before any real embedding was made. Verdicts added the same day, after the run.

**H1. Story order matters.** A movie's real order gives a different path from the same chunks shuffled.
Test: the two checks in `story/core.py` (`order_test`), 1,000 shuffles, both p < 0.01.
Passing only shows that neighbouring passages are alike. Scenes run longer than one chunk, so this is a low bar.
**Verdict:** holds for 19 of 21 films. Goodfellas and Sleepless in Seattle pass one check of two.

**H2. Films known to be similar have similar paths.** Compared at the same % through the story, a similar pair
is closer than mismatched pairs of the same films. Needs compare mode. Rule in `plan.md`.
**Verdict:** passes as written, but only because of sequels. The similar pairs alone do not pass (p = 0.11).

**H3. The path shows structure, not only setting.** If H2 holds only for pairs that share a world or a genre's
vocabulary, the path follows subject matter, not story shape. *Avatar* and *Dances with Wolves* are the key pair:
similar plot, different world.
**Verdict:** open. That pair ranks 4 of 210, but it is one pair. Details: `results/similar-films.md`.

**H4. Films known to be similar have the same path shape, whatever the content.** Rule: `plan.md`, step 4.
**Verdict:** passes, carried by the similar pairs (p = 0.004). Sequels alone do not. Few pairs. `results/shape-and-content.md`.
**Later the same day: not repeated** on nine new pairs (p = 0.21). Treat it as unsupported.

**H5. What similar films share is overall subject and voice, not the path.** Rule: `plan.md`, step 4.
**Verdict:** passes for whole-film likeness (p = 0.0001). "Not the path" is only half right: they do share its shape (H4).

**H6. Similar films tell the same content at a different pace.** Letting one timeline stretch makes them match. Rule: `plan.md`, step 5.
**Verdict:** passes (p = 0.0009). For four of six pairs the order of scenes is not shown to matter. `results/heatmaps-and-snapping.md`.
**Later the same day: repeated** on nine new pairs (p = 0.006), but nothing is left once shared subject is removed (p = 0.61).

**H7. Retellings in the same world match.** **H8. Retellings in a new world match too.** Rules: `plan.md`, step 7.
**Verdict H7:** passes (p = 0.0001), also with subject removed. **Verdict H8:** passes as written (snapped, p = 0.012), but three pairs carry it and
Hamlet / The Lion King is at chance. Read it as weak. `results/letterboxd-and-retellings.md`.

**H9. Films share an order of content, whatever the story** (S1 in `plan.md`, step 9). **Verdict:** passes (p = 0.0005) and predicts films left out. Small.
**H10. Act breaks fall at 25, 50 and 75%** (S4). **Verdict:** not shown (p = 0.047, limit 0.0125). `results/chunks-and-structure.md`.

**H11. Films form groups** (step 10 in `plan.md`). **Verdict:** by content yes (p = 0.008), with soft edges. By trajectory no. `results/film-groups.md`.
**H11, second try:** three more trajectory measures also fail. **H12. Plain word counts give the same groups as embeddings.** **Verdict:** no (agreement 0.25, limit 0.4),
though they agree on which films are close (0.81).
