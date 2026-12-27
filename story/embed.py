"""EmbeddingGemma vectors, cached on disk by text + model + settings."""
import functools
import hashlib
import json
from pathlib import Path

import numpy as np

MODEL = "google/embeddinggemma-300m"
PROMPT = "task: clustering | query: "
HELP = f"""Cannot load {MODEL}. It is gated, and no other model will be used instead.
  1. Sign in at https://huggingface.co/{MODEL} and accept the Gemma licence.
  2. Make a read token at https://huggingface.co/settings/tokens
  3. Run: .venv/bin/hf auth login
  4. Run the same command again."""


class NoAccess(Exception):
    pass


@functools.lru_cache(1)
def model():
    """Loaded once per run, on the GPU when there is one."""
    from huggingface_hub import hf_hub_download
    from huggingface_hub.errors import GatedRepoError, LocalEntryNotFoundError
    try:
        hf_hub_download(MODEL, "config.json")
    except (GatedRepoError, LocalEntryNotFoundError) as e:
        raise NoAccess(f"{HELP}\n\nHugging Face said: {str(e).splitlines()[0]}") from e
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(MODEL)
    print(f"Embedding on {m.device}")
    return m


def embed(texts: list[str], cache: Path) -> np.ndarray:
    key = json.dumps([MODEL, PROMPT, "float32", "normalized", texts])
    f = cache / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".npy")
    if f.exists():
        return np.load(f)
    x = model().encode(texts, prompt=PROMPT, normalize_embeddings=True, batch_size=32,
                       show_progress_bar=False)
    cache.mkdir(parents=True, exist_ok=True)
    np.save(f, x)
    return x
