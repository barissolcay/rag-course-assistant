from __future__ import annotations

from functools import lru_cache
from typing import Iterable

from . import config


@lru_cache(maxsize=2)
def get_embedding_model(model_name: str | None = None):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError("sentence-transformers is required for embeddings") from exc
    return SentenceTransformer(model_name or config.EMBEDDING_MODEL_NAME)


def embed_texts(texts: Iterable[str], model_name: str | None = None, batch_size: int = 32) -> list[list[float]]:
    model = get_embedding_model(model_name)
    vectors = model.encode(
        list(texts),
        batch_size=batch_size,
        show_progress_bar=False,
        normalize_embeddings=True,
    )
    return [vector.tolist() for vector in vectors]


def embed_query(question: str, model_name: str | None = None) -> list[float]:
    return embed_texts([question], model_name=model_name)[0]
