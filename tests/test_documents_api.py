from fastapi.testclient import TestClient

from search_engine.api.app import app
from search_engine.api.dependencies import get_search_engine
from search_engine.index.index_builder import IndexBuilder
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore

client = TestClient(app)


def _make_isolated_engine() -> SearchEngine:
    initial_doc = Document(
        doc_id=1,
        title="Binary Search Basics",
        content="Binary search operates in logarithmic time on sorted arrays.",
        metadata={"category": "Algorithms"},
    )
    store = DocumentStore()
    store.add(initial_doc)
    index = IndexBuilder().build([initial_doc])
    engine = SearchEngine(index=index, doc_store=store, vector_store=None)
    engine.vector_store = None
    engine.semantic_retriever = None
    return engine


def test_engine_live_add_document_updates_index_and_invalidates_cache():
    engine = _make_isolated_engine()

    # Prime result cache with a miss query
    before = engine.search("raftconsensus99", top_k=5, ranker="bm25")
    assert len(before) == 0

    added = engine.add_document(
        title="Raft Distributed Consensus",
        content="Raftconsensus99 explains leader election and replicated state machine logs.",
        category="Distributed Systems",
    )
    assert added.doc_id == 2
    assert engine.get_document(2) is not None
    assert engine.get_document(2).title == "Raft Distributed Consensus"

    # Immediately searchable after live indexing (cache invalidated!)
    after = engine.search("raftconsensus99", top_k=5, ranker="bm25")
    assert len(after) == 1
    assert after[0].doc_id == 2
    assert after[0].title == "Raft Distributed Consensus"


def test_get_document_stats_endpoint():
    response = client.get("/api/documents/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_documents"] >= 1
    assert isinstance(data["categories"], list)


def test_get_document_detail_and_not_found():
    search_resp = client.get("/api/search?q=binary&top_k=1&ranker=bm25")
    assert search_resp.status_code == 200
    doc_id = search_resp.json()["results"][0]["doc_id"]

    detail_resp = client.get(f"/api/documents/{doc_id}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["doc_id"] == doc_id
    assert len(detail["content"]) > 0
    assert detail["word_count"] > 0

    missing_resp = client.get("/api/documents/999999")
    assert missing_resp.status_code == 404


def test_post_document_validation_and_live_search_roundtrip():
    isolated_engine = _make_isolated_engine()
    app.dependency_overrides[get_search_engine] = lambda: isolated_engine
    try:
        # Reject invalid short payload
        bad_resp = client.post(
            "/api/documents",
            json={"title": "A", "content": "short", "category": "Custom"},
        )
        assert bad_resp.status_code == 422

        # Reject whitespace-only title/content
        ws_resp = client.post(
            "/api/documents",
            json={"title": "   ", "content": "             ", "category": "Custom"},
        )
        assert ws_resp.status_code == 400

        # Valid live document ingestion
        unique_token = "quorumprotocol7788"
        create_resp = client.post(
            "/api/documents",
            json={
                "title": "Quorum Protocol Live Indexing",
                "content": f"This live document validates {unique_token} indexing across inverted index and vector store.",
                "category": "Systems",
            },
        )
        assert create_resp.status_code == 201
        created = create_resp.json()
        new_id = created["doc_id"]
        assert new_id == 2
        assert created["category"] == "Systems"
        assert created["total_documents"] == 2

        # Verify readable via GET /api/documents/{id}
        read_resp = client.get(f"/api/documents/{new_id}")
        assert read_resp.status_code == 200
        assert unique_token in read_resp.json()["content"]

        # Verify immediately searchable via BM25
        find_resp = client.get(f"/api/search?q={unique_token}&ranker=bm25&top_k=5")
        assert find_resp.status_code == 200
        doc_ids = [r["doc_id"] for r in find_resp.json()["results"]]
        assert new_id in doc_ids
    finally:
        app.dependency_overrides.pop(get_search_engine, None)
