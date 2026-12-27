"""Which chunk size separates known pairs best, and is any structure shared by all films? Rule: docs/plan.md, step 9.

Run: .venv/bin/python experiments/structure.py"""
import argparse
import contextlib
import functools
import io
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

import letterboxd as L
import retellings as T
from similar_films import CONTROL, OPTIONS, SEQUELS, SIMILAR, trajectory
from story import core

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {"similar": SIMILAR + L.NEW_SIMILAR, "sequels": SEQUELS + L.NEW_SEQUELS, "same world": T.SAME_WORLD, "new world": T.NEW_WORLD}
TURNS = 2000


def stories():
    listed = [l.rstrip("\n").split("\t")[1] for l in open(ROOT / "experiments" / "letterboxd.tsv") if l[0] != "#"]
    return [n for n in dict.fromkeys([n for g in GROUPS.values() for p in g for n in p] + listed) if n != CONTROL[1]]


def timelines(names, size):
    a = argparse.Namespace(**{**OPTIONS, "chunks": "scenes", "chunk_words": size})
    with contextlib.redirect_stdout(io.StringIO()):
        got = [trajectory.prepare(str(ROOT / "data" / "books" / f"{n}.txt") if "(the " in n else n, a) for n in names]
    print(f"{size} words: {np.median([len(x) for _, x, _ in got]):.0f} chunks in a typical film")
    return np.stack([core.timeline(x, m["pct"], 400 / size) for m, x, _ in got])


def off(m):
    return m[np.triu_indices(len(m), 1)].mean()


def p_value(real, null):
    return f"{real:.4f}, turned {np.mean(null):.4f} [{np.quantile(null, .025):.4f}, {np.quantile(null, .975):.4f}], p = {(1 + (np.array(null) >= real).sum()) / (1 + len(null)):.4f}"


def abruptness(t, w=8):
    """How different the last w points are from the next w, allowing for how varied each side is. One value per moment."""
    c = t @ t.T
    out = []
    for i in range(w, len(t) - w + 1):
        a, b = slice(i - w, i), slice(i, i + w)
        out.append((c[a, a].mean() + c[b, b].mean()) / 2 - c[a, b].mean())
    out = np.array(out)
    return (out - out.mean()) / out.std()


def structure(t):
    n, q, d = t.shape
    rng = np.random.default_rng(0)
    turns = rng.integers(0, q, (TURNS, n))
    mean_cos = lambda x: ((x.sum(0) ** 2).sum(1) - n) / (n * (n - 1))  # all pairs, at each position
    turned = np.stack([mean_cos(np.stack([np.roll(f, k, 0) for f, k in zip(t, ks)])) for ks in turns])
    real = mean_cos(t)
    print("  S1 common content by position:", p_value(real.mean(), turned.mean(1)))
    print("     without first and last 10%:", p_value(real[10:-10].mean(), turned[:, 10:-10].mean(1)))
    print("     by tenth of the story:", " ".join(f"{v:.3f}" for v in real.reshape(10, -1).mean(1)), f"(turned {turned.mean():.3f})")
    s = np.stack([core.shapes(f, range(q)) for f in t]).astype(np.float32)
    top3 = lambda g: np.linalg.eigvalsh(g)[-3:].sum() / n
    grams = [(lambda r: r @ r.T)(s[np.arange(n), ks]) for ks in np.vstack([np.zeros(n, int), turns])]
    print("  S2 one common shape:", p_value(off(grams[0]), [off(g) for g in grams[1:]]))
    print("  S3 three types of shape:", p_value(top3(grams[0]), [top3(g) for g in grams[1:]]))
    curves = np.stack([abruptness(f) for f in t])
    at = np.arange(curves.shape[1]) + 8
    near = np.abs(at[:, None] - [25, 50, 75]).min(1) <= 3
    score = lambda c: c[near].mean() - c[~near].mean()
    spin = rng.integers(0, len(at), (TURNS, n))
    null = [np.stack([np.roll(c, k) for c, k in zip(curves, ks)]).mean(0) for ks in spin]
    mean = curves.mean(0)
    print("  S4 act breaks at 25, 50, 75%:", p_value(score(mean), [score(c) for c in null]))
    print("     any fixed positions (spread of the mean curve):", p_value(mean.std(), [c.std() for c in null]))
    print("     mean curve every 7%:", " ".join(f"{a}%:{v:+.2f}" for a, v in list(zip(at, mean))[::7]))


if __name__ == "__main__":
    names = stories()
    at, ij = {n: i for i, n in enumerate(names)}, list(combinations(range(len(names)), 2))
    print(len(names), "stories,", len(ij), "pairs")
    t = {size: timelines(names, size) for size in (200, 500, 1000)}
    t["mixed"] = np.concatenate([t[200], t[500], t[1000]], axis=2) / np.sqrt(3)
    listed, z, rank = [p for g in GROUPS.values() for p in g], {}, {}
    for size, x in t.items():
        with ProcessPoolExecutor(12) as pool:
            v = np.array([r[0][0] for r in pool.map(functools.partial(core.snap, slide=False), [x[i] for i, _ in ij], [x[j] for _, j in ij], chunksize=32)])
        s = np.zeros((len(names),) * 2)
        s[tuple(np.array(ij).T)] = v
        s += s.T
        score = np.array([s[at[a], at[b]] for a, b in listed])
        z[size], rank[size] = (score - v.mean()) / v.std(), [1 + int((v > k).sum()) for k in score]
    print("\nSnapped score of the listed pairs, in null units (mean by group)")
    for size in t:
        k, parts = 0, []
        for g, ps in GROUPS.items():
            parts.append(f"{g} {z[size][k:k + len(ps)].mean():+.2f}")
            k += len(ps)
        d = z[size] - z[200]
        test = "" if size == 200 else f" | against 200: median {np.median(d):+.3f}, higher for {(d > 0).sum()} of {len(d)}, p = {wilcoxon(d).pvalue:.4f}"
        print(f"  {size}: " + ", ".join(parts) + test)
    print("Ranks at", *t)
    for k, p in enumerate(listed):
        print(" ", *(f"{rank[size][k]:5}" for size in t), " / ".join(p))
    for size, x in t.items():
        print(f"\nStructure at {size}")
        structure(x)
