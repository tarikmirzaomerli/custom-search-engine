import pytest
from search_engine.query.understanding import QueryAnalyzer, QueryType


def test_query_analyzer_empty_and_short():
    analyzer = QueryAnalyzer()
    res1 = analyzer.analyze("")
    assert res1.is_weak_query is True
    assert res1.query_type == QueryType.UNKNOWN.value

    res2 = analyzer.analyze("a")
    assert res2.is_weak_query is True
    assert res2.query_type == QueryType.UNKNOWN.value


def test_query_analyzer_broad_query():
    analyzer = QueryAnalyzer()
    res = analyzer.analyze("tree")
    assert res.is_weak_query is True
    assert res.query_type == QueryType.BROAD.value
    assert "very broad" in res.feedback_message.lower()


def test_query_analyzer_exact_term():
    analyzer = QueryAnalyzer()
    res1 = analyzer.analyze("dijkstra")
    assert res1.query_type == QueryType.EXACT_TERM.value
    assert res1.is_weak_query is False

    res2 = analyzer.analyze("quicksort")
    assert res2.query_type == QueryType.EXACT_TERM.value


def test_query_analyzer_question():
    analyzer = QueryAnalyzer()
    res = analyzer.analyze("what is virtual memory")
    assert res.query_type in (QueryType.DEFINITION.value, QueryType.QUESTION.value)
    assert res.is_weak_query is False


def test_query_analyzer_comparison():
    analyzer = QueryAnalyzer()
    res = analyzer.analyze("concurrency vs parallelism")
    assert res.query_type == QueryType.COMPARISON.value


def test_query_analyzer_conceptual():
    analyzer = QueryAnalyzer()
    res = analyzer.analyze("ordered collection search algorithm")
    assert res.query_type == QueryType.CONCEPTUAL.value
    assert "ordered" in res.detected_terms
    assert "collection" in res.detected_terms
