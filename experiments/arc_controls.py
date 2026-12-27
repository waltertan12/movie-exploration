"""Is the shared arc only script tags, or films judging themselves? Written after seeing common_arc.py, so a check, not a test.

Run: .venv/bin/python experiments/arc_controls.py"""
import re

import numpy as np

from common_arc import common, core, read, stories, trajectory
from story import load, mask

TAGS = re.compile(r"\b(?:INT|EXT|I/E)\b[./]*|\b(?:DAY|NIGHT|MORNING|EVENING|DAWN|DUSK|AFTERNOON|SUNSET|SUNRISE|LATER|CONTINUOUS|MOMENTS|SAME TIME)\b"
                  r"|\bFADE (?:IN|OUT|TO BLACK)\b[.:]*|\b(?:DISSOLVE|CUT) TO\b[.:]*|\b(?:THE )?END(?: CREDITS| TITLES)?\b|\b(?:MAIN |OPENING )?(?:TITLES?|CREDITS)\b")


def held_out(ms, xs, rng, splits=20, bins=20):
    """Learn the average path from half the films. For the other half, find the point of it each chunk is most like."""
    t = np.stack([core.timeline(x, m["pct"], 2) for m, x in zip(ms, xs)])
    r, r_inner = [], []
    for _ in range(splits):
        o = rng.permutation(len(xs))
        arc = core.unit(core.center(t[o[:len(o) // 2]].mean(0).reshape(bins, -1, t.shape[2]).mean(1)))
        for i in o[len(o) // 2:]:
            guess, true = (core.smooth(xs[i], 2) @ arc.T).argmax(1) * 100 / bins, np.array(ms[i]["pct"])
            mid = (true > 10) & (true < 90)
            r.append(np.corrcoef(guess, true)[0, 1])
            r_inner.append(np.corrcoef(guess[mid], true[mid])[0, 1])
    r, r_inner = np.array(r), np.array(r_inner)
    print(f"  held-out films: correlation of guessed and true position, mean {np.nanmean(r):.2f}, above 0 in {np.mean(r > 0):.0%} of films."
          f" Without first and last 10%: {np.nanmean(r_inner):.2f}, {np.mean(r_inner > 0):.0%}")


if __name__ == "__main__":
    names, rng, plain = stories(), np.random.default_rng(0), mask.mask
    night = np.zeros((10, 2))
    for n in names:
        if "(the " in n:
            continue
        w = 0
        segs = load.load(n).segments
        total = sum(len(s.text.split()) for s in segs)
        for s in segs:
            if s.text == s.heading and re.search(r"\b(DAY|NIGHT)\b", s.text):
                night[min(9, int(10 * w / total))] += ["NIGHT" in s.text, 1]
            w += len(s.text.split())
    print("Share of scenes marked NIGHT by tenth:", " ".join(f"{a / b:.2f}" for a, b in night))
    for label, f in (("As before", plain), ("Script tags removed", lambda text, groups: TAGS.sub(" ", plain(text, groups)))):
        mask.mask = f
        ms, xs, _ = zip(*(read(n) for n in names))
        t = np.stack([core.timeline(x, m["pct"], 2) for m, x in zip(ms, xs)])
        print(f"{label}\n  common content: {common(t, rng)}\n  without first and last 10%: {common(t[:, 10:-10], rng)}")
        held_out(ms, xs, np.random.default_rng(1))
