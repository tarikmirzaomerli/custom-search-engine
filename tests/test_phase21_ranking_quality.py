import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.quality_adaptive_ranker import QualityAdaptiveRanker
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def test_ranking_deterministic_output(tmp_path):
    docs_data = [
        ("doc1.txt", "Binary Search Algorithm in C++"),
        ("doc2.txt", "Sorting and searching algorithms"),
        ("doc3.txt", "Graph Traversal Algorithms BFS and DFS"),
    ]
    for fname, text in docs_data:
        p = tmp_path / fname
        p.write_text(text, encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    ranker = QualityAdaptiveRanker()
    vstore = VectorStore()
    vstore.build_or_load(docs)
    ranker.semantic_retriever = SemanticRetriever(vector_store=vstore)

    candidate_ids = [d.doc_id for d in docs]
    matched_terms_map = {d.doc_id: ["binary", "search"] for d in docs}
    doc_map = {d.doc_id: d for d in docs}

    scores1 = ranker.score_batch(candidate_ids, matched_terms_map, index, doc_map, "binary search algorithm")
    scores2 = ranker.score_batch(candidate_ids, matched_terms_map, index, doc_map, "binary search algorithm")

    assert scores1 == scores2
