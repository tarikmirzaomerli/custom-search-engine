import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.phase20_ranker import Phase20AdaptiveRanker, Phase20Config
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def test_top_k_reranking_behavior(tmp_path):
    docs_data = [
        ("doc1.txt", "Binary Search Algorithm in C++"),
        ("doc2.txt", "Sorting and searching algorithms"),
        ("doc3.txt", "Database indexing structures"),
    ]
    docs = []
    for fname, text in docs_data:
        p = tmp_path / fname
        p.write_text(text, encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    cfg = Phase20Config(rerank_k=2)
    ranker = Phase20AdaptiveRanker(config=cfg)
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
    # Document 1 has exact phrase and title match, so top-k reranker should rank it top
    doc1_id = [d.doc_id for d in docs if "Binary Search Algorithm" in d.content][0]
    top_doc = max(scores.keys(), key=lambda k: scores[k])
    assert top_doc == doc1_id
