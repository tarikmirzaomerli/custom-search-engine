import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def test_phase19_1_all_rankers_and_api(tmp_path):
    (tmp_path / "doc1.txt").write_text("Binary search algorithm performance analysis", encoding="utf-8")
    (tmp_path / "doc2.txt").write_text("Database transaction ACID properties and lock escalation", encoding="utf-8")

    docs = DocumentLoader().load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    engine = SearchEngine(index=index, doc_store=store)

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
    ]

    for r in rankers:
        results = engine.search("binary search", ranker=r, top_k=5, use_cache=False)
        assert len(results) > 0, f"Ranker {r} returned empty results"
        assert results[0].doc_id == 1, f"Ranker {r} failed top result match"
