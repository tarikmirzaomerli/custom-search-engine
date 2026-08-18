import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.quality_adaptive_ranker import (
    DEFAULT_QUALITY_PROFILES,
    QualityAdaptiveRanker,
    QualityQueryProfile,
    QualityRankerConfig,
)
from search_engine.search.ranking import RankerFactory
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def test_quality_adaptive_ranker_factory_resolution():
    for alias in ["quality_adaptive_ranker", "quality_adaptive", "quality_ranker", "phase21_ranker", "phase21"]:
        ranker = RankerFactory.get_ranker(alias)
        assert isinstance(ranker, QualityAdaptiveRanker)
        assert ranker.get_name() == "quality_adaptive_ranker"


def test_quality_adaptive_profile_weight_normalization():
    p = QualityQueryProfile(
        name="test",
        w_semantic=0.80,
        w_bm25=0.20,
        w_tfidf=0.10,
        w_title=0.10,
        w_phrase=0.10,
        w_overlap=0.10,
    )
    total = p.w_semantic + p.w_bm25 + p.w_tfidf + p.w_title + p.w_phrase + p.w_overlap
    assert pytest.approx(total, rel=1e-4) == 1.0


def test_quality_adaptive_ranker_batch_scoring(tmp_path):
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

    ranker = QualityAdaptiveRanker()
    vstore = VectorStore()
    vstore.build_or_load(docs)
    ranker.semantic_retriever = SemanticRetriever(vector_store=vstore)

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
