from collections import OrderedDict
import hashlib
from typing import Dict, Optional, Tuple
import numpy as np


class EmbeddingCache:
    """
    In-Memory LRU Cache for query sentence embeddings.
    Avoids re-computing expensive transformer embeddings for identical queries.
    
    Deterministic invalidation based on embedding model version.
    """

    def __init__(self, max_size: int = 512) -> None:
        self.max_size: int = max_size
        self._cache: OrderedDict[Tuple[str, str], np.ndarray] = OrderedDict()
        self._hits: int = 0
        self._misses: int = 0

    def get(self, query_text: str, model_version: str = "all-MiniLM-L6-v2") -> Optional[np.ndarray]:
        """
        Retrieves cached embedding vector if present. Moves item to end (MRU).
        """
        key = (query_text.strip().lower(), model_version)
        if key in self._cache:
            self._hits += 1
            self._cache.move_to_end(key)
            return self._cache[key].copy()
        self._misses += 1
        return None

    def put(self, query_text: str, embedding: np.ndarray, model_version: str = "all-MiniLM-L6-v2") -> None:
        """
        Stores an embedding vector in the LRU cache. Evicts LRU if max_size is reached.
        """
        if not query_text or embedding is None:
            return

        key = (query_text.strip().lower(), model_version)
        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = embedding.copy()

        if len(self._cache) > self.max_size:
            self._cache.popitem(last=False)

    def clear(self) -> None:
        """Flushes all entries from cache and resets statistics."""
        self._cache.clear()

    def reset_stats(self) -> None:
        """Resets hit and miss counters."""
        self._hits = 0
        self._misses = 0

    def get_stats(self) -> Dict[str, float]:
        """Returns current cache statistics including hit rate and miss rate."""
        total = self._hits + self._misses
        hit_rate = (self._hits / float(total)) if total > 0 else 0.0
        miss_rate = (self._misses / float(total)) if total > 0 else 0.0
        return {
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "total_requests": total,
            "hit_rate": round(hit_rate, 4),
            "miss_rate": round(miss_rate, 4),
        }
