import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.quality_adaptive_ranker import QualityAdaptiveRanker
from search_engine.storage.document_store import DocumentStore


def test_quality_adaptive_ranker_fallback_when_no_semantic(tmp_path):
    docs_data = [
        ("doc1.txt", "Binary Search Algorithm in C++"),
        ("doc2.txt", "Sorting and searching algorithms"),
    ]
    for fname, text in docs_data:
        p = tmp_path / fname
        p.write_text(text, encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    # Ranker without semantic retriever attached
    ranker = QualityAdaptiveRanker()
    assert ranker.semantic_retriever is None

    candidate_ids = [d.doc_id for d in docs]
    matched_terms_map = {d.doc_id: ["binary", "search"] for d in docs}
    doc_map = {d.doc_id: d for d in docs}

    scores = ranker.score_batch(
        candidate_doc_ids=candidate_ids,
        matched_terms_map=matched_terms_map,
        index=index,
        doc_map=doc_map,
        raw_query="binary search algorithm",
    )

    assert len(scores) == len(candidate_ids)
    for did in candidate_ids:
        assert isinstance(scores[did], float)
        assert scores[did] >= 0.0
