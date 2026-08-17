import pytest
from search_engine.search.explanation import ResultExplainer


def test_result_explainer_semantic_and_title_match():
    explainer = ResultExplainer()
    exp = explainer.explain(
        query="binary search",
        title="Binary Search Algorithm Overview",
        snippet="Binary search is an O(log n) search algorithm.",
        matched_terms=["binary", "search"],
        score=0.85,
        ranker_name="semantic_hybrid",
        semantic_sim=0.82,
        bm25_score=4.25,
    )

    assert exp.title_match is True
    assert exp.phrase_match is True
    assert exp.semantic_similarity == 0.82
    assert exp.bm25_score == 4.25
    assert "Strong semantic match" in exp.reason
    assert "Title match" in exp.reason


def test_result_explainer_dict_export():
    explainer = ResultExplainer()
    exp = explainer.explain(
        query="dijkstra",
        title="Dijkstra Shortest Path",
        snippet="Dijkstra finds shortest paths in graph.",
        matched_terms=["dijkstra"],
        score=10.5,
        ranker_name="bm25",
        bm25_score=10.5,
    )
    d = exp.to_dict()
    assert d["title_match"] is True
    assert d["bm25_score"] == 10.5
    assert d["semantic_similarity"] is None
