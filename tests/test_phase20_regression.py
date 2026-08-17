import pytest
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import RankerFactory


def test_phase20_all_ten_rankers_supported():
    rankers = [
        "baseline",
        "tfidf",
        "bm25",
        "bm25+boost",
        "hybrid",
        "semantic",
        "semantic_hybrid",
        "semantic_hybrid_v2",
        "adaptive_semantic_hybrid",
        "phase20_ranker",
    ]
    for r_name in rankers:
        r_inst = RankerFactory.get_ranker(r_name)
        assert r_inst is not None


def test_phase20_api_allowed_rankers():
    from search_engine.api.routes.search import ALLOWED_RANKERS
    assert "phase20_ranker" in ALLOWED_RANKERS
    assert "phase20_reranker" in ALLOWED_RANKERS
