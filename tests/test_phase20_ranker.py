import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document
from search_engine.query.understanding import QueryType
from search_engine.search.phase20_ranker import (
    DEFAULT_PHASE20_PROFILES,
    Phase20AdaptiveRanker,
    Phase20Config,
    QueryTypeProfile20,
)
from search_engine.search.ranking import RankerFactory
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def test_phase20_ranker_factory_resolution():
    ranker = RankerFactory.get_ranker("phase20_ranker")
    assert isinstance(ranker, Phase20AdaptiveRanker)
    assert ranker.get_name() == "phase20_ranker"

    reranker = RankerFactory.get_ranker("phase20_reranker")
    assert isinstance(reranker, Phase20AdaptiveRanker)


def test_phase20_profile_weight_normalization():
    p = QueryTypeProfile20(
        name="test",
        w_bm25=2.0,
        w_tfidf=1.0,
        w_title=1.0,
        w_phrase=1.0,
        w_semantic=3.0,
        w_overlap=2.0,
    )
    total = p.w_bm25 + p.w_tfidf + p.w_title + p.w_phrase + p.w_semantic + p.w_overlap
    assert pytest.approx(total) == 1.0


def test_phase20_ranker_batch_scoring(tmp_path):
    d1 = tmp_path / "doc1.txt"
    d1.write_text("Artificial Intelligence and Machine Learning Neural Networks", encoding="utf-8")
    d2 = tmp_path / "doc2.txt"
    d2.write_text("General introduction to Computer Science algorithms", encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    ranker = Phase20AdaptiveRanker()
    vstore = VectorStore()
    vstore.build_or_load(docs)
    ranker.semantic_retriever = SemanticRetriever(vector_store=vstore)

    candidate_ids = [d.doc_id for d in docs]
    matched_terms_map = {1: ["artificial", "intelligence"], 2: ["algorithms"]}
    doc_map = {d.doc_id: d for d in docs}

    scores = ranker.score_batch(
        candidate_doc_ids=candidate_ids,
        matched_terms_map=matched_terms_map,
        index=index,
        doc_map=doc_map,
        raw_query="artificial intelligence",
    )

    assert len(scores) == 2
    assert scores[1] > scores[2]
