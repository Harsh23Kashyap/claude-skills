"""Embedding wrapper around sentence-transformers.

The model is loaded lazily on first embed() call. Subsequent calls reuse
the cached model. Set the model in config.json (default: all-MiniLM-L6-v2).
"""

from __future__ import annotations

from threading import Lock

_model = None
_model_name: str | None = None
_lock = Lock()


def _load_model(name: str):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(name)


def get_model(name: str = "all-MiniLM-L6-v2"):
    """Lazy singleton. Thread-safe."""
    global _model, _model_name
    with _lock:
        if _model is None or _model_name != name:
            _model = _load_model(name)
            _model_name = name
    return _model


def embed(texts: list[str], model_name: str = "all-MiniLM-L6-v2") -> list[list[float]]:
    """Embed a batch of texts. Returns a list of float vectors.

    The model is loaded on first call. For MiniLM, the vector dim is 384.
    For BGE-small, also 384. For larger models, may differ — see config.
    """
    m = get_model(model_name)
    # sentence-transformers returns numpy arrays
    vecs = m.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    return [v.tolist() for v in vecs]


def embed_one(text: str, model_name: str = "all-MiniLM-L6-v2") -> list[float]:
    return embed([text], model_name)[0]


def dim_for(model_name: str) -> int:
    """Return the embedding dimension for the model. We hardcode the common
    ones; otherwise we load the model and ask it."""
    table = {
        "all-MiniLM-L6-v2": 384,
        "all-MiniLM-L12-v2": 384,
        "bge-small-en-v1.5": 384,
        "bge-base-en-v1.5": 768,
    }
    if model_name in table:
        return table[model_name]
    m = get_model(model_name)
    return int(m.get_sentence_embedding_dimension())
