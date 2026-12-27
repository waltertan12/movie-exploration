# Plan

1. **One movie, end to end:** *Pulp Fiction*. Apply the H1 rule. Show Walter. **Stop here.**
2. **Compare mode**, after Walter's go: one shared PCA, each movie centered on its own and weighted equally.
3. **Similar films** (H2, H3), with the list and rule below.

## Films for step 3 (chosen 2026-12-26, before any result)

| pair | why people call them similar |
|---|---|
| Star Wars_1977 / Star Wars: Episode IV - A New Hope_1977 | the same film listed twice. Positive control |
| Star Wars: Episode IV - A New Hope_1977 / Star Wars: Episode VII - The Force Awakens_2015 | often called a remake in plot |
| Dances with Wolves_1990 / Avatar_2009 | same plot, different world |
| Die Hard_1988 / Speed_1994 | "Die Hard on a bus" |
| Goodfellas_1990 / Casino_1995 | same director, writer and rise-and-fall shape |
| Sleepless in Seattle_1993 / You've Got Mail_1998 | same director, leads and romance shape |
| Pulp Fiction_1994 / Jackie Brown_1997 | same director, but only one is told out of order |

Sequels, added 2026-12-26 at Walter's request, also before any comparison result:

| pair |
|---|
| The Godfather_1972 / The Godfather Part II_1974 |
| The Terminator_1984 / Terminator 2: Judgment Day_1991 |
| Alien_1979 / Aliens_1986 |
| Toy Story_1995 / Toy Story 3_2010 |

## Rule for step 3 (fixed 2026-12-26, before any comparison result)
Run `experiments/similar_films.py`. Resample each smoothed, centered path to 100 points by % through the story.
Similarity of two films is the mean cosine between matching points, in the full space, at smoothing 2.
- **Control.** Star Wars_1977 and Episode IV must rank first of all pairs. If not, the method is broken, so stop.
- **H2** holds if the listed pairs, without the control, score higher on average than when film names are shuffled
  among the paths (10,000 shuffles, p < 0.05). Similar pairs and sequels are also reported separately.
- **Timing, not only subject (H3).** Per pair, slide one film round in time. p < 0.05 means the match depends on timing.
  This replaces plain shuffling, which breaks up smooth paths and would make chance matches look too rare.
- Star Wars IV / VII is judged by its rank among all pairs and by its timing p.

## Step 4: shape and whole-film similarity (written 2026-12-26, before any result)
Same films, pairs, smoothing and name-shuffling test as step 3. Two new scores:
- **Shape (H4).** For each film, take the distance between every two moments of its own path. Remove the average
  distance at each time gap, since every film drifts apart with time. Correlate these maps between two films, for
  gaps of at least 10% of the story. This ignores what the text is about and asks if the path leaves and returns at the same times.
  The control must rank first. H4 holds if the listed pairs beat shuffled names, p < 0.05.
- **Whole film (H5).** Cosine between the films' mean vectors, after removing the mean of all films. This is what centering
  throws away: setting, genre, voice, script format. H5: the six "similar" pairs beat shuffled names here, p < 0.05,
  although they did not on the path score.
Reading of same-director pairs (Goodfellas / Casino, Pulp Fiction / Jackie Brown, Sleepless in Seattle / You've Got Mail)
is descriptive only. Three pairs cannot separate style from content.

## Step 5: heatmaps and snapping (written 2026-12-26, before any result)
**Snapped score (H6).** Dynamic time warping between two 100-point timelines (smoothing 2). It may stretch either film, never
reverse it, and never match moments more than 15% of the story apart. Score: weighted mean cosine along the alignment.
Snapping always raises the score, so only the comparison between pairs counts.
- The control must rank first.
- H6 holds if the six similar pairs beat shuffled names on the snapped score (p < 0.05). They did not without snapping (p = 0.11).
- Also reported: do listed pairs gain more from snapping than unlisted ones? Same name-shuffling test on the gain.

**Self heatmap, prediction.** Pulp Fiction opens and closes in the same coffee shop. Mean cosine between chunks in the first 5% and
the last 8%, no smoothing, should be in the top 5% of equally sized blocks in the film that are at least 20% apart.

## Step 6: Letterboxd films, and a re-test on new pairs (written 2026-12-26, before any result)
Added: every film in the first 250 of Letterboxd's Top 500 that MovieSum has (70, list in `experiments/letterboxd.tsv`). With the
first 21 films that makes 86. Settings unchanged.

New pairs, chosen from general knowledge before embedding the new films:
- **Similar:** Alien / The Thing (crew trapped with a creature), Se7en / The Silence of the Lambs (hunt for a killer),
  Schindler's List / The Pianist (Holocaust survival), The Shawshank Redemption / One Flew Over the Cuckoo's Nest (man against
  an institution), The Shawshank Redemption / The Green Mile (prison, same author and director), Dead Poets Society / Good Will Hunting
  (mentor), Double Indemnity / Chinatown (noir), Amadeus / The Prestige (rivals), Barry Lyndon / There Will Be Blood (rise and fall).
- **Sequels:** the three pairs of The Lord of the Rings, the two Spider-Verse films, Star Wars IV / The Empire Strikes Back.

Rule: same name-shuffling test, names shuffled among all 85 films (without the duplicate Star Wars).
- **H4 re-test:** holds if the new similar pairs beat shuffled names on shape, p < 0.05.
- **H6 re-test:** holds if the new similar pairs beat shuffled names on the snapped score, p < 0.05.
- If one fails, the earlier finding is reported as not repeated.

## Step 7: known retellings (written 2026-12-26, before any result)
Walter's idea. Films known to share a source are a cleaner test than films people call similar. Lists in `experiments/retellings.py`.
MovieSum has no Seven Samurai, Magnificent Seven or A Bug's Life. Four originals come from Project Gutenberg.
- **Same world (7):** both Macbeths, Romeo and Juliet play / 1996 film, both Dunes, King Kongs, Carries, Time Machines, Planets of the Apes.
- **New world (11):** Hamlet, The Lion King and The Northman (three pairs), Romeo + Juliet / West Side Story, Taming of the Shrew /
  10 Things I Hate About You, Heart of Darkness / Apocalypse Now, Rear Window / Disturbia, Double Indemnity / Body Heat,
  It's a Wonderful Life / The Family Man, O Brother / Cold Mountain (both the Odyssey), The Big Sleep / The Big Lebowski.
  The last four are loose.

Rule: the same name-shuffling test, among these stories and the first 21 films, without the duplicate Star Wars.
- **H7, same world:** holds if they beat shuffled names on the snapped score, p < 0.05. This is close to a second control.
- **H8, new world:** the real question. Holds if they beat shuffled names on shape **or** snapped, each at p < 0.025 because there are two chances.
- If H8 fails, the method follows setting and subject, and does not detect a story as such.
Known problem: Dune_2021 covers half the book, and plays and books are not formatted like scripts.

**Correction to step 7 (2026-12-26, after the first run).** The Time Machine 1960 / 2002 scored exactly 1.000. MovieSum holds the 2002
script under both titles (every 8-word run is shared), so the pair is removed and the test rerun. The rule is unchanged. No other listed
pair is a duplicate: the next highest are the two Shakespeare pairs, which share 12 to 16% because both quote the play.

## Step 8: chunks that follow the scenes (written 2026-12-26, before any score)
Walter's question: should we embed by scene? Until now a chunk was every 200 words, and 57% of chunks mixed part of one scene with another.
**Change:** `core.scene_chunk` joins short scenes and splits long ones between speeches, aiming at 200 words. Its costs were set before any score and
only chunk sizes were looked at (80% are 173 to 276 words, mean 227, 7% still mix a part scene with another). Nothing else changes: same
films, pairs, smoothing, 100-point timeline and scores. Chunks still count equally, since their sizes are close.

**Control:** the old 200-word windows, moved by 100 words. It shows how much results move when the cuts are merely different.

**Question 1, main:** do known pairs stand out more? For the 41 listed pairs (15 similar, 9 sequels, 6 same world, 11 new world), take each
pair's snapped score in null units: (score - mean of all pairs) / sd of all pairs in its set. Paired Wilcoxon test, scenes against old windows.
- Better: scenes higher, p < 0.05, and the median change is larger than the shifted control's.
- Worse: the same in the other direction. Otherwise: no detectable difference.
**Question 2:** do the verdicts change? H4, H6, H7, H8, the subject check, and the shuffle check, under all three ways of cutting. A verdict
that flips under the shifted control too was never solid, and is reported so.
Expectation: slightly cleaner, and Hamlet / The Lion King still missed.
Whatever the result, scenes stay the default only if they are not worse.

**Result of step 8:** no detectable difference (`docs/results/chunks-and-structure.md`).

## Step 9: chunk sizes, and structure shared by all films (written 2026-12-26, before any score)
Walter's questions: which grouping makes the most sense (200, 500, 1,000, mixed), and does any structure emerge?
All 110 stories used so far go in one set (5,995 pairs), without the duplicate Star Wars. Chunks follow the scenes.

**Sizes.** 200, 500, 1,000 words, and "mixed": the average of the three cosines at each pair of moments. Smoothing stays at 400 words, so sigma is
2, 0.8 and 0.4 chunks. Otherwise a larger size would also mean more smoothing. Test as in step 8: snapped score in null units for the
41 listed pairs, each option against 200, Wilcoxon, p < 0.017 because there are three comparisons.

**Structure.** Nothing is listed by hand here. Null: turn every film round in time by its own random amount, 2,000 times. This keeps each
film's content and smoothness and destroys only what is tied to a position in the story. Judged at 200 words, each at p < 0.0125:
- **S1, common content by position:** mean path cosine over all pairs. Repeated without the first and last 10%, where titles and credits could cause it.
- **S2, one common shape:** mean shape similarity over all pairs.
- **S3, a few types of shape:** share of the three largest eigenvalues of the shape matrix.
- **S4, act breaks:** how abruptly the text changes at each position (last 8% against next 8%), averaged over films. Is it higher within
  3 points of 25, 50 and 75% than elsewhere? Null: turn each film's curve round.
The other sizes are reported, not used to rescue a failed test.

## Step 10: do films form groups? (written 2026-12-27, before any score)
Walter's question: cluster by content and trajectory. The 111 stories, scene chunks of 200 words, three likeness matrices:
- **content:** whole-film cosine. **trajectory:** snapped score with the average story removed from every film first.
- **both:** the mean of the two, each in standard deviations of all pairs.
Each matrix becomes coordinates (classical scaling, positive part), then Ward clustering. Number of groups: the best silhouette from 3 to 8.
Clustering always returns groups, so three checks:
- **C1, lumps or a smear?** Best silhouette against 500 clouds of random normal points with the same spread in every direction. p < 0.017 per matrix.
- **C2, repeatable?** Rebuild everything from the odd chunks and from the even chunks of each film. Adjusted Rand index between the two groupings (1 same, 0 chance).
  Above 0.5 is repeatable, below 0.25 is not.
- **C3, does trajectory add groups of its own?** Share of the five largest eigenvalues of the path matrix (average story removed), against
  films turned round in time, 1,000 times, p < 0.05. Turning keeps content and destroys timing.
If C1 fails, the groups are cuts through a continuum and are described that way. Names for groups are given after looking and are interpretation.

## Step 11: trajectory groups again, and plain words (written 2026-12-27, before any score)
Walter's points: trajectory is the interesting part, and word clouds should give similar groups. Step 10 used one trajectory measure, in all 768 directions, which is noisy.
The average story is removed in all of these. Same 111 stories and the same C1 and C2 checks as step 10.
- **T1 parts:** five equal parts of the film, each the mean of its moments, compared part by part (cosine over all five).
- **T2 shape:** the shape score of step 4. Ignores content.
- **T3 main directions:** each film as five curves over time, its position along the five directions in which chunks of all films vary most. Cosine over the curves.
**C1 limit p < 0.0125**, because with step 10 this is the fourth try. A measure gives real groups if it passes C1 and its C2 agreement is above 0.5. If more than one does,
the one with the higher C2 is shown. If none does, the page still shows the T with the highest C2, and says that its groups are not real.
Any that passes is rerun without one film of each sequel and retelling pair, and must keep p < 0.05.
**Words (W1):** TF-IDF over each whole film, names masked, common English words dropped, words in at least 3 films. Walter's idea holds if its 8 groups agree
with the 8 content groups at an adjusted Rand index above 0.4. For scale, odd against even chunks of the same films gave 0.70.
