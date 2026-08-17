import pytest

from search_engine.index.index_builder import IndexBuilder
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.search.field_boost import FieldBoostConfig, FieldBooster
from search_engine.storage.document_store import DocumentStore


@pytest.fixture
def field_boost_setup():
    d1 = Document(
        doc_id=1,
        title="Binary Search Algorithm",
        content="This document explains how binary search operates.",
        metadata={"category": "Algorithms"}
    )
    d2 = Document(
        doc_id=2,
        title="Sorting Fundamentals",
        content="Quick sort and merge sort algorithms.",
        metadata={"category": "Algorithms"}
    )
    d3 = Document(
        doc_id=3,
        title="Operating Systems Memory",
        content="Memory management in OS.",
        metadata={"category": "Operating Systems"}
    )
    d4 = Document(
        doc_id=4,
        title="Old Document Without Category",
        content="No category metadata here.",
        metadata={}
    )

    doc_store = DocumentStore()
    doc_store.add_batch([d1, d2, d3, d4])
    idx = IndexBuilder().build([d1, d2, d3, d4])

    return engine_fixture(idx, doc_store), d1, d2, d3, d4


def engine_fixture(idx, ds):
    return SearchEngine(index=idx, doc_store=ds)


def test_title_term_boost():
    config = FieldBoostConfig(title_boost=2.5, category_boost=1.5)
    booster = FieldBooster(config=config)

    doc1 = Document(doc_id=1, title="Binary Search", content="search algorithm", metadata={})
    doc2 = Document(doc_id=2, title="Other Title", content="search algorithm", metadata={})

    # Query term 'binary' in doc1 title -> gets title boost
    boost1 = booster.compute_boost(doc1, ["binary"])
    boost2 = booster.compute_boost(doc2, ["binary"])

    assert boost1 > boost2
    assert boost1 == pytest.approx(1.0 + 2.5)
    assert boost2 == 1.0


def test_category_term_boost():
    config = FieldBoostConfig(title_boost=2.5, category_boost=1.5)
    booster = FieldBooster(config=config)

    doc1 = Document(doc_id=1, title="General", content="details", metadata={"category": "Algorithms"})
    doc2 = Document(doc_id=2, title="General", content="details", metadata={"category": "Hardware"})

    boost1 = booster.compute_boost(doc1, ["algorithms"])
    boost2 = booster.compute_boost(doc2, ["algorithms"])

    assert boost1 > boost2
    assert boost1 == pytest.approx(1.0 + 1.5)
    assert boost2 == 1.0


def test_title_and_category_boost_combined():
    config = FieldBoostConfig(title_boost=2.5, category_boost=1.5)
    booster = FieldBooster(config=config)

    doc = Document(doc_id=1, title="Algorithms Guide", content="details", metadata={"category": "Algorithms"})
    # 'algorithms' matches both title and category -> 1.0 + 2.5 + 1.5 = 5.0
    boost = booster.compute_boost(doc, ["algorithms"])
    assert boost == pytest.approx(5.0)


def test_exact_title_match_vs_partial():
    config = FieldBoostConfig(exact_title_match_boost=5.0, exact_title_phrase_boost=3.0, title_boost=2.0)
    booster = FieldBooster(config=config)

    doc_exact = Document(doc_id=1, title="Binary Search", content="text", metadata={})
    doc_partial = Document(doc_id=2, title="Binary Search Algorithm Guide", content="text", metadata={})

    boost_exact = booster.compute_boost(doc_exact, ["binary", "search"], raw_query="Binary Search")
    boost_partial = booster.compute_boost(doc_partial, ["binary", "search"], raw_query="Binary Search")

    assert boost_exact > boost_partial


def test_old_document_without_category_metadata():
    booster = FieldBooster()
    doc_old = Document(doc_id=4, title="Old Document", content="text", metadata={})
    boost = booster.compute_boost(doc_old, ["text"])
    assert boost == 1.0


def test_search_engine_bm25_with_field_boost():
    d1 = Document(doc_id=1, title="Binary Search Algorithm", content="binary search text", metadata={"category": "Algorithms"})
    d2 = Document(doc_id=2, title="Overview", content="binary search algorithm text", metadata={"category": "General"})

    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])

    engine = SearchEngine(index=idx, doc_store=ds)

    res_no_boost = engine.search("binary search", ranker="bm25", enable_field_boosting=False)
    res_boosted = engine.search("binary search", ranker="bm25+boost")

    # In res_boosted, doc 1 (title: "Binary Search Algorithm") gets higher score due to title and category boost
    assert res_boosted[0].doc_id == 1
    assert res_boosted[0].score > res_no_boost[0].score


def test_boolean_with_field_boost():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search algorithm", metadata={"category": "Algorithms"})
    d2 = Document(doc_id=2, title="Sorting", content="binary search algorithm", metadata={})

    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])

    engine = SearchEngine(index=idx, doc_store=ds)
    results = engine.search("binary AND search", ranker="bm25+boost")
    assert len(results) == 2
    assert results[0].doc_id == 1  # Title boost elevates Doc 1 to Rank 1


def test_phrase_with_field_boost():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search algorithm", metadata={})
    d2 = Document(doc_id=2, title="Data Structure", content="binary search algorithm", metadata={})

    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])

    engine = SearchEngine(index=idx, doc_store=ds)
    results = engine.search('"binary search"', ranker="bm25+boost")
    assert len(results) == 2
    assert results[0].doc_id == 1


def test_tfidf_with_field_boost():
    d1 = Document(doc_id=1, title="Algorithms", content="algorithm text", metadata={})
    ds = DocumentStore()
    ds.add(d1)
    idx = IndexBuilder().build([d1])
    engine = SearchEngine(index=idx, doc_store=ds)

    r_base = engine.search("algorithm", ranker="tfidf", enable_field_boosting=False)
    r_boost = engine.search("algorithm", ranker="tfidf+boost")

    assert r_boost[0].score > r_base[0].score


def test_additive_boosting_mode():
    config = FieldBoostConfig(title_boost=2.5, mode="additive")
    booster = FieldBooster(config=config)

    doc = Document(doc_id=1, title="Binary Search", content="text", metadata={})
    boosted_score = booster.apply_boost(10.0, doc, ["binary"])
    # Base score (10.0) + title boost (2.5) = 12.5
    assert boosted_score == pytest.approx(12.5)
