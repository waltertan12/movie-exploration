"""Show a movie's story as a path through embedding space. See README.md."""
import argparse
import re
import sys
import webbrowser
from pathlib import Path

import numpy as np

from story import core, embed, load, mask, page

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"


def plot(a) -> Path:
    movie = load.load(a.movie)
    chunks = core.chunk(movie.segments, a.chunk_words)
    if len(chunks) < 10:
        raise ValueError(f"Only {len(chunks)} chunks. Use a longer text or a smaller --chunk-words.")
    text = "\n".join(s.text for s in movie.segments)
    groups = mask.names(text, movie.speakers, CACHE / "names")
    masked = [mask.mask(c.text, groups) for c in chunks]
    print(f"{movie.title}: {len(chunks)} chunks, {len(groups)} characters masked")
    if a.show_masking:
        for i, g in enumerate(groups, 1):
            print(f"  CHAR_{i}: {', '.join(g)}")
        print("\n" + masked[len(masked) // 2])
    if a.synthetic_vectors:  # layout check only: a random walk that ignores the text
        x = core.unit(np.random.default_rng(0).normal(size=(len(chunks), 768)).cumsum(0))
    else:
        x = embed.embed(masked, CACHE / "vectors")
    x = core.center(x)
    coords, var = core.pca(x)
    order = np.random.default_rng(0).permutation(len(x))
    data = dict(
        title=movie.title, source=movie.source, chunk_words=a.chunk_words, n_chunks=len(x), smooth=a.smooth,
        model="none (random walk)" if a.synthetic_vectors else embed.MODEL, synthetic=a.synthetic_vectors,
        pct=[c.pct for c in chunks], heading=[c.heading for c in chunks], snippet=[c.text[:200] for c in chunks],
        coords=coords.tolist(), order=order.tolist(), var=var.tolist(), speed=core.speed(x).tolist(),
        speed_shuffled=core.speed(x[order]).tolist(), verdict=core.order_test(x, a.smooth))
    if a.synthetic_vectors:
        data["verdict"]["text"] = "Layout check only. These vectors are a random walk that ignores the script, so no number here means anything."
    out = ROOT / "out" / (re.sub(r"[^\w-]+", "_", movie.title) + ("_SYNTHETIC" if a.synthetic_vectors else "") + ".html")
    out.parent.mkdir(exist_ok=True)
    page.write_page(data, out)
    print(data["verdict"]["text"], *(f"  {r[0]}: real {r[1]:.4f}, shuffled {r[2]:.4f} [{r[3]:.4f}, {r[4]:.4f}], p = {r[5]:.3f}"
                                     for r in data["verdict"]["rows"]), f"Wrote {out}", sep="\n")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="search MovieSum titles")
    s.add_argument("term")
    s = sub.add_parser("plot", help="plot one movie, by title or .srt/.txt path")
    s.add_argument("movie")
    s.add_argument("--chunk-words", type=int, default=200)
    s.add_argument("--smooth", type=float, default=2.0, help="Gaussian sigma in chunks, also a slider on the page")
    s.add_argument("--show-masking", action="store_true", help="print the character list and one masked chunk")
    s.add_argument("--synthetic-vectors", action="store_true", help="fake vectors, to check the page layout only")
    s.add_argument("--open", action="store_true", help="open the page in a browser")
    a = ap.parse_args()
    try:
        if a.cmd == "list":
            print("\n".join(load.search(a.term)) or "No match")
        else:
            out = plot(a)
            if a.open:
                webbrowser.open(out.as_uri())
    except (ValueError, RuntimeError, FileNotFoundError, embed.NoAccess) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
