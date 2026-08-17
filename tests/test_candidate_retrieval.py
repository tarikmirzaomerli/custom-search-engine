import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def test_candidate_retrieval_pruning(tmp_path):
    # Create 5 documents
    for i in range(1, 6):
        (tmp_path / f"doc{i}.txt").write_text(f"Binary search algorithm example doc {i}", encoding="utf-8")

    docs = DocumentLoader().load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    engine = SearchEngine(index=index, doc_store=store)

    # Search with candidate_k=2
    res = engine.search("binary search", ranker="semantic_hybrid_v2", top_k=2, candidate_k=2, use_cache=False)
    assert len(res) <= 2


def test_small_corpus_defaults_to_full_corpus(tmp_path):
    for i in range(1, 10):
        (tmp_path / f"doc{i}.txt").write_text(f"Document topic {i} query text", encoding="utf-8")

    docs = DocumentLoader().load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    engine = SearchEngine(index=index, doc_store=store)
    # When corpus_size <= 500 and candidate_k is None, full corpus is used
    res = engine.search("topic", ranker="bm25", top_k=10, candidate_k=None, use_cache=False)
    assert len(res) == 9


def test_semantic_plus_lexical_candidate_union(tmp_path):
    for i in range(1, 20):
        (tmp_path / f"doc{i}.txt").write_text(f"Algorithm text content for document number {i}", encoding="utf-8")

    docs = DocumentLoader().load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    engine = SearchEngine(index=index, doc_store=store)

    res = engine.search("algorithm", ranker="semantic_hybrid_v2", top_k=5, candidate_k=10, use_cache=False)
    assert len(res) == 5
