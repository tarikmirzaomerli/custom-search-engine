import pytest
from search_engine.models.search_result import SearchResult
from search_engine.search.result_cache import SearchResultCache


def test_search_cache_basic_put_get():
    cache = SearchResultCache(max_size=5, enabled=True)
    res = [SearchResult(doc_id=1, score=0.9, matched_terms=["test"], title="Doc 1", snippet="snip")]

    # Miss
    hit = cache.get("test query", "semantic_hybrid_v2", 10, 50, "fp1")
    assert hit is None

    # Put and Hit
    cache.put("test query", "semantic_hybrid_v2", 10, 50, "fp1", results=res)
    hit = cache.get("test query", "semantic_hybrid_v2", 10, 50, "fp1")
    assert hit is not None
    assert len(hit["results"]) == 1
    assert hit["results"][0].doc_id == 1


def test_search_cache_corpus_fingerprint_invalidation():
    cache = SearchResultCache(max_size=5, enabled=True)
    res = [SearchResult(doc_id=1, score=0.9, matched_terms=["test"], title="Doc 1", snippet="snip")]

    cache.put("test query", "semantic_hybrid_v2", 10, 50, "fp1", results=res)

    # Different fingerprint should miss
    hit = cache.get("test query", "semantic_hybrid_v2", 10, 50, "fp2")
    assert hit is None


def test_search_cache_disabled_toggle():
    cache = SearchResultCache(max_size=5, enabled=False)
    res = [SearchResult(doc_id=1, score=0.9, matched_terms=["test"], title="Doc 1", snippet="snip")]

    cache.put("test query", "semantic_hybrid_v2", 10, 50, "fp1", results=res)
    hit = cache.get("test query", "semantic_hybrid_v2", 10, 50, "fp1")
    assert hit is None
