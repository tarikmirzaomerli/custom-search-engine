from pathlib import Path
import numpy as np
import pytest
from fastapi.testclient import TestClient

from search_engine.api.app import app
from search_engine.index.index_builder import IndexBuilder
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import RankerFactory
from search_engine.search.semantic_ranker import SemanticHybridConfig, SemanticHybridRanker, SemanticRanker
from search_engine.semantic.embedder import SentenceEmbedder
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore

client = TestClient(app)


# --- 1. EMBEDDER TESTS ---

def test_embedder_dimension_and_empty():
    embedder = SentenceEmbedder()
    vec = embedder.embed_text("Binary Search Algorithm")
    assert isinstance(vec, np.ndarray)
    assert vec.shape == (384,)
    
    empty_vec = embedder.embed_text("")
    assert empty_vec.shape == (384,)
    assert np.all(empty_vec == 0.0)


def test_embedder_batch():
    embedder = SentenceEmbedder()
    matrix = embedder.embed_batch(["Binary search", "Quick sort", ""])
    assert matrix.shape == (3, 384)


# --- 2. VECTOR STORE TESTS ---

def test_vector_store_build_and_cache(tmp_path):
    d1 = Document(doc_id=1, title="Binary Search", content="binary search algorithm details", metadata={"category": "Algorithms"})
    d2 = Document(doc_id=2, title="Quick Sort", content="quick sort algorithm details", metadata={"category": "Algorithms"})
    
    store = VectorStore(cache_dir=tmp_path)
    store.build_or_load([d1, d2])

    assert store.matrix is not None
    assert store.matrix.shape == (2, 384)
    assert store.doc_id_to_idx[1] == 0
    assert store.doc_id_to_idx[2] == 1

    # Reload from cache
    store2 = VectorStore(cache_dir=tmp_path)
    store2.build_or_load([d1, d2])
    assert store2.corpus_hash == store.corpus_hash
    assert store2.matrix.shape == (2, 384)


def test_vector_store_cache_invalidation(tmp_path):
    d1 = Document(doc_id=1, title="Binary Search", content="content 1", metadata={})
    store = VectorStore(cache_dir=tmp_path)
    store.build_or_load([d1])
    hash1 = store.corpus_hash

    # Modified document content
    d1_mod = Document(doc_id=1, title="Binary Search Modified", content="content 1 updated", metadata={})
    store.build_or_load([d1_mod])
    hash2 = store.corpus_hash

    assert hash1 != hash2


# --- 3. COSINE SIMILARITY & RETRIEVER TESTS ---

def test_semantic_retriever_cosine_similarity(tmp_path):
    d1 = Document(doc_id=1, title="Binary Search Algorithm", content="binary search algorithm details", metadata={})
    d2 = Document(doc_id=2, title="Database Indexing B-Tree", content="b-tree database indexing details", metadata={})

    store = VectorStore(cache_dir=tmp_path)
    store.build_or_load([d1, d2])

    retriever = SemanticRetriever(vector_store=store)
    scores = retriever.compute_similarity_all("binary search")

    assert len(scores) == 2
    assert scores[1] >= scores[2]
    assert 0.0 <= scores[1] <= 1.0


def test_semantic_retriever_zero_vector_handling(tmp_path):
    store = VectorStore(cache_dir=tmp_path)
    store.build_or_load([])
    retriever = SemanticRetriever(vector_store=store)
    scores = retriever.compute_similarity_all("query")
    assert scores == {}


# --- 4. RANKER FACTORY & HYBRID TESTS ---

def test_ranker_factory_semantic_options():
    r1 = RankerFactory.get_ranker("semantic")
    assert isinstance(r1, SemanticRanker)

    r2 = RankerFactory.get_ranker("semantic_hybrid")
    assert isinstance(r2, SemanticHybridRanker)


def test_semantic_hybrid_config_normalization():
    cfg = SemanticHybridConfig(w_bm25=1.0, w_tfidf=1.0, w_title=1.0, w_phrase=1.0, w_semantic=1.0)
    assert cfg.w_bm25 == pytest.approx(0.2)
    assert cfg.w_semantic == pytest.approx(0.2)


# --- 5. SEARCH ENGINE SEMANTIC EXECUTION TESTS ---

def test_search_engine_semantic_search(tmp_path):
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text algorithm", metadata={"category": "Algorithms"})
    d2 = Document(doc_id=2, title="Linear Search", content="linear search algorithm", metadata={"category": "Algorithms"})
    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])

    v_store = VectorStore(cache_dir=tmp_path)
    v_store.build_or_load([d1, d2])

    engine = SearchEngine(index=idx, doc_store=ds, vector_store=v_store)
    
    # Pure Semantic Search
    sem_results = engine.search("binary search", ranker="semantic")
    assert len(sem_results) > 0
    assert sem_results[0].doc_id == 1

    # Semantic Hybrid Search
    hybrid_results = engine.search("binary search", ranker="semantic_hybrid")
    assert len(hybrid_results) > 0
    assert hybrid_results[0].doc_id == 1


# --- 6. FASTAPI REST API TESTS ---

def test_api_semantic_rankers():
    res1 = client.get("/api/search?q=binary+search&ranker=semantic&top_k=5")
    assert res1.status_code == 200
    assert res1.json()["ranker"] == "semantic"

    res2 = client.get("/api/search?q=binary+search&ranker=semantic_hybrid&top_k=5")
    assert res2.status_code == 200
    assert res2.json()["ranker"] == "semantic_hybrid"
