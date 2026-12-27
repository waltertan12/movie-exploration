"""Shared by the experiments: do listed pairs of films score higher than the same pairs with shuffled film names?"""
import numpy as np

SCORES = {"PATH: same content at the same %": (2, 5), "SHAPE: leaves and returns at the same times, whatever the content": (6, 7),
          "SNAPPED: same content, allowed to run up to 15% early or late": (9, 10), "WHOLE FILM: overall subject and voice, ignoring order": (12, None)}


def report(names, pairs, groups, control, closest=12):
    """`groups` maps a label to a list of film pairs. `control` is a duplicate film, whose second entry stays out of the test."""
    at = {n: i for i, n in enumerate(names)}
    keep = [i for n, i in at.items() if n != control[1]]
    for title, (col, pcol) in SCORES.items():
        rows = sorted(pairs, key=lambda r: -r[col])
        place = {frozenset(r[:2]): (k, r) for k, r in enumerate(rows, 1)}
        s = np.eye(len(names))
        for r in pairs:
            s[r[0], r[1]] = s[r[1], r[0]] = r[col]

        def show(p):
            k, r = place[frozenset(at[n] for n in p)]
            tail = f"  timing p = {r[pcol]:.2f}" if pcol else ""
            return f"{r[col]:+.3f}  rank {k:4} of {len(rows)}{tail}  {p[0]} / {p[1]}"

        print(f"\n=== {title} ===\nControl: {show(control)}")
        sub, rng = s[np.ix_(keep, keep)], np.random.default_rng(0)
        for label, listed in groups.items():
            ix = np.array([[keep.index(at[n]) for n in p] for p in listed])
            real = sub[ix[:, 0], ix[:, 1]].mean()
            null = np.array([sub[o[ix[:, 0]], o[ix[:, 1]]].mean() for o in (rng.permutation(len(keep)) for _ in range(10_000))])
            print(f"{label}: mean {real:+.3f}, shuffled names {null.mean():+.3f}, p = {(1 + (null >= real).sum()) / 10_001:.4f}")
            print("\n".join("  " + show(p) for p in listed))
        print("Closest pairs:", *(f"  {r[col]:+.3f}  {names[r[0]]} / {names[r[1]]}" for r in rows[:closest]), sep="\n")
