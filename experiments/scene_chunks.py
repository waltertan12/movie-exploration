"""Does cutting at scenes instead of every 200 words change the results? Rule: docs/plan.md, step 8.

Run: .venv/bin/python experiments/scene_chunks.py"""
import argparse
import contextlib
import io
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

import letterboxd as L
import retellings as T
from similar_films import CONTROL, OPTIONS, SEQUELS, SIMILAR, trajectory
from story import core

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = core.chunk


def shifted(segments, size=200):
    """The old windows moved by half a window: the first chunk is half as long."""
    words = [(w, s.heading) for s in segments for w in s.text.split()]
    seg = lambda part: [core.Chunk(w, h, 0) for w, h in part]
    first, rest = WINDOWS(seg(words[:size // 2]), size), WINDOWS(seg(words[size // 2:]), size)
    n, h = len(words), size // 2
    for c in first:
        c.pct *= h / n
    for c in rest:
        c.pct = 100 * h / n + c.pct * (n - h) / n
    return first + rest


def shuffled_names(m, a, b):
    rng = np.random.default_rng(0)
    null = np.array([m[o[a], o[b]].mean() for o in (rng.permutation(len(m)) for _ in range(10_000))])
    return m[a, b].mean(), null.mean(), (1 + (null >= m[a, b].mean()).sum()) / 10_001


def run(names, paths, groups, cut):
    core.chunk = shifted if cut == "shifted" else WINDOWS
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        out, rows = trajectory.build(paths, argparse.Namespace(**{**OPTIONS, "chunks": "scenes" if cut == "scenes" else "words"}, out="scratch"))
    out.unlink()
    text = log.getvalue()
    print(f"\n--- {cut}: shuffle check mixed for {text.count(': Mixed result')}, failed for {text.count('no different from')} of {len(names)}."
          f" Control ranks {[1 + sum(r[c] > next(q[c] for q in rows if {names[q[0]], names[q[1]]} == set(CONTROL)) for r in rows) for c in (2, 6, 9)]} on path, shape, snapped")
    m = np.zeros((4, len(names), len(names)))
    for r in rows:
        m[:, r[0], r[1]] = m[:, r[1], r[0]] = [r[2], r[6], r[9], r[12]]
    keep = [i for i, n in enumerate(names) if n != CONTROL[1]]
    m, ix = m[:, keep][:, :, keep], {names[i]: k for k, i in enumerate(keep)}
    up = np.triu_indices(len(keep), 1)
    path, shape, snapped, whole = m
    left = snapped - np.polyval(np.polyfit(whole[up], snapped[up], 2), whole)
    z = (snapped - snapped[up].mean()) / snapped[up].std()
    found = {}
    for group, pairs in groups.items():
        a, b = np.array([[ix[x], ix[y]] for x, y in pairs]).T
        print(f"  {group} ({len(pairs)}): " + ", ".join("{} {:.3f} against {:.3f} p={:.4f}".format(k, *shuffled_names(v, a, b))
              for k, v in (("path", path), ("shape", shape), ("snapped", snapped), ("subject removed", left))))
        found |= {p: (z[i, j], 1 + int((snapped[up] > snapped[i, j]).sum())) for p, i, j in zip(pairs, a, b)}
    return found


if __name__ == "__main__":
    first = [n for p in SIMILAR + SEQUELS + [CONTROL] for n in p]
    stories = list(dict.fromkeys([n for p in T.NEW_WORLD + T.SAME_WORLD for n in p] + first))
    films = list(dict.fromkeys(first + [l.rstrip("\n").split("\t")[1] for l in open(ROOT / "experiments" / "letterboxd.tsv") if l[0] != "#"]))
    sets = [(films, films, {"first similar": SIMILAR, "new similar": L.NEW_SIMILAR, "first sequels": SEQUELS, "new sequels": L.NEW_SEQUELS}),
            (stories, [str(ROOT / "data" / "books" / f"{n}.txt") if "(the " in n else n for n in stories], {"same world": T.SAME_WORLD, "new world": T.NEW_WORLD})]
    got = {cut: {k: v for s in sets for k, v in run(*s, cut).items()} for cut in ("windows", "shifted", "scenes")}
    z = {cut: np.array([v[0] for v in d.values()]) for cut, d in got.items()}
    print(f"\n=== {len(z['windows'])} listed pairs, snapped score in null units ===")
    for cut in ("shifted", "scenes"):
        d = z[cut] - z["windows"]
        print(f"{cut} minus windows: median {np.median(d):+.3f}, mean {d.mean():+.3f}, higher for {(d > 0).sum()}, Wilcoxon p = {wilcoxon(d).pvalue:.4f}, mean size of change {np.abs(d).mean():.3f}")
    print("rank with windows, shifted, scenes")
    for p in got["windows"]:
        print(" ", *(f"{got[c][p][1]:5}" for c in got), " / ".join(p))
