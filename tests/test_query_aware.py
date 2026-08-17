import pytest
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.semantic_ranker_v2 import (
    DEFAULT_QUERY_PROFILES,
    QueryTypeRankingProfile,
    SemanticHybridRankerV2,
)


def test_query_analyzer_intent_classification():
    analyzer = QueryAnalyzer()

    a_exact = analyzer.analyze("dijkstra")
    assert a_exact.query_type == QueryType.EXACT_TERM.value

    a_conceptual = analyzer.analyze("ordered collection search")
    assert a_conceptual.query_type == QueryType.CONCEPTUAL.value

    a_question = analyzer.analyze("how does binary search work")
    assert a_question.query_type == QueryType.QUESTION.value

    a_comp = analyzer.analyze("bfs vs dfs")
    assert a_comp.query_type == QueryType.COMPARISON.value

    a_def = analyzer.analyze("virtual memory definition")
    assert a_def.query_type == QueryType.DEFINITION.value

    a_broad = analyzer.analyze("tree")
    assert a_broad.query_type == QueryType.BROAD.value
    assert a_broad.is_weak_query is True


def test_query_aware_profiles_weights_normalized():
    for q_type, profile in DEFAULT_QUERY_PROFILES.items():
        total = (
            profile.w_bm25
            + profile.w_tfidf
            + profile.w_title
            + profile.w_phrase
            + profile.w_semantic
            + profile.w_term_overlap
        )
        assert pytest.approx(total, 0.001) == 1.0
