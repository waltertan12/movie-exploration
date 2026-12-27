"""Do listed pairs still match once overall subject is accounted for? Written after seeing the results, so a check, not a test.

Fits snapped score from whole-film likeness (a quadratic, over all pairs) and repeats the name-shuffling test on what is left.
Run: .venv/bin/python experiments/subject_check.py"""
import argparse
import contextlib
import io
from pathlib import Path

import numpy as np

import letterboxd as L
import retellings as T
from similar_films import CONTROL, OPTIONS, SEQUELS, SIMILAR, trajectory

ROOT = Path(__file__).resolve().parents[1]
BEST = {"Body Heat_1981", "Disturbia_2007", "West Side Story_2021"}


def check(label, names, paths, groups, drop):
    with contextlib.redirect_stdout(io.StringIO()):
        _, rows = trajectory.build(paths, argparse.Namespace(**OPTIONS, out="scratch"))
    ROOT.joinpath("out", "scratch.html").unlink(missing_ok=True)
    s, w = np.zeros((2, len(names), len(names)))
    for r in rows:
        s[r[0], r[1]] = s[r[1], r[0]] = r[9]
        w[r[0], r[1]] = w[r[1], r[0]] = r[12]
    keep = [i for i, n in enumerate(names) if n != drop]
    s, w, names = s[np.ix_(keep, keep)], w[np.ix_(keep, keep)], [names[i] for i in keep]
    up, ix = np.triu_indices(len(names), 1), {n: i for i, n in enumerate(names)}
    left = s - np.polyval(np.polyfit(w[up], s[up], 2), w)
    print(f"{label}: snapped and whole-film scores correlate {np.corrcoef(s[up], w[up])[0, 1]:.2f}")
    for group, pairs in groups.items():
        a, b = np.array([[ix[x], ix[y]] for x, y in pairs]).T
        for kind, m in (("snapped", s), ("subject removed", left)):
            rng = np.random.default_rng(0)
            null = np.array([m[o[a], o[b]].mean() for o in (rng.permutation(len(names)) for _ in range(10000))])
            real = m[a, b].mean()
            print(f"  {group} ({len(pairs)}), {kind}: {real:+.3f}, shuffled {null.mean():+.3f}, p = {(1 + (null >= real).sum()) / 10001:.4f}")


if __name__ == "__main__":
    first = [n for p in SIMILAR + SEQUELS + [CONTROL] for n in p]
    names = list(dict.fromkeys([n for p in T.NEW_WORLD + T.SAME_WORLD for n in p] + first))
    paths = [str(ROOT / "data" / "books" / f"{n}.txt") if "(the " in n else n for n in names]
    check("Retellings", names, paths, {"same world": T.SAME_WORLD, "new world": T.NEW_WORLD,
          "new world without the best three": [p for p in T.NEW_WORLD if not BEST & set(p)]}, CONTROL[1])
    names = list(dict.fromkeys(first + [l.rstrip("\n").split("\t")[1] for l in open(ROOT / "experiments" / "letterboxd.tsv") if l[0] != "#"]))
    check("Letterboxd", names, names, {"new similar": L.NEW_SIMILAR, "first similar": SIMILAR, "new sequels": L.NEW_SEQUELS, "first sequels": SEQUELS}, CONTROL[1])
