"""Show a movie's story as a path through embedding space. See README.md."""
import argparse
import base64
import re
import sys
import webbrowser
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

from story import core, embed, load, mask, page

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"


def find_names(movie: load.Movie) -> tuple[str, list[list[str]]]:
    text = "\n".join(s.text for s in movie.segments)
    return text, mask.names(text, movie.speakers, CACHE / "names")


def prepare(name: str, a) -> tuple[dict, np.ndarray, np.ndarray]:
    """Everything about one movie that does not depend on the others: page text centered vectors, and the mean that was removed."""
    movie = load.load(name)
    chunks = (core.scene_chunk if a.chunks == "scenes" else core.chunk)(movie.segments, a.chunk_words)
    if len(chunks) < 10:
        raise ValueError(f"{movie.title}: only {len(chunks)} chunks. Use a longer text or a smaller --chunk-words.")
    text, groups = find_names(movie)
    masked = [mask.mask(c.text, groups) for c in chunks]
    print(f"{movie.title}: {len(chunks)} chunks, {len(groups)} characters masked", flush=True)
    if a.show_masking:
        for i, g in enumerate(groups, 1):
            print(f"  CHAR_{i}: {', '.join(g)}")
        print("\n" + masked[len(masked) // 2])
    if a.synthetic_vectors:  # layout check only: a random walk that ignores the text
        x = core.unit(np.random.default_rng(len(text)).normal(size=(len(chunks), 768)).cumsum(0))
    else:
        x = embed.embed(masked, CACHE / "vectors")
    mean, x = x.mean(0), core.center(x)
    order = np.random.default_rng(0).permutation(len(x))
    return dict(title=re.sub(r"_(\d{4})$", r" (\1)", movie.title), source=movie.source, pct=[c.pct for c in chunks],
                heading=[c.heading for c in chunks], snippet=[c.text[:200] for c in chunks], order=order.tolist(),
                speed=core.speed(x).tolist(), speed_shuffled=core.speed(x[order]).tolist()), x, mean


def pack(x: np.ndarray) -> str:
    """Vectors as signed bytes, so the page can draw exact heatmaps for any pair of films at any smoothing."""
    return base64.b64encode(np.round(x / np.abs(x).max() * 127).astype(np.int8).tobytes()).decode()


def compare(a: np.ndarray, b: np.ndarray) -> list:
    """All scores for two timelines. The curve and the snapped path are packed, since a page can hold thousands of pairs."""
    snapped, path = core.snap(a, b)
    steps = "".join({(1, 1): "d", (1, 0): "a", (0, 1): "b"}[q[0] - p[0], q[1] - p[1]] for p, q in zip(path, path[1:]))
    curve = base64.b64encode(np.round((a * b).sum(1) * 127).astype(np.int8).tobytes()).decode()
    return [*core.similarity(a, b), *core.shape_similarity(a, b), curve, *snapped, steps]


def build(names: list[str], a) -> tuple[Path, list]:
    with ThreadPoolExecutor(8) as pool:  # Haiku is the slow step, so ask about all movies at once. Answers are cached
        list(pool.map(lambda n: find_names(load.load(n)), names))
    movies, xs, means = zip(*(prepare(n, a) for n in names))
    if len({m["title"] for m in movies}) < len(movies):
        raise ValueError("The same movie is listed twice.")
    coords, var = core.pca(xs)
    for m, x, c in zip(movies, xs, coords):
        m.update(coords=c.round(4).tolist(), verdict=core.order_test(x, c, a.smooth))
        if a.synthetic_vectors:
            m["verdict"]["text"] = "Layout check only. These vectors are a random walk that ignores the script, so no number here means anything."
    lines = [core.timeline(x, m["pct"], a.smooth) for m, x in zip(movies, xs)]
    means = np.stack(means)
    whole = core.unit(means - means.mean(0))
    ij = list(combinations(range(len(xs)), 2))
    with ProcessPoolExecutor(12) as pool:
        scores = pool.map(compare, [lines[i] for i, _ in ij], [lines[j] for _, j in ij], chunksize=8)
        pairs = sorted(([i, j, *s, float(whole[i] @ whole[j])] for (i, j), s in zip(ij, scores)), key=lambda r: -r[2])
    if len(xs) > 30:  # keep the page small: the 256 strongest directions are enough to draw heatmaps
        packed = core.pca(xs, 256)[0]
        err = max(np.abs(core.unit(p) @ core.unit(p).T - x @ x.T).mean() for p, x in zip(packed, xs))
        print(f"Heatmaps on the page use 256 of {xs[0].shape[1]} dimensions. Largest mean error in cosine for a film: {err:.3f}")
    else:
        packed = xs
    for m, x in zip(movies, packed):
        m["vectors"] = pack(x)
    name = a.out or ("compare_" if len(movies) > 1 else "") + "_vs_".join(m["title"] for m in movies)[:100]
    out = ROOT / "out" / (re.sub(r"[^\w-]+", "_", name).strip("_") + ("_SYNTHETIC" if a.synthetic_vectors else "") + ".html")
    out.parent.mkdir(exist_ok=True)
    page.write_page(dict(movies=movies, pairs=pairs, var=var.tolist(), smooth=a.smooth, chunk_words=a.chunk_words, chunks=a.chunks, synthetic=a.synthetic_vectors,
                         model="none (random walk)" if a.synthetic_vectors else embed.MODEL), out)
    print(f"Variance explained: 2 components {var[:2].sum():.1%}, 3 components {var.sum():.1%}")
    for m in movies:
        print(f"{m['title']}: {m['verdict']['text']}")
        for r in m["verdict"]["rows"]:
            print(f"  {r[0]}: real {r[1]:.4f}, shuffled {r[2]:.4f} [{r[3]:.4f}, {r[4]:.4f}], p = {r[5]:.3f}")
    for k, (i, j, score, mean, high, p, shape, shape_p, _, snapped, snap_p, _, whole) in enumerate(pairs[:200], 1):
        print(f"{k:3}. similarity {score:+.3f} (slid in time {mean:+.3f}, 97.5% {high:+.3f}, p = {p:.2f}), shape {shape:+.3f} (p = {shape_p:.2f}), snapped {snapped:+.3f} (p = {snap_p:.2f}), whole film {whole:+.3f}  {movies[i]['title']} / {movies[j]['title']}")
    print(f"Wrote {out}")
    return out, pairs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="search MovieSum titles")
    s.add_argument("term")
    opts = argparse.ArgumentParser(add_help=False)
    opts.add_argument("--out", help="page name, without .html")
    opts.add_argument("--chunk-words", type=int, default=200)
    opts.add_argument("--chunks", choices=["scenes", "words"], default="scenes", help="follow the scenes, or cut every --chunk-words words")
    opts.add_argument("--smooth", type=float, default=2.0, help="Gaussian sigma in chunks, also a slider on the page")
    opts.add_argument("--show-masking", action="store_true", help="print the character list and one masked chunk")
    opts.add_argument("--synthetic-vectors", action="store_true", help="fake vectors, to check the page layout only")
    opts.add_argument("--open", action="store_true", help="open the page in a browser")
    sub.add_parser("plot", help="plot one movie, by title or .srt/.txt path", parents=[opts]).add_argument("movies", nargs=1, metavar="movie")
    sub.add_parser("compare", help="overlay several movies on shared axes", parents=[opts]).add_argument("movies", nargs="+", metavar="movie")
    a = ap.parse_args()
    try:
        if a.cmd == "list":
            print("\n".join(load.search(a.term)) or "No match")
        else:
            out, _ = build(a.movies, a)
            if a.open:
                webbrowser.open(out.as_uri())
    except (ValueError, RuntimeError, FileNotFoundError, embed.NoAccess) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
