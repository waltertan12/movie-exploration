"""What do films share at the same point of the story? Written after seeing step 9, so a check, not a test.

Run: .venv/bin/python experiments/common_arc.py"""
import argparse
import contextlib
import io

import numpy as np

from structure import OPTIONS, ROOT, core, off, p_value, stories, trajectory
from story import load

PARTS = {"0-5%": (0, 5), "5-20%": (5, 20), "20-40%": (20, 40), "40-60%": (40, 60), "60-80%": (60, 80), "80-95%": (80, 95), "95-100%": (95, 100)}


def read(name):
    path = str(ROOT / "data" / "books" / f"{name}.txt") if "(the " in name else name
    with contextlib.redirect_stdout(io.StringIO()):
        m, x, _ = trajectory.prepare(path, argparse.Namespace(**{**OPTIONS, "chunks": "scenes"}))
    segments = load.load(path).segments
    spoken = np.concatenate([np.full(len(s.text.split()), s.speaker is not None) for s in segments])
    ends = np.cumsum([0] + [len(c.text.split()) for c in core.scene_chunk(segments)])
    return m, x, np.array([spoken[a:b].mean() for a, b in zip(ends, ends[1:])])


def common(t, rng, turns=1000):
    f = lambda x: off(np.einsum("iqd,jqd->ij", x, x, optimize=True) / x.shape[1])
    return p_value(f(t), [f(np.stack([np.roll(a, k, 0) for a, k in zip(t, rng.integers(0, t.shape[1], len(t)))])) for _ in range(turns)])


if __name__ == "__main__":
    names, rng = stories(), np.random.default_rng(0)
    ms, xs, talk = zip(*(read(n) for n in names))
    t = np.stack([core.timeline(x, m["pct"], 2) for m, x in zip(ms, xs)])
    share = np.stack([np.interp(np.linspace(0, 100, 100), m["pct"], d) for m, d in zip(ms, talk)]).mean(0)
    print("Share of spoken words by tenth:", " ".join(f"{v:.2f}" for v in share.reshape(10, -1).mean(1)))
    flat = []
    for x, d in zip(xs, talk):  # remove from each film the direction that goes with its share of dialogue
        d = d - d.mean()
        flat.append(core.center(x - np.outer(d, d @ x) / max(d @ d, 1e-9)))
    u = np.stack([core.timeline(x, m["pct"], 2) for m, x in zip(ms, flat)])
    print("Common content:", common(t, rng))
    print("  dialogue share removed:", common(u, rng))
    print("  and without first and last 10%:", common(u[:, 10:-10], rng))
    inner = lambda v: off((lambda r: r @ r.T)(np.stack([core.shapes(f[10:-10])[0] for f in v])))
    print(f"Common shape without first and last 10%: {inner(t):.4f}")
    mean = core.unit(np.stack([t[:, int(a):int(b)].mean((0, 1)) for a, b in PARTS.values()]))
    print("Cosine between the average film's parts:\n         " + " ".join(f"{k:>8}" for k in PARTS))
    for k, row in zip(PARTS, mean @ mean.T):
        print(f"{k:>8} " + " ".join(f"{v:8.2f}" for v in row))
    for k, v in zip(PARTS, mean):
        best = sorted(((float(c), i, j) for i, x in enumerate(xs) for j, c in enumerate(x @ v)), reverse=True)
        a, b = PARTS[k]
        inside = np.mean([a <= ms[i]["pct"][j] < b for _, i, j in best[:200]])
        print(f"\nMost typical of {k} ({inside:.0%} of the top 200 chunks sit there, {(b - a)}% by chance)")
        seen = set()
        for c, i, j in best:
            if i not in seen:
                seen.add(i)
                print(f"  {c:.2f} {ms[i]['title']}, {ms[i]['pct'][j]:.0f}%: {ms[i]['snippet'][j][:150]}")
            if len(seen) == 7:
                break
