"""Chunking and the maths. Nothing here knows about files, models or plots."""
import re
from collections import Counter
from dataclasses import dataclass

import numpy as np


@dataclass
class Chunk:
    text: str
    heading: str
    pct: float  # middle of the chunk, as % of all words


def chunk(segments, size: int = 200) -> list[Chunk]:
    """Equal, non-overlapping word windows. A tail under half a window joins the previous chunk."""
    words = [(w, s.heading) for s in segments for w in s.text.split()]
    starts = list(range(0, len(words), size))
    if len(starts) > 1 and len(words) - starts[-1] < size / 2:
        starts.pop()
    out = []
    for a, b in zip(starts, starts[1:] + [len(words)]):
        heads = Counter(h for _, h in words[a:b])
        more = f" (+{len(heads) - 1} more)" if len(heads) > 1 else ""
        out.append(Chunk(" ".join(w for w, _ in words[a:b]), heads.most_common(1)[0][0] + more,
                         100 * (a + b) / 2 / len(words)))
    return out


def scene_chunk(segments, size: int = 200) -> list[Chunk]:
    """Chunks of about `size` words that follow the scenes: short scenes are joined, long ones are split between speeches.

    Picks the set of cuts with the lowest total cost. A chunk costs (words / size - 1) squared. A cut costs nothing
    between scenes, 0.5 inside a scene and 0.6 inside a speech, where it falls between sentences."""
    atoms, cut = [], []  # pieces that are never split, and what it costs to cut before each
    for s in segments:
        words = s.text.split()
        parts = [p.split() for p in re.split(r"(?<=[.!?])\s+", " ".join(words))] if len(words) > 50 else [words]
        parts = [p[i:i + 100] for p in parts for i in range(0, len(p), 100)]  # text without full stops
        for k, p in enumerate(parts):
            atoms.append((p, s.heading))
            cut.append(0.6 if k else 0.0 if s.text == s.heading else 0.5)
    ends = np.cumsum([0] + [len(p) for p, _ in atoms])
    best, back = [0.0], [0]
    for j in range(1, len(ends)):
        options = []
        for i in range(j - 1, -1, -1):
            n = ends[j] - ends[i]
            if n > 3 * size and options:
                break
            options.append((best[i] + (cut[i] if i else 0) + (n / size - 1) ** 2, i))
        cost, i = min(options)
        best.append(cost)
        back.append(i)
    out, j = [], len(atoms)
    while j:
        i = back[j]
        heads = Counter()
        for p, h in atoms[i:j]:
            heads[h] += len(p)
        more = f" (+{len(heads) - 1} more)" if len(heads) > 1 else ""
        out.append(Chunk(" ".join(w for p, _ in atoms[i:j] for w in p), heads.most_common(1)[0][0] + more,
                         float(100 * (ends[i] + ends[j]) / 2 / ends[-1])))
        j = i
    return out[::-1]


def unit(x: np.ndarray) -> np.ndarray:
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def center(x: np.ndarray) -> np.ndarray:
    """Subtract the movie's mean vector, then make every vector length 1 again."""
    return unit(x - x.mean(0))


def smooth(x: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian moving average along time, cut at 3 sigma, reweighted at the ends."""
    if sigma <= 0:
        return x
    d = np.subtract.outer(np.arange(len(x)), np.arange(len(x)))
    w = np.exp(-0.5 * (d / sigma) ** 2) * (np.abs(d) <= 3 * sigma)
    return (w / w.sum(1, keepdims=True)) @ x


def pca(xs: list[np.ndarray], k: int = 3):
    """One set of axes for all movies, each movie weighted equally whatever its length.

    Fitted on unsmoothed vectors, so chunk order cannot influence the axes. Returns coords per movie, variance shares."""
    mu = np.mean([x.mean(0) for x in xs], axis=0)
    _, s, vt = np.linalg.svd(np.vstack([(x - mu) / np.sqrt(len(x)) for x in xs]), full_matrices=False)
    vt = vt[:k] * np.sign(vt[np.arange(k), np.abs(vt[:k]).argmax(1)])[:, None]  # fixed sign, so reruns match
    return [(x - mu) @ vt.T for x in xs], (s**2 / (s**2).sum())[:k]


def speed(x: np.ndarray) -> np.ndarray:
    """Distance between neighbouring chunks, in the full embedding space."""
    return np.linalg.norm(np.diff(x, axis=0), axis=1)


def order_test(x: np.ndarray, xy: np.ndarray, sigma: float, n: int = 1000, seed: int = 0) -> dict:
    """Is the real order different from shuffled orders of the same chunks? Rule fixed before real data: both p < 0.01."""
    rng = np.random.default_rng(seed)
    spread = lambda c: smooth(c, sigma).var(0).sum() / c.var(0).sum()
    measures = [("Mean speed, no smoothing (full space)", lambda o: speed(x[o]).mean(), -1),
                (f"Spread of the 3D path left after smoothing {sigma:g}", lambda o: spread(xy[o]), 1)]
    orders = [rng.permutation(len(x)) for _ in range(n)]
    rows = []
    for label, f, side in measures:
        real, null = f(np.arange(len(x))), np.array([f(o) for o in orders])
        p = (1 + (side * null >= side * real).sum()) / (1 + n)
        rows.append([label, *map(float, (real, null.mean(), *np.quantile(null, [0.025, 0.975]), p))])
    passed = [r[-1] < 0.01 for r in rows]
    if all(passed):
        text = "The real order differs from shuffled order on both checks. Neighbouring passages are more alike than chance. This alone does not show a story arc."
    elif any(passed):
        text = "Mixed result: the real order differs from shuffled order on only one of two checks. Read the path with caution."
    else:
        text = "This path is no different from the same chunks in shuffled order. Do not read a story into its shape."
    return {"text": text, "rows": rows}


def timeline(x: np.ndarray, pct, sigma: float, n: int = 100) -> np.ndarray:
    """The smoothed path read off at n evenly spaced points of the story, as unit vectors."""
    grid, sx = np.linspace(0, 100, n), smooth(x, sigma)
    return unit(np.stack([np.interp(grid, pct, col) for col in sx.T], axis=1))


def similarity(a: np.ndarray, b: np.ndarray) -> list[float]:
    """Mean cosine of two timelines at the same % through the story, against sliding one film round in time.

    Sliding keeps each path smooth, so the comparison is fair. Returns score, mean and 97.5% point of slides, p."""
    score = lambda k: float((a * np.roll(b, k, axis=0)).sum(1).mean())
    real, null = score(0), np.array([score(k) for k in range(5, len(b) - 4)])
    return [real, float(null.mean()), float(np.quantile(null, 0.975)), float((1 + (null >= real).sum()) / (1 + len(null)))]


def shapes(t: np.ndarray, slides=(0,), gap: int = 10) -> np.ndarray:
    """Which moments of a timeline are near or far from each other, given how far apart in time they are. One row per slide.

    Uses only distances inside one film, so it does not depend on what the text is about. Rows have mean 0 and length 1."""
    n, k = len(t), np.asarray(slides)[:, None]
    lag = np.concatenate([np.full(n - g, g) for g in range(gap, n - gap)])
    i = np.concatenate([np.arange(n - g) for g in range(gap, n - gap)])
    d = np.linalg.norm(t[:, None] - t[None], axis=2)[(i - k) % n, (i + lag - k) % n]
    first = np.flatnonzero(np.diff(lag, prepend=-1))
    size = np.diff(first, append=len(lag))
    return unit(d - np.repeat(np.add.reduceat(d, first, axis=1) / size, size, axis=1))


def shape_similarity(a: np.ndarray, b: np.ndarray) -> list[float]:
    """Correlation of two shapes, and p against sliding one film round in time."""
    score = shapes(b, [0, *range(5, len(b) - 4)]) @ shapes(a)[0]
    return [float(score[0]), float((1 + (score[1:] >= score[0]).sum()) / len(score))]


def snap(a: np.ndarray, b: np.ndarray, band: int = 15, slide: bool = True) -> tuple[list[float], list[list[int]]]:
    """Dynamic time warping: stretch two timelines so that similar moments line up, at most `band` points apart.

    A diagonal step counts twice, so stalling is never free. Returns [mean cosine along the path, p against sliding b
    round in time and snapping again, 1 if not asked for] and the path as [point in a, point in b] pairs."""
    n, shifts = len(a), [0, *(range(5, len(b) - 4) if slide else ())]
    cos = np.stack([a @ np.roll(b, k, axis=0).T for k in shifts])  # one layer per slide, solved together
    best = np.full((len(shifts), n, n), -np.inf)
    step = np.zeros((n, n), int)
    for i in range(n):
        for j in range(max(0, i - band), min(n, i + band + 1)):
            c = cos[:, i, j]
            if i == j == 0:
                best[:, 0, 0] = 2 * c
                continue
            options = np.stack([best[:, i - 1, j - 1] + 2 * (c - 1) if i and j else np.full(len(c), -np.inf),
                                best[:, i - 1, j] + (c - 1) if i else np.full(len(c), -np.inf),
                                best[:, i, j - 1] + (c - 1) if j else np.full(len(c), -np.inf)])
            best[:, i, j] = options.max(0)
            step[i, j] = options[:, 0].argmax()
    # best sums weight * (cosine - 1) after the first point, and the weights always add up to 2n
    score = (best[:, -1, -1] + 2 * n - 2) / (2 * n)
    path = [[n - 1, n - 1]]
    while path[-1] != [0, 0]:
        i, j = path[-1]
        path.append([[i - 1, j - 1], [i - 1, j], [i, j - 1]][step[i, j]])
    return [float(score[0]), float((1 + (score[1:] >= score[0]).sum()) / len(score))], path[::-1]
