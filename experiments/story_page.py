"""The public page: compare any two of the 111 stories scene by scene. The page with every plot and number is `trajectory.py compare`.

Run: .venv/bin/python experiments/story_page.py"""
import functools
import re
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

from clusters import trajectory_input
from structure import ROOT, core
from story import page

# id, first story, second story (None: against itself), button, what to look for
PRESETS = [("carrie", "Carrie_1976", "Carrie_2013", "Carrie, twice", "The same story in the same world, 37 years apart. The strongest patches lie close to the dotted line, so the scenes come in much the same order."),
           ("star-wars", "Star Wars: Episode IV - A New Hope_1977", "Star Wars: Episode VII - The Force Awakens_2015", "Star Wars IV and VII", "Known for being alike. They share many scenes, but often at different points of the story."),
           ("terminator", "The Terminator_1984", "Terminator 2: Judgment Day_1991", "The Terminator and its sequel", "A sequel that repeats its chases and its factory ending."),
           ("avatar", "Dances with Wolves_1990", "Avatar_2009", "Dances with Wolves and Avatar", "A similar plot in another world: a soldier joins the people he was sent to watch."),
           ("west-side-story", "Romeo + Juliet_1996", "West Side Story_2021", "Romeo + Juliet and West Side Story", "A retelling moved to New York that is still recognised."),
           ("hamlet", "Hamlet (the play)", "The Lion King_1994", "Hamlet and The Lion King", "A known retelling that the method misses. The patches are faint and follow no line. It sees castles and savanna, not the shared plot."),
           ("pulp-fiction", "Pulp Fiction_1994", None, "Pulp Fiction against itself", "The film ends in the coffee shop where it began. Patches away from the diagonal are places it returns to.")]

def body(snippet, heading):
    """The excerpt without the scene heading, which the page already shows."""
    return snippet.removeprefix(re.sub(r" \(\+\d+ more\)$", "", heading)).lstrip(" -.")


if __name__ == "__main__":
    names, ms, xs, means = trajectory_input()
    t = [core.timeline(x, m["pct"], 2) for m, x in zip(ms, xs)]
    whole = core.unit(means - means.mean(0))
    ij = list(combinations(range(len(t)), 2))
    with ProcessPoolExecutor(12) as pool:
        snapped = list(pool.map(functools.partial(core.snap, slide=False), [t[i] for i, _ in ij], [t[j] for _, j in ij], chunksize=32))
    step = {(1, 1): "d", (1, 0): "a", (0, 1): "b"}
    pairs = [[i, j, round(s[0], 4), round(float(whole[i] @ whole[j]), 4), "".join(step[q[0] - p[0], q[1] - p[1]] for p, q in zip(path, path[1:]))]
             for (i, j), (s, path) in zip(ij, snapped)]
    packed, at = core.pca(xs, 256)[0], {n: i for i, n in enumerate(names)}
    films = [dict(title=m["title"], pct=[round(p, 2) for p in m["pct"]], heading=m["heading"], snippet=[body(s, h) for s, h in zip(m["snippet"], m["heading"])], order=m["order"],
                  scale=float(np.abs(p).max() / 127), vectors=page.pack(p)) for m, p in zip(ms, packed)]
    presets = [dict(id=k, a=at[a], b=at[b or a], name=n, note=note) for k, a, b, n, note in PRESETS]
    out = ROOT / "out" / "story_paths.html"
    page.write_page(dict(movies=films, pairs=pairs, presets=presets), out, Path(__file__).with_name("story_page.template.html"))
    print(f"Wrote {out}, {out.stat().st_size / 1e6:.1f} MB")
