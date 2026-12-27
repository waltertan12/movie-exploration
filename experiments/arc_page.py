"""A page that places every moment of a film on the average story, learned from the other films. Step 9 follow-up.

Run: .venv/bin/python experiments/arc_page.py"""
from pathlib import Path

import numpy as np

from common_arc import core, read, stories
from structure import GROUPS, ROOT
from story import page

BINS, TURNS = 20, 200


def place(t, xs, ms, related, shift=None):
    """Per film: cosine of each of its 100 moments with each 5% of the average of the unrelated other films."""
    if shift is not None:
        t = np.stack([np.roll(f, k, 0) for f, k in zip(t, shift)])
    parts = t.reshape(len(t), BINS, -1, t.shape[2]).mean(2)
    total = parts.sum(0)
    return [core.unit(core.center(total - parts[list(related[i])].sum(0))) for i in range(len(t))]


def rank_with_time(c):
    g = c.argmax(1)
    return np.corrcoef(g, np.arange(len(g)))[0, 1] if g.std() else 0.0


if __name__ == "__main__":
    names = stories()
    at = {n: i for i, n in enumerate(names)}
    related = [{i} for i in range(len(names))]
    for a, b in (p for g in GROUPS.values() for p in g):
        related[at[a]].add(at[b])
        related[at[b]].add(at[a])
    ms, xs, _ = zip(*(read(n) for n in names))
    t = np.stack([core.timeline(x, m["pct"], 2) for m, x in zip(ms, xs)])
    maps = np.stack([f @ arc.T for f, arc in zip(t, place(t, xs, ms, related))])
    r = np.array([rank_with_time(c) for c in maps])
    rng, null = np.random.default_rng(0), []
    for _ in range(TURNS):
        arcs = place(t, xs, ms, related, rng.integers(0, 100, len(t)))
        null.append(np.mean([rank_with_time(f @ arc.T) for f, arc in zip(t, arcs)]))
    print(f"Guessed against true position, film left out: mean {r.mean():.2f}, above 0 in {(r > 0).mean():.0%}. Average learned from turned films: "
          f"mean {np.mean(null):.2f} [{np.quantile(null, .025):.2f}, {np.quantile(null, .975):.2f}], p = {(1 + (np.array(null) >= r.mean()).sum()) / (1 + TURNS):.3f}")
    o = np.argsort(-r)
    print("Most typical:", ", ".join(f"{ms[i]['title']} {r[i]:.2f}" for i in o[:12]))
    print("Least typical:", ", ".join(f"{ms[i]['title']} {r[i]:.2f}" for i in o[::-1][:12]))
    near = [np.abs(np.array(m["pct"])[None] - np.arange(100)[:, None] * 100 / 99).argmin(1) for m in ms]
    data = dict(mean=maps.mean(0).T.round(3).tolist(), median=round(float(np.median(r)), 2),
                films=[dict(title=ms[i]["title"], r=round(float(r[i]), 2), z=maps[i].T.round(2).tolist(),
                            text=[ms[i]["snippet"][k][:140] for k in near[i]]) for i in o])
    out = ROOT / "out" / "average_story.html"
    page.write_page(data, out, Path(__file__).with_name("arc_page.template.html"))
    print("Wrote", out)
