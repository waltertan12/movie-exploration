# Hypotheses

Written 2026-12-26, before any real embedding was made. All are open.

**H1. Story order matters.** A movie's real order gives a different path from the same chunks shuffled.
Test: the two checks in `story/core.py` (`order_test`), 1,000 shuffles, both p < 0.01.
Passing only shows that neighbouring passages are alike. Scenes run longer than one chunk, so this is a low bar.

**H2. Films known to be similar have similar paths.** Compared at the same % through the story, a similar pair
is closer than mismatched pairs of the same films. Needs compare mode. Rule in `plan.md`.

**H3. The path shows structure, not only setting.** If H2 holds only for pairs that share a world or a genre's
vocabulary, the path follows subject matter, not story shape. *Avatar* and *Dances with Wolves* are the key pair:
similar plot, different world.
