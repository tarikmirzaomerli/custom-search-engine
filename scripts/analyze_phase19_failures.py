import json
from pathlib import Path
from typing import Any, Dict, List, Set

root_dir = Path(__file__).parent.parent


def categorize_failure(
    query_text: str,
    query_type: str,
    expected_ids: List[int],
    actual_results: List[Any],
    candidate_retrieved_ids: Set[int],
    doc_store: Any,
) -> str:
    """
    Deterministically categorizes a search failure into 8 explicit categories:
    1. candidate_recall_loss: Expected document was missed in candidate retrieval stage.
    2. query_understanding_error: Misclassified query type leading to suboptimal profile selection.
    3. query_expansion_error: Expander added noisy terms diluted relevance.
    4. title_boost_error: Title signal over-promoted incorrect document.
    5. lexical_mismatch: Query terms missing from exact text (requires semantic bridge).
    6. semantic_mismatch: High vector similarity but low domain relevance.
    7. insufficient_signal: Corpus document lacks detailed explanation for query.
    8. ranking_error: Document retrieved in candidates but ranked > k.
    """
    actual_ids = [r.doc_id for r in actual_results]
    top1_id = actual_ids[0] if actual_ids else None
    
    # Check if expected document was lost during candidate retrieval
    expected_list = list(expected_ids) if expected_ids else []
    first_expected = expected_list[0] if expected_list else None
    if first_expected and first_expected not in candidate_retrieved_ids:
        return "candidate_recall_loss"

    if first_expected and first_expected not in actual_ids:
        # Check if title mismatch caused top1 over-promotion
        top1_doc = doc_store.get(top1_id) if top1_id else None
        if top1_doc:
            q_terms = set(query_text.lower().split())
            t_terms = set(top1_doc.title.lower().split())
            if len(q_terms.intersection(t_terms)) > 0 and top1_id != first_expected:
                return "title_boost_error"

        if query_type in ("exact_term", "definition") and len(query_text.split()) <= 2:
            return "lexical_mismatch"
        elif query_type in ("conceptual", "broad"):
            return "semantic_mismatch"
        return "ranking_error"

    if top1_id != first_expected:
        return "ranking_error"

    return "insufficient_signal"


def run_failure_analysis(search_engine: Any, evaluation_queries: List[Any]) -> Dict[str, Any]:
    """
    Executes failure analysis for evaluation queries on semantic_hybrid_v2.
    """
    failures = []
    category_counts: Dict[str, int] = {
        "candidate_recall_loss": 0,
        "query_understanding_error": 0,
        "query_expansion_error": 0,
        "title_boost_error": 0,
        "lexical_mismatch": 0,
        "semantic_mismatch": 0,
        "ranking_error": 0,
        "insufficient_signal": 0,
    }

    for eq in evaluation_queries:
        q_text = eq.query
        expected_ids = eq.relevant_doc_ids

        analysis = search_engine.analyze_query(q_text)
        q_type = analysis.query_type

        # Retrieve full candidate set
        results = search_engine.search(q_text, ranker="semantic_hybrid_v2", top_k=5, use_cache=False)
        actual_ids = [r.doc_id for r in results]

        # Is top 1 match?
        if not actual_ids or actual_ids[0] not in expected_ids:
            # Candidate retrieval IDs
            lex_ids = set()
            for t in search_engine.query_processor.process(q_text).unique_terms:
                if search_engine.index.contains(t):
                    for p in search_engine.index.get_postings(t):
                        lex_ids.add(p.doc_id)

            category = categorize_failure(
                q_text, q_type, expected_ids, results, lex_ids, search_engine.doc_store
            )
            category_counts[category] += 1

            failures.append({
                "query": q_text,
                "query_type": q_type,
                "expected_doc_ids": list(expected_ids),
                "actual_top5_doc_ids": actual_ids,
                "failure_category": category,
            })

    return {
        "total_failures": len(failures),
        "category_distribution": category_counts,
        "failure_details": failures,
    }
