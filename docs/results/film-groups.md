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
