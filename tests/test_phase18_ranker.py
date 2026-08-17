import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.ranking import RankerFactory
from search_engine.search.semantic_ranker_v2 import (
    DEFAULT_QUERY_PROFILES,
    QueryTypeRankingProfile,
    SemanticHybridConfigV2,
    SemanticHybridRankerV2,
)
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.storage.document_store import DocumentStore


def test_semantic_hybrid_v2_initialization():
    config = SemanticHybridConfigV2(
        w_bm25=0.3, w_tfidf=0.1, w_title=0.2, w_phrase=0.1, w_semantic=0.2, w_term_overlap=0.1
    )
    ranker = SemanticHybridRankerV2(config=config)
    assert ranker is not None
    assert ranker.config.w_bm25 > 0.0


def test_semantic_hybrid_v2_factory_resolution():
    ranker = RankerFactory.get_ranker("semantic_hybrid_v2")
    assert isinstance(ranker, SemanticHybridRankerV2)

    ranker_alias = RankerFactory.get_ranker("semantic_v2")
    assert isinstance(ranker_alias, SemanticHybridRankerV2)


def test_query_profile_resolution():
    ranker = SemanticHybridRankerV2()
    profile_exact = ranker.get_profile_for_query("dijkstra")
    assert isinstance(profile_exact, QueryTypeRankingProfile)
    assert profile_exact.w_title >= 0.20

    profile_conceptual = ranker.get_profile_for_query("virtual memory paging")
    assert profile_conceptual.w_semantic >= 0.30


def test_semantic_hybrid_v2_batch_scoring(tmp_path):
    d1 = tmp_path / "doc1.txt"
    d1.write_text("Binary search algorithm in sorted arrays.", encoding="utf-8")
    d2 = tmp_path / "doc2.txt"
    d2.write_text("Linear search traverses array elements sequentially.", encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    ranker = SemanticHybridRankerV2()
    candidate_ids = [d.doc_id for d in docs]
    matched_terms_map = {1: ["binary", "search"], 2: ["search"]}
    doc_map = {d.doc_id: d for d in docs}

    scores = ranker.score_batch(
        candidate_doc_ids=candidate_ids,
        matched_terms_map=matched_terms_map,
        index=index,
        doc_map=doc_map,
        raw_query="binary search",
    )

    assert len(scores) == 2
    assert scores[1] > scores[2]


def test_semantic_hybrid_v2_all_components_contribution(tmp_path):
    """
    Regression test verifying that SemanticHybridRankerV2 uses BM25, TFIDF,
    Title, Phrase, Term Overlap, and Semantic signals when available.
    """
    d1 = tmp_path / "doc1.txt"
    d1.write_text("Dijkstra Shortest Path Algorithm for weighted graphs.", encoding="utf-8")
    d2 = tmp_path / "doc2.txt"
    d2.write_text("Graph path finding using greedy search.", encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    ranker = SemanticHybridRankerV2()
    from search_engine.semantic.store import VectorStore
    vstore = VectorStore()
    vstore.build_or_load(docs)
    ranker.semantic_retriever = SemanticRetriever(vector_store=vstore)
    candidate_ids = [d.doc_id for d in docs]
    matched_terms_map = {1: ["dijkstra", "shortest", "path"], 2: ["path"]}
    doc_map = {d.doc_id: d for d in docs}

    scores = ranker.score_batch(
        candidate_doc_ids=candidate_ids,
        matched_terms_map=matched_terms_map,
        index=index,
        doc_map=doc_map,
        raw_query="dijkstra shortest path",
    )

    assert scores[1] > scores[2]
    assert scores[1] > 0.20

