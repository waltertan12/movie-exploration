"""Other ways to group films by trajectory, and grouping by plain words. Rule: docs/plan.md, step 11. Run experiments/clusters.py first.

Run: .venv/bin/python experiments/clusters2.py"""
import json
import re

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score

from clusters import group, points
from common_arc import core, read, stories, trajectory
from story import load, mask
from structure import GROUPS, ROOT, p_value


def cosine(x):
    x = core.unit(x.reshape(len(x), -1))
    return x @ x.T


def curves(xs, t, k=5):
    """Each film as k curves: its timeline along the k main directions of all chunks, films weighted equally."""
    stack = np.vstack([x / np.sqrt(len(x)) for x in xs])
    axes = np.linalg.eigh(stack.T @ stack)[1][:, ::-1][:, :k]
    c = t @ axes
    return c - c.mean(1, keepdims=True), axes


def measures(raw, pcts):
    xs = [core.center(r) for r in raw]
    t = np.stack([core.timeline(x, p, 2) for x, p in zip(xs, pcts)])
    flat = t - t.mean(0)
    parts = flat.reshape(len(t), 5, 20, -1).mean(2)
    shape = np.stack([core.shapes(f)[0] for f in t])
    c, axes = curves(xs, t)
    return {"T1 parts": cosine(parts), "T2 shape": cosine(shape - shape.mean(0)), "T3 main directions": cosine(c - c.mean(0))}, c, axes


def texts(names):
    out = []
    for n in names:
        movie = load.load(str(ROOT / "data" / "books" / f"{n}.txt") if "(the " in n else n)
        text, groups = trajectory.find_names(movie)
        out.append(" ".join(mask.mask(text, groups).split()))
    return out


def words(names):
    """TF-IDF over whole films: one row per film, one column per word."""
    vec = TfidfVectorizer(stop_words="english", min_df=3, sublinear_tf=True, token_pattern=r"(?u)\b(?!char_)[a-zA-Z]{3,}\b")
    w = vec.fit_transform(texts(names)).toarray()
    return w, vec.get_feature_names_out()


# Racial slurs, and script formatting. Still counted when films are compared, only not displayed.
HIDDEN = re.compile(r"nigg|negro|^(?:cont|continuous|closeup|int|ext|angle|omit)$")


def typical(w, vocab, g, n=24):
    """Words more used in a group than outside it, and used by at least a third of its films. Size 1 is the most typical."""
    out, shown = [], np.array([not HIDDEN.search(v) for v in vocab])
    for q in range(1, max(g) + 1):
        a, b = w[g == q], w[g != q]
        d = (a.mean(0) - b.mean(0)) * ((a > 0).mean(0) >= 1 / 3) * shown
        out.append([[str(vocab[i]), round(float(d[i] / d.max()), 2)] for i in np.argsort(-d)[:n]])
    return out


if __name__ == "__main__":
    names, raw, center = stories(), [], core.center
    core.center = lambda x: raw.append(x) or center(x)
    ms = [read(n)[0] for n in names]
    core.center = center
    pcts = [np.array(m["pct"]) for m in ms]
    full, c, axes = measures(raw, pcts)
    halves = [measures([r[k::2] for r in raw], [p[k::2] for p in pcts])[0] for k in (0, 1)]
    out = set()
    for a, b in (p for g in ("sequels", "same world", "new world") for p in GROUPS[g]):
        if not out & {a, b}:
            out.add(b)
    apart = [i for i, n in enumerate(names) if n not in out]
    old = json.loads((ROOT / "cache" / "clusters.json").read_text())
    content, content_group = np.array(old["content"]["likeness"]), np.array(old["content"]["group"])
    up, rng, save, at = np.triu_indices(len(names), 1), np.random.default_rng(0), {}, {n: i for i, n in enumerate(names)}

    def c1(s):
        x = points(s)
        real, k, g = group(x)
        return p_value(real, [group(rng.normal(size=x.shape) * x.std(0))[0] for _ in range(500)]).replace("turned", "random cloud"), k, g

    for name, s in full.items():
        text, k, g = c1(s)
        fixed = [fcluster(linkage(points(h[name]), "ward"), k, "maxclust") for h in halves]
        free = [group(points(h[name]))[2] for h in halves]
        print(f"\n=== {name}: {k} groups ===\nC1 {text}\n   without related films: {c1(s[np.ix_(apart, apart)])[0]}")
        print(f"C2 {adjusted_rand_score(*free):.2f}, at {k} groups each {adjusted_rand_score(*fixed):.2f}. Likeness itself {np.corrcoef(halves[0][name][up], halves[1][name][up])[0, 1]:.2f}."
              f" Agrees with content groups {adjusted_rand_score(g, content_group):.2f}, content likeness {np.corrcoef(s[up], content[up])[0, 1]:.2f}")
        for label, pairs in GROUPS.items():
            v = np.array([s[at[a], at[b]] for a, b in pairs])
            print(f"  {label}: mean {(v.mean() - s[up].mean()) / s[up].std():+.2f} sd")
        for q in range(1, k + 1):
            print(f"  {q} ({(g == q).sum()}): " + ", ".join(ms[i]["title"] for i in np.flatnonzero(g == q)))
        save[name] = dict(likeness=s.tolist(), group=g.tolist())

    w, vocab = words(names)
    s = cosine(w - w.mean(0))
    g8 = fcluster(linkage(points(s), "ward"), 8, "maxclust")
    print(f"\n=== W1 words ===\n8 groups against content groups: {adjusted_rand_score(g8, content_group):.2f}. Likeness correlates {np.corrcoef(s[up], content[up])[0, 1]:.2f}. C1 {c1(s)[0]}")
    for label, pairs in GROUPS.items():
        print(f"  {label}: words {np.mean([(s[at[a], at[b]] - s[up].mean()) / s[up].std() for a, b in pairs]):+.2f} sd, embedding {np.mean([(content[at[a], at[b]] - content[up].mean()) / content[up].std() for a, b in pairs]):+.2f} sd")
    for q in range(1, 9):
        print(f"  {q} ({(g8 == q).sum()}): " + ", ".join(ms[i]["title"] for i in np.flatnonzero(g8 == q)))
    save["words"] = dict(likeness=s.tolist(), group=g8.tolist())

    print("\nTypical words of the content groups")
    for q, found in enumerate(typical(w, vocab, content_group), 1):
        print(f"  {q}: " + ", ".join(x for x, _ in found[:14]))
    # what each main direction means: the chunks at its two ends
    xs = [center(r) for r in raw]
    print("\nMain directions, most extreme chunk of six films at each end")
    for k in range(5):
        for sign in (1, -1):
            best = sorted(((float((x @ axes[:, k] * sign).max()), i, int((x @ axes[:, k] * sign).argmax())) for i, x in enumerate(xs)), reverse=True)[:6]
            print(f"  {k + 1}{'+' if sign > 0 else '-'} " + " | ".join(f"{ms[i]['title']} {ms[i]['pct'][j]:.0f}%: {ms[i]['snippet'][j][:110]}" for _, i, j in best))
    save["curves"] = c.tolist()
    (ROOT / "cache" / "clusters2.json").write_text(json.dumps(save))
