from urllib.parse import quote

from fastapi.testclient import TestClient
import pytest
from search_engine.api.app import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "custom-search-engine"


def test_search_basic():
    response = client.get("/api/search?q=binary")
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "binary"
    assert data["ranker"] in ("bm25+boost", "semantic_hybrid", "semantic")
    assert "took_ms" in data
    assert data["took_ms"] >= 0.0
    assert "results" in data
    assert len(data["results"]) > 0


def test_search_response_structure():
    response = client.get("/api/search?q=binary+search&top_k=5")
    assert response.status_code == 200
    data = response.json()

    assert "query" in data
    assert "ranker" in data
    assert "top_k" in data
    assert "total_results" in data
    assert "took_ms" in data
    assert "results" in data
    assert data["top_k"] == 5

    item = data["results"][0]
    assert "rank" in item
    assert "doc_id" in item
    assert "title" in item
    assert "score" in item
    assert "category" in item
    assert "snippet" in item


def test_empty_query_returns_400():
    response = client.get("/api/search?q=")
    assert response.status_code == 400
    assert "cannot be empty" in response.json()["detail"].lower()


def test_missing_query_returns_400():
    response = client.get("/api/search")
    assert response.status_code == 400


def test_invalid_ranker_returns_400():
    response = client.get("/api/search?q=binary&ranker=unknown_ranker")
    assert response.status_code == 400
    assert "invalid ranker" in response.json()["detail"].lower()


def test_top_k_validation_error_min():
    response = client.get("/api/search?q=binary&top_k=0")
    assert response.status_code == 422  # Validation error for ge=1


def test_top_k_validation_error_max():
    response = client.get("/api/search?q=binary&top_k=101")
    assert response.status_code == 422  # Validation error for le=100


def test_valid_rankers():
    for ranker_name in ["baseline", "tfidf", "bm25", "bm25+boost", "hybrid", "semantic", "semantic_hybrid", "semantic_hybrid_v2", "adaptive_semantic_hybrid"]:
        encoded_ranker = quote(ranker_name)
        response = client.get(f"/api/search?q=binary+search&ranker={encoded_ranker}")
        assert response.status_code == 200


def test_top_k_result_limit():
    response = client.get("/api/search?q=algorithm&top_k=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) <= 3
    assert data["total_results"] == len(data["results"])


def test_rank_ordering_is_sequential():
    response = client.get("/api/search?q=search&top_k=5")
    assert response.status_code == 200
    results = response.json()["results"]
    for idx, item in enumerate(results, start=1):
        assert item["rank"] == idx


def test_took_ms_is_non_negative_float():
    response = client.get("/api/search?q=memory")
    assert response.status_code == 200
    took_ms = response.json()["took_ms"]
    assert isinstance(took_ms, float)
    assert took_ms >= 0.0


def test_boolean_query_via_api():
    response = client.get("/api/search?q=binary+AND+search")
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) > 0


def test_phrase_query_via_api():
    phrase_q = quote('"binary search"')
    response = client.get(f"/api/search?q={phrase_q}")
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) > 0
