"""Do films form groups by content, by trajectory, or by both? Rule: docs/plan.md, step 10.

Run: .venv/bin/python experiments/clusters.py"""
import functools
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.metrics import adjusted_rand_score, silhouette_score

from common_arc import core, read, stories
from structure import GROUPS, ROOT, p_value


def points(s):
    """Coordinates whose distances follow a likeness matrix (classical scaling, positive part)."""
    j = np.eye(len(s)) - 1 / len(s)
    v, u = np.linalg.eigh(j @ s @ j)
    keep = v > 1e-9
    return (u[:, keep] * np.sqrt(v[keep]))[:, ::-1]


def group(x):
    tree = linkage(x, "ward")
    best = max((silhouette_score(x, g), k) for k in range(3, 9) for g in [fcluster(tree, k, "maxclust")])
    return best[0], best[1], fcluster(tree, best[1], "maxclust")


def units(s):
    v = s[np.triu_indices(len(s), 1)]
    out = (s - v.mean()) / v.std()
    np.fill_diagonal(out, out[~np.eye(len(s), dtype=bool)].max())
    return out


def matrices(raw, pcts):
    """`raw` holds each film's chunk vectors before centering."""
    means = np.stack([r.mean(0) for r in raw])
    whole = core.unit(means - means.mean(0))
    t = np.stack([core.timeline(core.center(r), p, 2) for r, p in zip(raw, pcts)])
    t = core.unit(t - t.mean(0))
    ij = list(combinations(range(len(t)), 2))
    with ProcessPoolExecutor(12) as pool:
        v = [r[0][0] for r in pool.map(functools.partial(core.snap, slide=False), [t[i] for i, _ in ij], [t[j] for _, j in ij], chunksize=32)]
    s = np.eye(len(t))
    s[tuple(np.array(ij).T)] = v
    s = np.maximum(s, s.T)
    return {"content": whole @ whole.T, "trajectory": s, "both": (units(whole @ whole.T) + units(s)) / 2}, t


def trajectory_input():
    """Names, page data, centered vectors and the mean each film had before centering."""
    names, means, center = stories(), [], core.center
    core.center = lambda x: means.append(x.mean(0)) or center(x)
    ms, xs, _ = zip(*(read(n) for n in names))
    core.center = center
    return names, ms, xs, np.stack(means)


if __name__ == "__main__":
    names, kept = stories(), []
    center = core.center
    core.center = lambda x: kept.append(x) or center(x)  # keep the vectors from before centering
    ms = [read(n)[0] for n in names]
    core.center = center
    pcts = [np.array(m["pct"]) for m in ms]
    full, t = matrices(kept, pcts)
    halves = [matrices([r[k::2] for r in kept], [p[k::2] for p in pcts])[0] for k in (0, 1)]
    rng, save = np.random.default_rng(0), {}
    for name, s in full.items():
        x = points(s)
        real, k, g = group(x)
        null = [group(rng.normal(size=x.shape) * x.std(0))[0] for _ in range(500)]
        a, b = (group(points(h[name])) for h in halves)
        fixed = [fcluster(linkage(points(h[name]), "ward"), k, "maxclust") for h in halves]
        up = np.triu_indices(len(s), 1)
        print(f"\n=== {name}: {k} groups ===\nC1 silhouette {p_value(real, null).replace('turned', 'random cloud')}"
              f"\nC2 agreement of odd and even chunks: {adjusted_rand_score(a[2], b[2]):.2f} ({a[1]} and {b[1]} groups), at {k} groups each {adjusted_rand_score(*fixed):.2f}."
              f" Likeness itself correlates {np.corrcoef(halves[0][name][up], halves[1][name][up])[0, 1]:.2f}")
        at = {n: i for i, n in enumerate(names)}
        for label, pairs in GROUPS.items():
            print(f"  {label}: {sum(g[at[a]] == g[at[b]] for a, b in pairs)} of {len(pairs)} pairs in one group")
        chance = np.mean(g[:, None] == g[None])
        print(f"  any two films: {chance:.0%}")
        for c in range(1, k + 1):
            inside = np.flatnonzero(g == c)
            o = inside[np.argsort(-s[np.ix_(inside, inside)].mean(1))]
            print(f"  {c} ({len(o)}): " + ", ".join(ms[i]["title"] for i in o))
        save[name] = dict(likeness=s.tolist(), group=g.tolist())
    print("\nAgreement of content and trajectory groups:", round(adjusted_rand_score(save["content"]["group"], save["trajectory"]["group"]), 2))
    top = lambda x: (lambda e: e[-5:].sum() / e.sum())(np.linalg.eigvalsh(np.einsum("iqd,jqd->ij", x, x, optimize=True)))
    null = []
    for _ in range(1000):
        y = np.stack([np.roll(f, q, 0) for f, q in zip(t, rng.integers(0, 100, len(t)))])
        null.append(top(core.unit(y - y.mean(0))))
    print("C3 trajectory types:", p_value(top(t), null))
    (ROOT / "cache" / "clusters.json").write_text(json.dumps(dict(titles=[m["title"] for m in ms], **save)))
