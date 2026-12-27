"""Does the self heatmap see that Pulp Fiction ends where it began? Prediction: docs/plan.md, step 5."""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trajectory

m, x, _ = trajectory.prepare("Pulp Fiction", argparse.Namespace(chunks="words", chunk_words=200, show_masking=False, synthetic_vectors=False))
pct, cos = np.array(m["pct"]), x @ x.T
first, last = np.flatnonzero(pct < 5), np.flatnonzero(pct > 92)
h, w = len(first), len(last)
real = cos[np.ix_(first, last)].mean()
blocks = [cos[i:i + h, j:j + w].mean() for i in range(len(x) - h) for j in range(i + h, len(x) - w + 1) if pct[j] - pct[i + h - 1] >= 20]
print(f"Opening against ending: {real:+.3f}. Blocks of {h} by {w} chunks at least 20% apart: mean {np.mean(blocks):+.3f}, "
      f"top 5% from {np.quantile(blocks, 0.95):+.3f}. Share as high as the real one: {np.mean(np.array(blocks) >= real):.3f}")
far = [(cos[i, j], i, j) for i in range(len(x)) for j in range(i, len(x)) if pct[j] - pct[i] >= 20]
print("Most similar chunks at least 20% apart:")
for c, i, j in sorted(far, reverse=True)[:12]:
    print(f"  {c:.2f}  {pct[i]:3.0f}% {m['heading'][i]}  |  {pct[j]:3.0f}% {m['heading'][j]}")
