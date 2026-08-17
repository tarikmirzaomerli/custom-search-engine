import pytest
from search_engine.query.expansion import QueryExpander
from search_engine.query.understanding import QueryAnalyzer


def test_query_expander_conceptual_match():
    analyzer = QueryAnalyzer()
    expander = QueryExpander()

    analysis = analyzer.analyze("ordered collection search")
    res = expander.expand(analysis)

    assert res.expansion_applied is True
    assert "binary search" in res.expanded_terms
    assert len(res.expanded_terms) <= 2


def test_query_expander_exact_term_no_expansion():
    analyzer = QueryAnalyzer()
    expander = QueryExpander()

    analysis = analyzer.analyze("dijkstra")
    res = expander.expand(analysis)

    assert res.expansion_applied is False
    assert len(res.expanded_terms) == 0


def test_query_expander_weak_query_no_expansion():
    analyzer = QueryAnalyzer()
    expander = QueryExpander()

    analysis = analyzer.analyze("tree")
    res = expander.expand(analysis)

    assert res.expansion_applied is False
    assert len(res.expanded_terms) == 0
