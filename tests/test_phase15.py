from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from search_engine.api.app import app
from search_engine.index.index_builder import IndexBuilder
from search_engine.models.document import Document
from search_engine.query.normalizer import QueryNormalizer
from search_engine.search.engine import SearchEngine
from search_engine.search.field_boost import FieldBoostConfig, FieldBooster
from search_engine.search.hybrid_ranker import HybridConfig, HybridRanker
from search_engine.search.ranking import BM25Ranker, RankerFactory
from search_engine.search.signals import RankingSignalExtractor
from search_engine.storage.document_store import DocumentStore

client = TestClient(app)


# --- 1. QUERY NORMALIZATION TESTS ---

def test_query_normalizer_basic():
    assert QueryNormalizer.normalize("  Binary-Search   Algorithm!!! ") == "binary search algorithm"
    assert QueryNormalizer.normalize("HTTP_Protocol--Suite") == "http protocol suite"
    assert QueryNormalizer.normalize("") == ""
    assert QueryNormalizer.normalize(None) == ""


def test_query_normalizer_turkish_casing():
    assert QueryNormalizer.normalize("İĞDİR İSTANBUL") == "iğdir istanbul"


# --- 2. BM25 TUNING TESTS ---

def test_bm25_ranker_custom_parameters():
    ranker = BM25Ranker(k1=1.5, b=0.0)
    assert ranker.k1 == 1.5
    assert ranker.b == 0.0

    with pytest.raises(ValueError):
        BM25Ranker(k1=-0.5, b=0.5)

    with pytest.raises(ValueError):
        BM25Ranker(k1=1.2, b=1.5)


# --- 3. METADATA BOOST TESTS ---

def test_field_booster_custom_config():
    cfg = FieldBoostConfig(title_boost=3.0, category_boost=1.0)
    booster = FieldBooster(config=cfg)

    doc = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={"category": "Algorithms"})
    boost = booster.compute_boost(doc, matched_terms=["binary"], raw_query="binary search")
    assert boost > 1.0


# --- 4. RANKING SIGNALS TESTS ---

def test_ranking_signal_extractor():
    doc = Document(doc_id=1, title="Binary Search Algorithm", content="binary search algorithm details", metadata={})
    
    title_sig = RankingSignalExtractor.extract_title_signal(doc, "binary search algorithm", ["binary", "search", "algorithm"])
    assert title_sig == 1.0

    phrase_sig = RankingSignalExtractor.extract_phrase_signal(doc, "binary search algorithm")
    assert phrase_sig == 1.0

    no_match_sig = RankingSignalExtractor.extract_phrase_signal(doc, "nonexistent term")
    assert no_match_sig == 0.0


# --- 5. HYBRID RANKER TESTS ---

def test_hybrid_ranker_config_normalization():
    cfg = HybridConfig(w_bm25=1.0, w_tfidf=1.0, w_title=1.0, w_phrase=1.0)
    assert cfg.w_bm25 == pytest.approx(0.25)
    assert cfg.w_tfidf == pytest.approx(0.25)
    assert cfg.w_title == pytest.approx(0.25)
    assert cfg.w_phrase == pytest.approx(0.25)


def test_hybrid_ranker_scoring_batch():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text algorithm", metadata={"category": "Algorithms"})
    d2 = Document(doc_id=2, title="Linear Search", content="linear search algorithm", metadata={"category": "Algorithms"})
    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])

    hybrid = HybridRanker()
    scores = hybrid.score_batch(
        candidate_doc_ids=[1, 2],
        matched_terms_map={1: ["binary", "search"], 2: ["search"]},
        index=idx,
        doc_map={1: d1, 2: d2},
        raw_query="binary search"
    )

    assert len(scores) == 2
    assert scores[1] > scores[2]


def test_ranker_factory_hybrid():
    ranker = RankerFactory.get_ranker("hybrid")
    assert isinstance(ranker, HybridRanker)


# --- 6. FASTAPI API HYBRID TESTS ---

def test_api_search_hybrid_ranker():
    response = client.get("/api/search?q=binary+search&ranker=hybrid&top_k=5")
    assert response.status_code == 200
    data = response.json()
    assert data["ranker"] == "hybrid"
    assert "results" in data
    assert len(data["results"]) > 0


def test_api_search_invalid_ranker():
    response = client.get("/api/search?q=binary&ranker=invalid_ranker_name")
    assert response.status_code == 400
    assert "Invalid ranker" in response.json()["detail"]
