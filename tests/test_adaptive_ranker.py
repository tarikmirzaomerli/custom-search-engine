import pytest
from search_engine.index.index_builder import IndexBuilder
from search_engine.models.document import Document
from search_engine.search.adaptive_ranker import AdaptiveSemanticHybridRanker
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import RankerFactory
from search_engine.storage.document_store import DocumentStore


def test_adaptive_ranker_factory_resolution():
    ranker = RankerFactory.get_ranker("adaptive_semantic_hybrid")
    assert isinstance(ranker, AdaptiveSemanticHybridRanker)

    ranker_alias = RankerFactory.get_ranker("adaptive")
    assert isinstance(ranker_alias, AdaptiveSemanticHybridRanker)


def test_adaptive_ranker_scoring_batch():
    d1 = Document(doc_id=1, title="Graph Traversal Algorithms", content="Breadth first search and depth first search traversal.", metadata={"category": "Algorithms"})
    d2 = Document(doc_id=2, title="Database Transaction Management", content="ACID compliance and isolation levels.", metadata={"category": "Databases"})

    doc_store = DocumentStore()
    doc_store.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])

    engine = SearchEngine(index=idx, doc_store=doc_store)

    results = engine.search("graph traversal", ranker="adaptive_semantic_hybrid", top_k=2, use_cache=False)
    assert len(results) > 0
    assert results[0].doc_id == 1
