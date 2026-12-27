# Do films form groups?

2026-12-27. Rule committed before the run (`docs/plan.md`, step 10). 111 stories. Rerun: `experiments/clusters.py`, `cluster_check.py`, `cluster_page.py`.

**By content, yes, with soft edges. By trajectory, no. Adding trajectory to content does not help.**

| | content | trajectory | both |
|---|---|---|---|
| C1 silhouette, and for random clouds | 0.096, 0.064 | 0.004, 0.014 | 0.033, 0.024 |
| C1 p (limit 0.017) | **0.008** | 1.00 | 0.018 |
| C2 agreement of odd and even chunks (above 0.5 repeatable, below 0.25 not) | **0.59** | 0.11 | 0.68 |
| C2 at the same number of groups as the full run (extra, not in the rule) | 0.70 | 0.13 | 0.38 |
| groups | 8 | 7 | 8 |

- The content groups look like genre, setting and period: murder, home and school, city crime, war and prison, period, other worlds, modern action, animation.
- A silhouette of 0.096 is low. Groups run into each other. Eight was the most allowed, and the half-data runs chose three, so the number is not a finding.
- "Both" misses the C1 limit narrowly.

## C3, timing of its own: passes as written, but only through related films
Share of the five largest eigenvalues 0.0788, turned films 0.0759, p = 0.001. **Check made after seeing the result:** with one film of each sequel and
retelling pair removed, it is 0.0899 against 0.0936, p = 1.0. So the signal was films matched to their own sequels and remakes.

The same removal leaves the content groups about as distinct (0.089 against 0.065, p = 0.018. With similar pairs removed too, 0.096 against 0.069, p = 0.016).

## Limits
Content includes wording, period and script format, not only subject. Group names are interpretation.

## Second try at trajectory, and plain words (step 11 in `plan.md`)
Rerun: `experiments/clusters2.py`. **No trajectory measure gives real groups.** Limits: p < 0.0125 and agreement above 0.5.

| trajectory measure | C1 silhouette, random cloud | p | C2 odd against even | likeness, odd against even |
|---|---|---|---|---|
| five parts | 0.010, 0.017 | 1.00 | 0.05 | 0.51 |
| shape | 0.021, 0.026 | 0.97 | 0.04 | 0.32 |
| five main directions | 0.021, 0.029 | 0.99 | 0.08 | 0.41 |

The likeness itself is partly repeatable (0.32 to 0.58), so the lists of closest films hold some information. It is the division into groups that does not hold.

**Plain words see much the same likeness but draw other borders.** TF-IDF likeness correlates 0.81 with content likeness. Its 8 groups agree 0.25 with the content
groups, below the limit of 0.4, and are not more distinct than random points (p = 0.15). So Walter's idea fails as a rule about groups, and holds for which films are close.
Words find sequels and same-world retellings more strongly (7.5 and 6.9 sd against 3.7 and 3.3). Neither finds new-world retellings well (1.0 and 1.1 sd).

## What subtracting each film's average does (descriptive, `experiments/subtract_average.py`)
Walter's question. It was already done in every trajectory score. Snapped score, three ways:

| | correlates with content | 8 groups, odd against even | similar | sequels | same world | new world |
|---|---|---|---|---|---|---|
| film's average kept | 0.95 | 0.55 | 2.42 | 4.74 | 4.51 | 1.18 |
| subtracted | 0.39 | 0.09 | 1.14 | 2.33 | **9.36** | 1.31 |
| average story subtracted too | 0.41 | 0.14 | 1.25 | 2.84 | **10.38** | 1.21 |

Last four columns: how far known pairs stand out, in sd of all pairs. With the average kept, trajectory is content under another name. Subtracting it halves the
match of similar films and sequels, and doubles that of retellings in the same world. That is what a measure of events in order should do.

## 3D map
The third dimension keeps 4 to 7 points more of each film's ten closest films (content: 69% against 64%). A first version kept fewer than 2D, because the default t-SNE
step size is too large for 111 films in 3D. Fixed in `cluster_page.layout`.
