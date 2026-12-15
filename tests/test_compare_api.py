from fastapi.testclient import TestClient

from search_engine.api.app import app

client = TestClient(app)


def test_compare_rankers_returns_dual_lists_and_jaccard():
    resp = client.get("/api/compare?q=binary+search&left=bm25&right=quality_adaptive_ranker&top_k=5")
    assert resp.status_code == 200
    data = resp.json()

    assert data["query"] == "binary search"
    assert data["top_k"] == 5
    assert data["left"]["ranker"] == "bm25"
    assert data["right"]["ranker"] == "quality_adaptive_ranker"
    assert data["left"]["took_ms"] >= 0.0
    assert data["right"]["took_ms"] >= 0.0
    assert len(data["left"]["results"]) > 0
    assert len(data["right"]["results"]) > 0
    assert 0.0 <= data["jaccard_at_k"] <= 1.0
    assert data["overlap_count"] == len(data["shared_doc_ids"])

    # Verify rank_delta consistency on right side
    left_ranks = {item["doc_id"]: item["rank"] for item in data["left"]["results"]}
    for item in data["right"]["results"]:
        if item["doc_id"] in left_ranks:
            assert item["rank_delta"] == left_ranks[item["doc_id"]] - item["rank"]
        else:
            assert item["rank_delta"] is None


def test_compare_same_ranker_has_jaccard_one_and_zero_deltas():
    resp = client.get("/api/compare?q=algorithm&left=bm25&right=bm25&top_k=5")
    assert resp.status_code == 200
    data = resp.json()

    assert data["jaccard_at_k"] == 1.0
    for item in data["right"]["results"]:
        assert item["rank_delta"] == 0


def test_compare_validation_errors():
    assert client.get("/api/compare?q=&left=bm25&right=tfidf").status_code == 400
    assert client.get("/api/compare?q=binary&left=invalid&right=bm25").status_code == 400
    assert client.get("/api/compare?q=binary&left=bm25&right=invalid").status_code == 400
    assert client.get("/api/compare?q=binary&top_k=0").status_code == 422
