"""Do the content groups C1 and the timing signal C3 survive without related films? Written after seeing step 10, so a check, not a test.

Run: .venv/bin/python experiments/cluster_check.py"""
import numpy as np

from clusters import group, points
from common_arc import core, read, stories
from structure import GROUPS, p_value

if __name__ == "__main__":
    names, means, center = stories(), [], core.center
    core.center = lambda x: means.append(x.mean(0)) or center(x)
    for n in names:
        read(n)
    core.center = center
    means = dict(zip(names, means))
    for label, groups in (("sequels and retellings", ["sequels", "same world", "new world"]), ("all listed pairs", list(GROUPS))):
        out = set()
        for a, b in (p for g in groups for p in GROUPS[g]):
            if not out & {a, b}:
                out.add(b)
        kept = [n for n in names if n not in out]
        ms, xs, _ = zip(*(read(n) for n in kept))
        t = np.stack([core.timeline(x, m["pct"], 2) for m, x in zip(ms, xs)])
        top = lambda y: (lambda e: e[-5:].sum() / e.sum())(np.linalg.eigvalsh(np.einsum("iqd,jqd->ij", y, y, optimize=True)))
        flat, rng = (lambda y: core.unit(y - y.mean(0))), np.random.default_rng(0)
        null = [top(flat(np.stack([np.roll(f, q, 0) for f, q in zip(t, rng.integers(0, 100, len(t)))]))) for _ in range(500)]
        print(f"Without one film of each pair, {label} ({len(kept)} left): {p_value(top(flat(t)), null)}")
        m = np.stack([means[n] for n in kept])
        whole = core.unit(m - m.mean(0))
        x = points(whole @ whole.T)
        real, k, _ = group(x)
        print(f"  content groups: {k}, silhouette {p_value(real, [group(rng.normal(size=x.shape) * x.std(0))[0] for _ in range(500)]).replace('turned', 'random cloud')}")
