import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def test_phase19_full_pipeline_backward_compatibility(tmp_path):
    (tmp_path / "doc1.txt").write_text("Graph algorithm for shortest path using Dijkstra.", encoding="utf-8")
    docs = DocumentLoader().load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    engine = SearchEngine(index=index, doc_store=store)

    # 1. First search: Misses cache, computes results
    res1 = engine.search("dijkstra shortest path", ranker="semantic_hybrid_v2", top_k=5)
    assert len(res1) == 1
    assert res1[0].doc_id == 1
    assert res1[0].explanation is not None

    # 2. Second search: Hits cache, returns identical result
    res2 = engine.search("dijkstra shortest path", ranker="semantic_hybrid_v2", top_k=5)
    assert len(res2) == 1
    assert res2[0].doc_id == 1
    assert res2[0].score == res1[0].score
