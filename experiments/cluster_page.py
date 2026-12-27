"""Map of the films, grouped by content, by words or by trajectory. Run experiments/clusters.py and clusters2.py first.

Run: .venv/bin/python experiments/cluster_page.py"""
import json
from pathlib import Path

import numpy as np
from sklearn.manifold import TSNE

from clusters import points
from clusters2 import typical, words
from common_arc import stories
from structure import ROOT
from story import page

# Read off the film lists after clustering. Interpretation, not output of the method.
LABELS = {"Body Heat (1981)": "Murder and investigation", "The Family Man (2000)": "Home, love and school", "Pulp Fiction (1994)": "City crime and street talk",
          "Schindler's List (1993)": "War, prison and history", "Hamlet (the play)": "Period and older English", "Avatar (2009)": "Other worlds",
          "Speed (1994)": "Modern action", "Toy Story (1995)": "Animated adventure"}

# key in the saved results: name on the page, what it means, agreement of odd and even chunks (docs/results/film-groups.md), better than random points?
MEASURES = {"content": ("Content", "Overall subject and wording of the script.", 0.59, True),
            "words": ("Plain words", "Which words a script uses, counted, with no language model.", None, False),
            "trajectory": ("Trajectory: snapped", "Similar content in the same order, up to 15% early or late.", 0.11, False),
            "T1 parts": ("Trajectory: five parts", "Similar content in each fifth of the film.", 0.05, False),
            "T2 shape": ("Trajectory: shape", "Turns away and returns at the same times, whatever the content.", 0.04, False),
            "T3 main directions": ("Trajectory: main directions", "Moves the same way along the five directions in which scenes vary most.", 0.08, False)}


def layout(s, n):
    """t-SNE from classical scaling. The default step size is too large for so few films: the 3D map never settles."""
    start = points(s)[:, :n]
    return TSNE(n, metric="precomputed", init=(start / start[:, 0].std() * 1e-4).astype(np.float32), method="exact", perplexity=15,
                learning_rate=20, max_iter=5000, random_state=0).fit_transform(np.clip(1 - s, 0, None))


def kept(s, xy, n=10):
    """Share of each film's n closest films that are still among its n closest on the map."""
    far = np.linalg.norm(xy[:, None] - xy[None], axis=2)
    np.fill_diagonal(far, np.inf)
    s = s.copy()
    np.fill_diagonal(s, -np.inf)
    a, b = np.argsort(-s)[:, :n], np.argsort(far)[:, :n]
    return round(float(np.mean([len(set(p) & set(q)) / n for p, q in zip(a, b)])), 2)


if __name__ == "__main__":
    d = {k: v for f in ("clusters.json", "clusters2.json") for k, v in json.loads((ROOT / "cache" / f).read_text()).items()}
    titles, (w, vocab), out = d["titles"], words(stories()), []
    for key, (name, about, repeat, real) in MEASURES.items():
        s, g = np.array(d[key]["likeness"]), np.array(d[key]["group"])
        cloud = typical(w, vocab, g)
        if key == "content":
            found = {int(g[titles.index(k)]): v for k, v in LABELS.items()}
            assert len(found) == g.max(), "The groups changed. Read them again and rename."
        else:
            found = {q: ", ".join(x for x, _ in cloud[q - 1][:3]) for q in range(1, g.max() + 1)}
        maps = [layout(s, n) for n in (2, 3)]
        near = [[[int(j), round(float(s[i, j]), 2)] for j in np.argsort(-s[i]) if j != i][:6] for i in range(len(s))]
        out.append(dict(name=name, about=about, repeat=repeat, real=real, g=(g - 1).tolist(), groups=[found[k] for k in sorted(found)], cloud=cloud,
                        flat=maps[0].round(2).tolist(), solid=maps[1].round(2).tolist(), kept=[kept(s, m) for m in maps], near=near))
        print(name, "closest ten kept in 2D and 3D:", out[-1]["kept"])
    path = ROOT / "out" / "film_map.html"
    page.write_page(dict(titles=titles, by=out), path, Path(__file__).with_name("cluster_page.template.html"))
    print("Wrote", path)
