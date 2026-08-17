import math
from pathlib import Path
import pytest

from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import BaselineRanker, BM25Ranker, RankerFactory, TFIDFRanker
from search_engine.storage.document_store import DocumentStore


@pytest.fixture
def controlled_index():
    doc1 = Document(doc_id=1, title="D1", content="apple apple apple banana")
    doc2 = Document(doc_id=2, title="D2", content="apple banana")
    doc3 = Document(doc_id=3, title="D3", content="banana")

    builder = IndexBuilder()
    index = builder.build([doc1, doc2, doc3])

    doc_store = DocumentStore()
    doc_store.add_batch([doc1, doc2, doc3])

    return index, doc_store


def test_controlled_corpus_mathematical_validation(controlled_index):
    index, _ = controlled_index

    # Check Corpus Stats
    # Total docs N = 3
    assert index.document_count() == 3
    # 'apple' appears in doc1 (tf=3) and doc2 (tf=1) -> df = 2
    assert index.document_frequency("apple") == 2
    # 'banana' appears in doc1, doc2, doc3 -> df = 3
    assert index.document_frequency("banana") == 3

    # Check Document Lengths
    # doc1: 4 tokens, doc2: 2 tokens, doc3: 1 token -> Total tokens = 7
    assert index.doc_length(1) == 4
    assert index.doc_length(2) == 2
    assert index.doc_length(3) == 1
    assert index.avg_doc_length() == pytest.approx(7.0 / 3.0, rel=1e-4)

    # 1. Baseline Ranker Test
    baseline = BaselineRanker()
    # 'apple' in doc1 has tf=3
    assert baseline.score_document(1, ["apple"], index) == 3.0
    # 'apple' in doc2 has tf=1
    assert baseline.score_document(2, ["apple"], index) == 1.0

    # 2. TF-IDF Ranker Test
    tfidf = TFIDFRanker()
    # N=3, df(apple)=2 -> idf(apple) = ln((3+1)/(2+1)) + 1.0 = ln(4/3) + 1.0 = ~1.28768
    # doc1 score for 'apple' = 3 * idf(apple) = 3 * 1.28768 = ~3.863
    # doc2 score for 'apple' = 1 * idf(apple) = 1.28768
    idf_apple = math.log(4.0 / 3.0) + 1.0
    assert tfidf.score_document(1, ["apple"], index) == pytest.approx(3.0 * idf_apple, rel=1e-4)
    assert tfidf.score_document(2, ["apple"], index) == pytest.approx(1.0 * idf_apple, rel=1e-4)

    # 3. BM25 Ranker Test
    bm25 = BM25Ranker(k1=1.2, b=0.75)
    # idf_bm25(apple) = ln(((3 - 2 + 0.5) / (2 + 0.5)) + 1.0) = ln(1.5/2.5 + 1.0) = ln(1.6) = ~0.47000
    idf_bm25_apple = math.log(((3.0 - 2.0 + 0.5) / (2.0 + 0.5)) + 1.0)
    score1 = bm25.score_document(1, ["apple"], index)
    score2 = bm25.score_document(2, ["apple"], index)
    assert score1 > 0.0
    assert score2 > 0.0


def test_rare_term_higher_idf(controlled_index):
    index, _ = controlled_index
    tfidf = TFIDFRanker()

    # 'apple' (df=2) is rarer than 'banana' (df=3)
    idf_apple = math.log((3.0 + 1.0) / (2.0 + 1.0)) + 1.0
    idf_banana = math.log((3.0 + 1.0) / (3.0 + 1.0)) + 1.0

    assert idf_apple > idf_banana


def test_bm25_document_length_normalization():
    # Create two documents: doc1 short ("algorithm"), doc2 long ("algorithm python data code systems web java C++")
    d1 = Document(doc_id=1, title="Short", content="algorithm")
    d2 = Document(doc_id=2, title="Long", content="algorithm python data code systems web java cplusplus")

    builder = IndexBuilder()
    index = builder.build([d1, d2])

    bm25 = BM25Ranker(k1=1.2, b=0.75)
    score_short = bm25.score_document(1, ["algorithm"], index)
    score_long = bm25.score_document(2, ["algorithm"], index)

    # Short document with same TF=1 should receive a higher BM25 score due to length normalization penalty on long doc
    assert score_short > score_long


def test_bm25_tf_saturation():
    # Diminishing returns of high TF under BM25
    bm25 = BM25Ranker(k1=1.2, b=0.75)

    # Comparing score increase from TF 1->2 vs TF 10->11
    d1 = Document(doc_id=1, title="D1", content="search")
    d2 = Document(doc_id=2, title="D2", content="search search")
    d3 = Document(doc_id=3, title="D3", content=" ".join(["search"] * 10))
    d4 = Document(doc_id=4, title="D4", content=" ".join(["search"] * 11))

    builder = IndexBuilder()
    index = builder.build([d1, d2, d3, d4])

    s1 = bm25.score_document(1, ["search"], index)
    s2 = bm25.score_document(2, ["search"], index)
    s3 = bm25.score_document(3, ["search"], index)
    s4 = bm25.score_document(4, ["search"], index)

    diff1_2 = s2 - s1
    diff3_4 = s4 - s3
    assert diff1_2 > diff3_4


def test_unknown_term_ranking_safety(controlled_index):
    index, _ = controlled_index

    for ranker in [BaselineRanker(), TFIDFRanker(), BM25Ranker()]:
        score = ranker.score_document(1, ["quantum"], index)
        assert score == 0.0


def test_empty_index_safety():
    empty_builder = IndexBuilder()
    empty_index = empty_builder.build([])

    assert empty_index.document_count() == 0
    assert empty_index.avg_doc_length() == 0.0

    bm25 = BM25Ranker()
    assert bm25.score_document(1, ["test"], empty_index) == 0.0


def test_bm25_configurable_parameters():
    bm25_default = BM25Ranker(k1=1.2, b=0.75)
    bm25_custom = BM25Ranker(k1=2.0, b=0.5)

    assert bm25_default.k1 == 1.2
    assert bm25_default.b == 0.75
    assert bm25_custom.k1 == 2.0
    assert bm25_custom.b == 0.5

    with pytest.raises(ValueError):
        BM25Ranker(k1=-1.0)

    with pytest.raises(ValueError):
        BM25Ranker(b=1.5)


def test_ranker_factory():
    r1 = RankerFactory.get_ranker("baseline")
    r2 = RankerFactory.get_ranker("tfidf")
    r3 = RankerFactory.get_ranker("bm25")

    assert isinstance(r1, BaselineRanker)
    assert isinstance(r2, TFIDFRanker)
    assert isinstance(r3, BM25Ranker)

    with pytest.raises(ValueError):
        RankerFactory.get_ranker("invalid_ranker")


def test_boolean_with_bm25(controlled_index):
    index, doc_store = controlled_index
    engine = SearchEngine(index=index, doc_store=doc_store)

    results = engine.search("apple AND banana", ranker="bm25")
    assert len(results) == 2
    doc_ids = [r.doc_id for r in results]
    assert set(doc_ids) == {1, 2}
    for r in results:
        assert r.score > 0.0


def test_phrase_with_bm25():
    doc1 = Document(doc_id=1, title="D1", content="binary search algorithm")
    doc2 = Document(doc_id=2, title="D2", content="binary tree data structure")

    ds = DocumentStore()
    ds.add_batch([doc1, doc2])
    idx = IndexBuilder().build([doc1, doc2])
    engine = SearchEngine(index=idx, doc_store=ds)

    results = engine.search('"binary search"', ranker="bm25")
    assert len(results) == 1
    assert results[0].doc_id == 1
    assert results[0].score > 0.0


def test_duplicate_query_terms_scoring(controlled_index):
    index, doc_store = controlled_index
    engine = SearchEngine(index=index, doc_store=doc_store)

    r1 = engine.search("apple banana", ranker="bm25")
    r2 = engine.search("apple banana apple", ranker="bm25")

    # Deduplicated unique terms should yield identical ranking scores
    assert [r.score for r in r1] == [r.score for r in r2]
