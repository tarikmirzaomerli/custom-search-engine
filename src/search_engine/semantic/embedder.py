import hashlib
import os
from typing import List, Optional
import numpy as np


from search_engine.semantic.embedding_cache import EmbeddingCache


class SentenceEmbedder:
    """
    Local Sentence Transformers Embedder for Semantic Search.
    
    Uses open-source, CPU-friendly 'all-MiniLM-L6-v2' (384-dimensional).
    Includes a deterministic fallback mechanism for offline testing without internet connectivity.
    Integrated with an LRU EmbeddingCache.
    """

    _instance: Optional["SentenceEmbedder"] = None
    _model = None

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_max_size: int = 512) -> None:
        self.model_name: str = model_name
        self.embedding_dim: int = 384
        self._is_mock_fallback: bool = False
        self.cache: EmbeddingCache = EmbeddingCache(max_size=cache_max_size)

    def _get_model(self):
        if SentenceEmbedder._model is None and not self._is_mock_fallback:
            try:
                from sentence_transformers import SentenceTransformer
                # Suppress verbose warnings
                os.environ["TOKENIZERS_PARALLELISM"] = "false"
                SentenceEmbedder._model = SentenceTransformer(self.model_name)
            except Exception:
                # Fallback to deterministic pseudo-embedding if offline or library missing
                self._is_mock_fallback = True
                SentenceEmbedder._model = None
        return SentenceEmbedder._model

    def embed_text(self, text: str) -> np.ndarray:
        """
        Embeds a single string into a normalized 384-dimensional vector with LRU caching.
        """
        if not text or not isinstance(text, str) or not text.strip():
            return np.zeros(self.embedding_dim, dtype=np.float32)

        # Check embedding cache first
        cached_vec = self.cache.get(text, self.model_name)
        if cached_vec is not None:
            return cached_vec

        model = self._get_model()
        if model is not None:
            emb = model.encode(text, convert_to_numpy=True, show_progress_bar=False)
            norm = np.linalg.norm(emb)
            vec = (emb / norm).astype(np.float32) if norm > 0 else np.zeros(self.embedding_dim, dtype=np.float32)
        else:
            # Deterministic offline fallback using MD5 hash feature mapping
            vec = self._fallback_embed(text)

        self.cache.put(text, vec, self.model_name)
        return vec

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        """
        Embeds a list of strings into an (N, 384) float32 matrix.
        """
        if not texts:
            return np.zeros((0, self.embedding_dim), dtype=np.float32)

        model = self._get_model()
        if model is not None:
            clean_texts = [t if (t and isinstance(t, str) and t.strip()) else " " for t in texts]
            embs = model.encode(clean_texts, convert_to_numpy=True, batch_size=32, show_progress_bar=False)
            norms = np.linalg.norm(embs, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            return (embs / norms).astype(np.float32)

        # Deterministic offline fallback batch
        return np.vstack([self._fallback_embed(t) for t in texts]).astype(np.float32)

    def _fallback_embed(self, text: str) -> np.ndarray:
        """Generates a normalized deterministic 384-d vector from text hash for offline test execution."""
        if not text or not text.strip():
            return np.zeros(self.embedding_dim, dtype=np.float32)

        vec = np.zeros(self.embedding_dim, dtype=np.float32)
        words = text.lower().split()
        for idx, word in enumerate(words):
            h = int(hashlib.md5(word.encode("utf-8")).hexdigest(), 16)
            pos = h % self.embedding_dim
            val = ((h >> 8) % 1000) / 1000.0 - 0.5
            vec[pos] += val * (1.0 / (idx + 1))

        norm = np.linalg.norm(vec)
        if norm > 0:
            vec /= norm
        return vec.astype(np.float32)
