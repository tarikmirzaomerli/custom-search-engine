from pathlib import Path
import pytest

from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document
from search_engine.models.search_result import SearchResult
from search_engine.search.engine import SearchEngine
from search_engine.search.snippet import SnippetGenerator
from search_engine.storage.document_store import DocumentStore


@pytest.fixture
def sample_engine():
    doc1 = Document(
        doc_id=1,
        title="Binary Search Algorithm",
        content="Binary search is a fast search algorithm in O(log N) time.",
        metadata={"category": "Algorithms"}
    )
    doc2 = Document(
        doc_id=2,
        title="Sorting Algorithms",
        content="Quick sort and merge sort are popular divide and conquer algorithms.",
        metadata={"category": "Algorithms"}
    )
    doc3 = Document(
        doc_id=3,
        title="Empty Doc",
        content=""
    )

    doc_store = DocumentStore()
    doc_store.add_batch([doc1, doc2, doc3])

    builder = IndexBuilder()
    index = builder.build([doc1, doc2, doc3])

    return SearchEngine(index=index, doc_store=doc_store)


def test_single_term_search(sample_engine):
    results = sample_engine.search("binary")
    assert len(results) == 1
    res = results[0]
    assert isinstance(res, SearchResult)
    assert res.doc_id == 1
    assert res.title == "Binary Search Algorithm"
    assert "binary" in res.matched_terms
    assert res.score >= 1.0
    assert "Binary search" in res.snippet


def test_unknown_term_search(sample_engine):
    results = sample_engine.search("quantum")
    assert results == []


def test_empty_and_whitespace_query(sample_engine):
    assert sample_engine.search("") == []
    assert sample_engine.search("   \t\n") == []


def test_case_insensitive_and_turkish_search(sample_engine):
    # Case insensitivity
    res1 = sample_engine.search("SEARCH")
    res2 = sample_engine.search("search")
    assert [r.doc_id for r in res1] == [r.doc_id for r in res2]

    # Turkish character matching
    tr_doc = Document(doc_id=10, title="İşletim Sistemleri", content="İşletim sistemleri bellek yönetimini kontrol eder.")
    ds = DocumentStore()
    ds.add(tr_doc)
    idx = IndexBuilder().build([tr_doc])
    engine = SearchEngine(index=idx, doc_store=ds)

    tr_res = engine.search("İŞLETİM")
    assert len(tr_res) == 1
    assert tr_res[0].doc_id == 10


def test_multi_term_or_search(sample_engine):
    # "binary" matches doc 1, "sort" matches doc 2 -> Multi-term OR matches both
    results = sample_engine.search("binary sort")
    assert len(results) == 2
    doc_ids = {r.doc_id for r in results}
    assert doc_ids == {1, 2}


def test_duplicate_query_terms(sample_engine):
    results1 = sample_engine.search("binary search")
    results2 = sample_engine.search("binary search binary")
    assert [r.doc_id for r in results1] == [r.doc_id for r in results2]


def test_partial_unknown_query_terms(sample_engine):
    # "binary" is known, "quantum" is unknown -> evaluates "binary"
    results = sample_engine.search("binary quantum")
    assert len(results) == 1
    assert results[0].doc_id == 1


def test_tf_based_baseline_ranking(sample_engine):
    # Create doc where "search" appears 3 times vs doc where "search" appears 1 time
    d1 = Document(doc_id=1, title="Doc 1", content="search search search")
    d2 = Document(doc_id=2, title="Doc 2", content="search algorithm")

    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])
    engine = SearchEngine(index=idx, doc_store=ds)

    results = engine.search("search")
    assert len(results) == 2
    # Rank 1 must be Doc 1 (Score=3.0), Rank 2 Doc 2 (Score=1.0)
    assert results[0].doc_id == 1
    assert results[0].score == 3.0
    assert results[1].doc_id == 2
    assert results[1].score == 1.0


def test_snippet_generation():
    sg = SnippetGenerator(window_size=60)
    content = "An array is a linear data structure storing elements in contiguous memory locations."
    snippet = sg.generate(content, matched_terms=["linear"])
    assert "linear" in snippet


def test_search_engine_real_dataset():
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    ds = DocumentStore()
    ds.add_batch(documents)
    idx = IndexBuilder().build(documents)
    engine = SearchEngine(index=idx, doc_store=ds)

    results = engine.search("binary search algorithm", top_k=5)
    assert len(results) > 0
    top_result = results[0]
    assert "Binary Search" in top_result.title
    assert top_result.score > 0
