import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.query.understanding import QueryAnalyzer
from search_engine.search.engine import SearchEngine
from search_engine.search.semantic_ranker_v2 import SemanticHybridRankerV2
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def analyze_phase18_failures():
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_18"
    reports_dir.mkdir(parents=True, exist_ok=True)

    print("[Phase 18 Failure Analyzer] Loading queries and corpus...", flush=True)
    eval_path = root_dir / "data" / "evaluation_queries_phase16.json"
    eval_queries = EvaluationRunner.load_queries_from_json(eval_path)

    dataset_dir = root_dir / "data" / "sample_documents"
    documents = DocumentLoader().load_directory(dataset_dir)

    doc_store = DocumentStore()
    doc_store.add_batch(documents)
    index = IndexBuilder().build(documents)

    vector_store = VectorStore(cache_dir=root_dir / "data")
    vector_store.build_or_load(documents)
    semantic_retriever = SemanticRetriever(vector_store=vector_store)

    ranker_v2 = SemanticHybridRankerV2(semantic_retriever=semantic_retriever)
    engine = SearchEngine(
        index=index,
        doc_store=doc_store,
        vector_store=vector_store,
        semantic_retriever=semantic_retriever,
        default_ranker=ranker_v2,
    )

    analyzer = QueryAnalyzer()
    failure_records = []
    category_counts = {
        "semantic_mismatch": 0,
        "lexical_mismatch": 0,
        "title_mismatch": 0,
        "query_ambiguity": 0,
        "comparison_failure": 0,
        "insufficient_corpus_coverage": 0,
        "ranking_weight_issue": 0,
        "unknown": 0,
    }

    for eq in eval_queries:
        if isinstance(eq.relevant_doc_ids, dict):
            relevant_docs = {doc_id: rel for doc_id, rel in eq.relevant_doc_ids.items() if rel > 0}
        else:
            relevant_docs = {doc_id: 1.0 for doc_id in eq.relevant_doc_ids}
        if not relevant_docs:
            continue

        q_analysis = analyzer.analyze(eq.query)
        results = engine.search(eq.query, top_k=10, ranker="semantic_hybrid_v2")

        returned_doc_ids = [r.doc_id for r in results]
        first_rel_rank = None
        for idx, doc_id in enumerate(returned_doc_ids, start=1):
            if doc_id in relevant_docs:
                first_rel_rank = idx
                break

        # A query is considered a failure if relevant document is not at rank 1 or missing from top 5
        if first_rel_rank is None or first_rel_rank > 1:
            top_res = results[0] if results else None
            top_title = top_res.title if top_res else "None"
            top_explanation = top_res.explanation if top_res else {}

            cat = "unknown"
            if q_analysis.query_type == "broad" or q_analysis.is_weak_query:
                cat = "query_ambiguity"
            elif q_analysis.query_type == "comparison":
                cat = "comparison_failure"
            elif top_explanation and top_explanation.get("semantic_similarity", 0.0) > 0.70 and first_rel_rank is None:
                cat = "semantic_mismatch"
            elif top_explanation and top_explanation.get("bm25_score", 0.0) > 5.0 and first_rel_rank is None:
                cat = "lexical_mismatch"
            elif first_rel_rank is not None and first_rel_rank <= 5:
                cat = "ranking_weight_issue"
            elif not results:
                cat = "insufficient_corpus_coverage"

            category_counts[cat] += 1

            failure_records.append({
                "query_id": eq.query_id,
                "query": eq.query,
                "query_type": q_analysis.query_type,
                "expected_relevant_docs": list(relevant_docs.keys()),
                "first_relevant_rank": first_rel_rank,
                "top_returned_doc_id": top_res.doc_id if top_res else None,
                "top_returned_title": top_title,
                "top_returned_score": top_res.score if top_res else 0.0,
                "explanation": top_explanation,
                "failure_category": cat,
            })

    # Save failures.json
    failures_json_path = reports_dir / "failures.json"
    with open(failures_json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "total_queries_analyzed": len(eval_queries),
                "total_failures": len(failure_records),
                "category_counts": category_counts,
                "failures": failure_records,
            },
            f,
            indent=2,
        )

    # Save failure_analysis.md
    markdown_path = reports_dir / "failure_analysis.md"
    md_text = f"""# Phase 18 — Failure Case Analysis Report

## Executive Summary
This report analyzes search ranking failures across the **85 ground-truth evaluation queries** evaluated on the **301 Computer Science document corpus**.

A query is flagged as a ranking failure if the ground-truth relevant document is not returned at **Rank 1** or within the **Top 5** results.

---

## 📊 Failure Category Breakdown

- **Total Evaluation Queries**: {len(eval_queries)}
- **Total Diagnostic Failures**: {len(failure_records)}

| Failure Category | Count | Percentage | Description |
|---|---|---|---|
| **Semantic Mismatch** | {category_counts['semantic_mismatch']} | {category_counts['semantic_mismatch'] / max(len(failure_records), 1) * 100:.1f}% | Dense vector similarity retrieved a conceptually adjacent but irrelevant document. |
| **Lexical Mismatch** | {category_counts['lexical_mismatch']} | {category_counts['lexical_mismatch'] / max(len(failure_records), 1) * 100:.1f}% | High BM25 keyword matches present in irrelevant context. |
| **Title Mismatch** | {category_counts['title_mismatch']} | {category_counts['title_mismatch'] / max(len(failure_records), 1) * 100:.1f}% | Missing title signal for highly relevant target document. |
| **Query Ambiguity** | {category_counts['query_ambiguity']} | {category_counts['query_ambiguity'] / max(len(failure_records), 1) * 100:.1f}% | Single-word or broad queries (e.g., `tree`, `computer`). |
| **Comparison Failure** | {category_counts['comparison_failure']} | {category_counts['comparison_failure'] / max(len(failure_records), 1) * 100:.1f}% | Comparative queries (e.g. `bfs vs dfs`) requiring dual-entity retrieval. |
| **Insufficient Coverage** | {category_counts['insufficient_corpus_coverage']} | {category_counts['insufficient_corpus_coverage'] / max(len(failure_records), 1) * 100:.1f}% | Document corpus lacks a direct matching document. |
| **Ranking Weight Issue** | {category_counts['ranking_weight_issue']} | {category_counts['ranking_weight_issue'] / max(len(failure_records), 1) * 100:.1f}% | Relevant document present in Top 5 but pushed down by score weighting. |
| **Unknown** | {category_counts['unknown']} | {category_counts['unknown'] / max(len(failure_records), 1) * 100:.1f}% | Unclassified ranking variation. |

---

## 🔍 Detailed Representative Failure Cases

"""
    for rec in failure_records[:10]:
        md_text += f"""### Query: `{rec['query']}` (ID: {rec['query_id']})
- **Query Type**: `{rec['query_type']}`
- **Category**: `{rec['failure_category']}`
- **Expected Doc IDs**: `{rec['expected_relevant_docs']}`
- **First Relevant Rank**: `{rec['first_relevant_rank']}`
- **Top Returned Result**: `{rec['top_returned_title']}` (Doc #{rec['top_returned_doc_id']})
- **Top Score**: `{rec['top_returned_score']:.4f}`
- **Match Reason**: `{rec.get('explanation', {}).get('reason', 'N/A')}`

"""

    with open(markdown_path, "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"[Phase 18 Failure Analyzer] Saved JSON report to: {failures_json_path}")
    print(f"[Phase 18 Failure Analyzer] Saved Markdown report to: {markdown_path}")
    return failure_records


if __name__ == "__main__":
    analyze_phase18_failures()
