import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import RankerFactory
from search_engine.storage.document_store import DocumentStore


@pytest.fixture
def sample_engine(tmp_path):
    d1 = tmp_path / "doc1.txt"
    d1.write_text("Binary search algorithm in sorted arrays.", encoding="utf-8")
    d2 = tmp_path / "doc2.txt"
    d2.write_text("Linear search algorithm traverses sequentially.", encoding="utf-8")

    loader = DocumentLoader()
    docs = loader.load_directory(tmp_path)
    store = DocumentStore()
    store.add_batch(docs)
    index = IndexBuilder().build(docs)

    return SearchEngine(index=index, doc_store=store)


def test_all_eight_rankers_supported(sample_engine):
    ranker_names = [
        "baseline",
        "tfidf",
        "bm25",
        "bm25+boost",
        "hybrid",
        "semantic",
        "semantic_hybrid",
        "semantic_hybrid_v2",
    ]
    for r_name in ranker_names:
        results = sample_engine.search("binary search", ranker=r_name)
        assert len(results) > 0
        assert results[0].score >= 0.0
        assert results[0].explanation is not None


def test_missing_optional_explanation_handling():
    from search_engine.api.models import SearchResultItemResponse

    item = SearchResultItemResponse(
        rank=1,
        doc_id=1,
        title="Test Doc",
        score=10.5,
        category="Test",
        snippet="Snippet",
        explanation=None,
    )
    assert item.explanation is None
    assert item.doc_id == 1
