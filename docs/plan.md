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

## Proposed rule for step 3 (Walter to confirm, D-005)
Resample each smoothed, centered path to 100 points by % through the story. Similarity of two films is the mean
cosine between matching points, in the full space. Compare each listed pair with all mismatched pairs of these films.
- The positive control must rank first. If not, the method is broken, so stop.
- H2 holds if the listed pairs, without the control, have a higher mean than mismatched pairs (label permutation, p < 0.05).
- Repeat with each film's time shuffled. If similarity does not drop, it comes from vocabulary, not order.
