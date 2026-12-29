# Decisions

All made by Claude on 2026-12-26 unless noted. Walter can overturn any of them.

**D-001. Haiku groups names, a regex replaces them.** Haiku 5.5 gets the speaker cues and capitalised words, not the
script, and answers once per movie. Why: far cheaper than rewriting the script, and it cannot alter story text.
Cost: a name missing from Haiku's list stays visible.

**D-002. Generic roles stay unmasked** (WAITRESS, YOUNG MAN). Why: they are story content, not names.

**D-003. PCA is fitted on unsmoothed vectors.** Why: chunk order then cannot influence the axes, so real and shuffled
paths are judged on equal terms. Cost: the variance shown is of the raw chunks, and it looks low.

**D-004. Chunk first, then mask each chunk.** The request said mask first. Why: every chunk keeps its exact original
text for hover, and chunks are equal in original words. Cost: a full name cut by a chunk edge is masked in parts.

**D-005. OPEN, for Walter: how to score path similarity.** Proposal in `plan.md`.

**D-007. A slide in time replaces plain shuffling in the similarity test** (2026-12-26, before results). Why: shuffling
breaks up a smooth path, so chance matches would look too rare.

**D-006. OPEN, for Walter: `story_trajectory.py` was not in the folder.** Masking, chunking, centering and smoothing
were written new from the request. If the file turns up, compare it with `story/mask.py` and `story/core.py`.

**Note on D-005, 2026-12-26:** Walter asked for the Star Wars comparison, so the proposed score was used as the first version.
Walter has not reviewed the score itself.

**D-008. The Time Machine pair was removed after its score was seen** (2026-12-26). Why: both entries are the same script, so it tests nothing.
Effect on H8: p = 0.020 before, 0.012 after. The verdict is the same either way.

**D-009. Chunks follow the scenes by default** (2026-12-26). Why: not worse, and each point reads as a scene. `--chunks words` gives the old
windows, which the earlier experiments still use so that their numbers can be repeated.

**D-010. The repo and pages are public, with script excerpts cut to 60 letters** (Walter chose public, 2026-12-28. The cut was Claude's). Why: the hover text
otherwise adds up to a sizeable share of each copyrighted script.

**D-011. The public site has one film page instead of five** (Walter, 2026-12-28). It leads with the scene-by-scene heatmap, shows only likeness above 0, and
refits the path axes to the stories on screen. p-values and the other scores stay on the local pages from `trajectory.py compare`.
