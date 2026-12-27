"""What does subtracting each film's average vector do to the trajectory score? Descriptive, no rule was set before.

Run: .venv/bin/python experiments/subtract_average.py"""
import functools
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.metrics import adjusted_rand_score

from clusters import points
from common_arc import core, read, stories
from structure import GROUPS, ROOT


def snapped(t):
    ij = list(combinations(range(len(t)), 2))
    with ProcessPoolExecutor(12) as pool:
        v = [r[0][0] for r in pool.map(functools.partial(core.snap, slide=False), [t[i] for i, _ in ij], [t[j] for _, j in ij], chunksize=32)]
    s = np.eye(len(t))
    s[tuple(np.array(ij).T)] = v
    return np.maximum(s, s.T)


def variants(raw, pcts):
    line = lambda xs: np.stack([core.timeline(x, p, 2) for x, p in zip(xs, pcts)])
    everything = np.mean([r.mean(0) for r in raw], 0)  # the average of all films, so that unrelated films score near 0
    own = line([core.center(r) for r in raw])
    return {"film's average kept": line([core.unit(r - everything) for r in raw]), "film's average subtracted": own, "and the average story subtracted": core.unit(own - own.mean(0))}


if __name__ == "__main__":
    names, raw, center = stories(), [], core.center
    core.center = lambda x: raw.append(x) or center(x)
    pcts = [np.array(read(n)[0]["pct"]) for n in names]
    core.center = center
    at, up = {n: i for i, n in enumerate(names)}, np.triu_indices(len(names), 1)
    old = json.loads((ROOT / "cache" / "clusters.json").read_text())["content"]
    content, group = np.array(old["likeness"]), old["group"]
    full = variants(raw, pcts)
    odd, even = (variants([r[k::2] for r in raw], [p[k::2] for p in pcts]) for k in (0, 1))
    cut = lambda s: fcluster(linkage(points(s), "ward"), 8, "maxclust")
    for k in full:
        s, a, b = snapped(full[k]), snapped(odd[k]), snapped(even[k])
        z = lambda ps: np.mean([(s[at[x], at[y]] - s[up].mean()) / s[up].std() for x, y in ps])
        print(f"{k}: correlates with content {np.corrcoef(s[up], content[up])[0, 1]:.2f}. 8 groups: odd against even {adjusted_rand_score(cut(a), cut(b)):.2f}, "
              f"against content groups {adjusted_rand_score(cut(s), group):.2f}. Known pairs in sd: " + ", ".join(f"{g} {z(p):+.2f}" for g, p in GROUPS.items()))
