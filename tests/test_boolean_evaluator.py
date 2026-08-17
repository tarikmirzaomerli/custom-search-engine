from pathlib import Path
import pytest

from search_engine.boolean.evaluator import BooleanQueryEvaluator
from search_engine.boolean.parser import BooleanParser
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


@pytest.fixture
def boolean_evaluator():
    doc1 = Document(doc_id=1, title="D1", content="binary search algorithm")
    doc2 = Document(doc_id=2, title="D2", content="quick sort algorithm")
    doc3 = Document(doc_id=3, title="D3", content="binary tree data structure")
    doc4 = Document(doc_id=4, title="D4", content="graph algorithm tree")

    builder = IndexBuilder()
    index = builder.build([doc1, doc2, doc3, doc4])
    return BooleanQueryEvaluator(index=index), BooleanParser(), index


def test_evaluator_and_query(boolean_evaluator):
    evaluator, parser, index = boolean_evaluator
    ast = parser.parse("binary AND search")
    docs = evaluator.evaluate(ast)
    assert docs == [1]


def test_evaluator_or_query(boolean_evaluator):
    evaluator, parser, index = boolean_evaluator
    ast = parser.parse("binary OR sort")
    docs = evaluator.evaluate(ast)
    assert docs == [1, 2, 3]


def test_evaluator_not_query(boolean_evaluator):
    evaluator, parser, index = boolean_evaluator
    # Total docs: [1, 2, 3, 4]. "tree" occurs in 3 and 4 -> NOT tree = [1, 2]
    ast = parser.parse("NOT tree")
    docs = evaluator.evaluate(ast)
    assert docs == [1, 2]


def test_evaluator_and_not_query(boolean_evaluator):
    evaluator, parser, index = boolean_evaluator
    # binary occurs in 1, 3. tree occurs in 3, 4 -> binary AND NOT tree = [1]
    ast = parser.parse("binary AND NOT tree")
    docs = evaluator.evaluate(ast)
    assert docs == [1]


def test_unknown_terms_boolean_behavior(boolean_evaluator):
    evaluator, parser, index = boolean_evaluator

    # binary AND quantum -> [1, 3] ∩ [] = []
    ast1 = parser.parse("binary AND quantum")
    assert evaluator.evaluate(ast1) == []

    # binary OR quantum -> [1, 3] ∪ [] = [1, 3]
    ast2 = parser.parse("binary OR quantum")
    assert evaluator.evaluate(ast2) == [1, 3]

    # NOT quantum -> All_Docs \ [] = All_Docs [1, 2, 3, 4]
    ast3 = parser.parse("NOT quantum")
    assert evaluator.evaluate(ast3) == [1, 2, 3, 4]


def test_boolean_search_engine_real_dataset():
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    ds = DocumentStore()
    ds.add_batch(documents)
    idx = IndexBuilder().build(documents)
    engine = SearchEngine(index=idx, doc_store=ds)

    # 1. binary AND search -> docs matching both
    res_and = engine.search("binary AND search")
    assert len(res_and) > 0
    for r in res_and:
        assert "binary" in r.matched_terms
        assert "search" in r.matched_terms

    # 2. search NOT tree -> docs matching search but NOT tree token
    res_not = engine.search("search NOT tree")
    assert len(res_not) > 0
    tree_postings = idx.get_postings("tree")
    for r in res_not:
        assert not tree_postings.contains(r.doc_id)
