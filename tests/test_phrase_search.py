from pathlib import Path
import pytest

from search_engine.boolean.ast import AndNode, OrNode, PhraseNode, TermNode
from search_engine.boolean.evaluator import BooleanQueryEvaluator
from search_engine.boolean.parser import BooleanParser, BooleanSyntaxError
from search_engine.index.index_builder import IndexBuilder
from search_engine.index.intersection import intersect_positional, intersect_positional_multi
from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


@pytest.fixture
def phrase_engine():
    doc1 = Document(doc_id=1, title="D1", content="binary search algorithm is fast")
    doc2 = Document(doc_id=2, title="D2", content="search binary tree data structure")
    doc3 = Document(doc_id=3, title="D3", content="binary tree search algorithm")
    doc4 = Document(doc_id=4, title="D4", content="quick sort algorithm")

    doc_store = DocumentStore()
    doc_store.add_batch([doc1, doc2, doc3, doc4])

    builder = IndexBuilder()
    index = builder.build([doc1, doc2, doc3, doc4])

    return SearchEngine(index=index, doc_store=doc_store), index


def test_positional_intersection_basic(phrase_engine):
    engine, index = phrase_engine
    p_binary = index.get_postings("binary")
    p_search = index.get_postings("search")

    # binary @ pos, search @ pos+1
    matched = intersect_positional(p_binary, p_search, k=1)
    # doc1 has "binary search", doc3 has "binary tree search" (gap 2) -> only doc1
    assert matched == [1]


def test_two_term_phrase_query(phrase_engine):
    engine, _ = phrase_engine
    results = engine.search('"binary search"')
    assert len(results) == 1
    assert results[0].doc_id == 1


def test_reversed_phrase_query(phrase_engine):
    engine, _ = phrase_engine
    # doc2 has "search binary", doc1 has "binary search"
    results = engine.search('"search binary"')
    assert len(results) == 1
    assert results[0].doc_id == 2


def test_multi_term_phrase_query(phrase_engine):
    engine, _ = phrase_engine
    # "binary search algorithm" matches doc1 (pos 0, 1, 2). doc3 has "binary tree search algorithm"
    results = engine.search('"binary search algorithm"')
    assert len(results) == 1
    assert results[0].doc_id == 1


def test_unknown_term_phrase_query(phrase_engine):
    engine, _ = phrase_engine
    assert engine.search('"binary quantum"') == []
    assert engine.search('"quantum search"') == []


def test_phrase_with_boolean_and(phrase_engine):
    engine, _ = phrase_engine
    results = engine.search('"binary search" AND algorithm')
    assert len(results) == 1
    assert results[0].doc_id == 1


def test_phrase_with_boolean_or(phrase_engine):
    engine, _ = phrase_engine
    results = engine.search('"binary search" OR sort')
    doc_ids = {r.doc_id for r in results}
    assert doc_ids == {1, 4}


def test_not_phrase_query(phrase_engine):
    engine, _ = phrase_engine
    # Total docs: [1, 2, 3, 4]. "binary search" matches doc 1 -> NOT "binary search" = [2, 3, 4]
    results = engine.search('NOT "binary search"')
    doc_ids = {r.doc_id for r in results}
    assert doc_ids == {2, 3, 4}


def test_parenthesized_phrase_query(phrase_engine):
    engine, _ = phrase_engine
    results = engine.search('(sort OR "binary search") AND algorithm')
    doc_ids = {r.doc_id for r in results}
    assert doc_ids == {1, 4}


def test_operators_inside_phrase_treated_as_terms(phrase_engine):
    engine, _ = phrase_engine
    parser = BooleanParser()
    ast = parser.parse('"search AND algorithm"')
    assert isinstance(ast, PhraseNode)
    assert ast.raw_phrase == "search AND algorithm"
    # Normalizer removes 'and' as stopword -> terms = ['search', 'algorithm']
    assert ast.terms == ["search", "algorithm"]


def test_unclosed_quote_raises_syntax_error(phrase_engine):
    engine, _ = phrase_engine
    parser = BooleanParser()
    with pytest.raises(BooleanSyntaxError):
        parser.parse('"binary search')


def test_empty_phrase_returns_empty_results(phrase_engine):
    engine, _ = phrase_engine
    assert engine.search('""') == []


def test_implicit_and_with_phrase(phrase_engine):
    engine, _ = phrase_engine
    results = engine.search('algorithm "binary search"')
    assert len(results) == 1
    assert results[0].doc_id == 1


def test_turkish_phrase_support():
    doc = Document(doc_id=10, title="TR", content="İşletim sistemi bellek yönetimini sağlar.")
    ds = DocumentStore()
    ds.add(doc)
    idx = IndexBuilder().build([doc])
    engine = SearchEngine(index=idx, doc_store=ds)

    results = engine.search('"İŞLETİM SİSTEMİ"')
    assert len(results) == 1
    assert results[0].doc_id == 10


def test_phrase_search_real_dataset():
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    ds = DocumentStore()
    ds.add_batch(documents)
    idx = IndexBuilder().build(documents)
    engine = SearchEngine(index=idx, doc_store=ds)

    results = engine.search('"binary search"', top_k=5)
    assert len(results) > 0
    top_res = results[0]
    assert "Binary Search" in top_res.title
