"""Map of the films by content, with each film's closest films by content and by trajectory. Run experiments/clusters.py first.

Run: .venv/bin/python experiments/cluster_page.py"""
import json
from pathlib import Path

import numpy as np
from sklearn.manifold import TSNE

from structure import ROOT, trajectory
from story import page

# Read off the film lists after clustering. Interpretation, not output of the method.
LABELS = {"Body Heat (1981)": "Murder and investigation", "The Family Man (2000)": "Home, love and school", "Pulp Fiction (1994)": "City crime and street talk",
          "Schindler's List (1993)": "War, prison and history", "Hamlet (the play)": "Period and older English", "Avatar (2009)": "Other worlds",
          "Speed (1994)": "Modern action", "Toy Story (1995)": "Animated adventure"}

if __name__ == "__main__":
    d = json.loads((ROOT / "cache" / "clusters.json").read_text())
    titles, group = d["titles"], np.array(d["content"]["group"])
    name = {int(group[titles.index(k)]): v for k, v in LABELS.items()}
    assert len(name) == group.max(), "The groups changed. Read them again and rename."
    content, timing = (np.array(d[k]["likeness"]) for k in ("content", "trajectory"))
    xy = TSNE(metric="precomputed", init="random", perplexity=15, random_state=0).fit_transform(np.clip(1 - content, 0, None))
    near = lambda s, i: [[int(j), round(float(s[i, j]), 2)] for j in np.argsort(-s[i]) if j != i][:6]
    films = [dict(title=t, g=int(group[i]) - 1, x=round(float(xy[i, 0]), 2), y=round(float(xy[i, 1]), 2), content=near(content, i), path=near(timing, i)) for i, t in enumerate(titles)]
    out = ROOT / "out" / "film_map.html"
    page.write_page(dict(films=films, groups=[name[k] for k in sorted(name)]), out, Path(__file__).with_name("cluster_page.template.html"))
    print("Wrote", out)
