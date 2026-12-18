import threading
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings


_model_lock = threading.Lock()
_model_instance: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    """Lazily load and cache the SentenceTransformer model."""
    global _model_instance
    if _model_instance is None:
        with _model_lock:
            if _model_instance is None:
                try:
                    _model_instance = SentenceTransformer(settings.embedding_model)
                except Exception:
                    # Fallback to cached local files when running offline
                    _model_instance = SentenceTransformer(
                        settings.embedding_model,
                        local_files_only=True,
                    )
    return _model_instance


def get_embedding_dimension() -> int:
    """Return vector dimensionality of the configured embedding model."""
    model = get_embedding_model()
    if hasattr(model, "get_embedding_dimension"):
        return int(model.get_embedding_dimension())
    return int(model.get_sentence_embedding_dimension())


def embed_text(text: str) -> np.ndarray:
    """Generate an L2-normalized float32 embedding vector for a single text string."""
    model = get_embedding_model()
    vec = model.encode([text], normalize_embeddings=True, convert_to_numpy=True)
    return np.asarray(vec[0], dtype=np.float32)


def embed_texts(texts: List[str]) -> np.ndarray:
    """Generate L2-normalized float32 embedding vectors for a list of strings."""
    if not texts:
        dim = get_embedding_dimension()
        return np.zeros((0, dim), dtype=np.float32)
    model = get_embedding_model()
    vecs = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    return np.asarray(vecs, dtype=np.float32)
