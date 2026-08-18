from fastapi.testclient import TestClient
import pytest
from search_engine.api.app import app
from search_engine.search.ranking import RankerFactory

client = TestClient(app)


def test_phase21_all_eleven_rankers_supported():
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
        "quality_adaptive_ranker",
    ]
    for r_name in rankers:
        r_inst = RankerFactory.get_ranker(r_name)
        assert r_inst is not None


def test_phase21_api_allowed_rankers():
    res = client.get("/api/search?q=database&ranker=quality_adaptive_ranker")
    assert res.status_code == 200
    data = res.json()
    assert "results" in data
    assert data["ranker"] == "quality_adaptive_ranker"


def test_phase21_all_api_ranker_aliases():
    aliases = ["quality_adaptive_ranker", "quality_adaptive", "quality_ranker", "phase21_ranker", "phase21"]
    for a in aliases:
        res = client.get(f"/api/search?q=search+engine&ranker={a}")
        assert res.status_code == 200
