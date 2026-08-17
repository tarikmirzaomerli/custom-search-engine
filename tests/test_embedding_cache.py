import numpy as np
import pytest
from search_engine.semantic.embedding_cache import EmbeddingCache
from search_engine.semantic.embedder import SentenceEmbedder


def test_embedding_cache_hit_and_miss():
    cache = EmbeddingCache(max_size=3)
    vec1 = np.ones(384, dtype=np.float32)

    # 1. Miss on empty cache
    res = cache.get("binary search")
    assert res is None
    assert cache.get_stats()["misses"] == 1

    # 2. Put and Hit
    cache.put("binary search", vec1)
    res2 = cache.get("binary search")
    assert res2 is not None
    assert np.allclose(res2, vec1)
    assert cache.get_stats()["hits"] == 1


def test_embedding_cache_lru_eviction():
    cache = EmbeddingCache(max_size=2)
    v = np.ones(384, dtype=np.float32)

    cache.put("q1", v)
    cache.put("q2", v)
    cache.put("q3", v)  # Should evict q1

    assert cache.get("q1") is None
    assert cache.get("q2") is not None
    assert cache.get("q3") is not None


def test_sentence_embedder_cache_integration():
    embedder = SentenceEmbedder(cache_max_size=10)
    vec1 = embedder.embed_text("dijkstra algorithm")
    stats1 = embedder.cache.get_stats()
    assert stats1["misses"] == 1

    # Second call should be cache hit
    vec2 = embedder.embed_text("dijkstra algorithm")
    stats2 = embedder.cache.get_stats()
    assert stats2["hits"] == 1
    assert np.allclose(vec1, vec2)
