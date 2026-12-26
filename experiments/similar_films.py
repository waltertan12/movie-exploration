"""Do films known to be similar have similar paths? Rule and film list: docs/plan.md, step 3.

Run: .venv/bin/python experiments/similar_films.py"""
import argparse
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trajectory
from story import core

CONTROL = ("Star Wars: Episode IV - A New Hope_1977", "Star Wars_1977")
SIMILAR = [("Star Wars: Episode IV - A New Hope_1977", "Star Wars: Episode VII - The Force Awakens_2015"),
           ("Dances with Wolves_1990", "Avatar_2009"), ("Die Hard_1988", "Speed_1994"), ("Goodfellas_1990", "Casino_1995"),
           ("Sleepless in Seattle_1993", "You've Got Mail_1998"), ("Pulp Fiction_1994", "Jackie Brown_1997")]
SEQUELS = [("The Godfather_1972", "The Godfather Part II_1974"), ("The Terminator_1984", "Terminator 2: Judgment Day_1991"),
           ("Alien_1979", "Aliens_1986"), ("Toy Story_1995", "Toy Story 3_2010")]
SMOOTH = 2.0


def main():
    a = argparse.Namespace(chunk_words=200, smooth=SMOOTH, show_masking=False, synthetic_vectors=False, out="similar_films")
    names = list(dict.fromkeys(n for p in SIMILAR + SEQUELS + [CONTROL] for n in p))
    trajectory.build(names, a)
    print("\n=== Rule from docs/plan.md ===")
    data = [trajectory.prepare(n, a) for n in names]
    t = [core.timeline(x, m["pct"], SMOOTH) for m, x in data]
    s = np.array([[(p * q).sum(1).mean() for q in t] for p in t])
    at = {n: i for i, n in enumerate(names)}
    ranked = sorted(combinations(range(len(t)), 2), key=lambda ij: -s[ij])
    rank = {frozenset(ij): k for k, ij in enumerate(ranked, 1)}
    show = lambda p: f"{s[at[p[0]], at[p[1]]]:+.3f}  rank {rank[frozenset((at[p[0]], at[p[1]]))]:3} of {len(ranked)}  timing p = {core.similarity(t[at[p[0]]], t[at[p[1]]])[3]:.2f}  {p[0]} / {p[1]}"
    print("Control:", show(CONTROL))
    keep = [i for n, i in at.items() if n != CONTROL[1]]  # the duplicate film stays out of the test
    rng = np.random.default_rng(0)
    for label, pairs in (("All listed", SIMILAR + SEQUELS), ("Similar", SIMILAR), ("Sequels", SEQUELS)):
        ix = np.array([[keep.index(at[n]) for n in p] for p in pairs])
        sub = s[np.ix_(keep, keep)]
        real = sub[ix[:, 0], ix[:, 1]].mean()
        null = np.array([sub[o[ix[:, 0]], o[ix[:, 1]]].mean() for o in (rng.permutation(len(keep)) for _ in range(10_000))])
        print(f"\n{label}: mean {real:+.3f}, shuffled names {null.mean():+.3f}, p = {(1 + (null >= real).sum()) / 10_001:.4f}")
        if label != "All listed":
            print("\n".join("  " + show(p) for p in pairs))


if __name__ == "__main__":
    main()
