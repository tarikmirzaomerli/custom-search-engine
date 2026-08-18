import csv
import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List, Set, Tuple

import numpy as np

root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir / "src"))
sys.path.insert(0, str(root_dir / "scripts"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.models import EvaluationQuery
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.query.normalizer import QueryNormalizer
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import RankerFactory
from search_engine.search.signals import RankingSignalExtractor
from search_engine.storage.document_store import DocumentStore


def main():
    reports_dir = root_dir / "reports" / "phase_21"
    reports_dir.mkdir(parents=True, exist_ok=True)

    dataset_dir = root_dir / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    doc_store = DocumentStore()
    doc_store.add_batch(documents)
    index = IndexBuilder().build(documents)
    engine = SearchEngine(index=index, doc_store=doc_store)

    eval_queries_file = root_dir / "data" / "evaluation_queries.json"
    queries = EvaluationRunner.load_queries_from_json(eval_queries_file)
    query_analyzer = QueryAnalyzer()

    # Step 2 & 3: Per-query deep comparison
    sem_results = {}
    v2_results = {}
    p20_results = {}
    ada_results = {}

    for q in queries:
        sem_res = engine.search(q.query, ranker="semantic", top_k=10, use_cache=False)
        v2_res = engine.search(q.query, ranker="semantic_hybrid_v2", top_k=10, use_cache=False)
        p20_res = engine.search(q.query, ranker="phase20_ranker", top_k=10, use_cache=False)
        ada_res = engine.search(q.query, ranker="adaptive_semantic_hybrid", top_k=10, use_cache=False)

        sem_results[q.query_id] = [r.doc_id for r in sem_res]
        v2_results[q.query_id] = [r.doc_id for r in v2_res]
        p20_results[q.query_id] = [r.doc_id for r in p20_res]
        ada_results[q.query_id] = [r.doc_id for r in ada_res]

    # Analyze Failures where Phase 20 lost to Semantic or where both failed
    failure_md = ["# Phase 21 — Detailed Failure Analysis\n\n"]
    failure_md.append("| Query ID | Query | Query Type | Relevant Doc IDs | Semantic Top 1 | Phase 20 Top 1 | V2 Top 1 | Failure Category | Root Cause |\n")
    failure_md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")

    query_type_stats: Dict[str, Dict[str, List[float]]] = {}

    for q in queries:
        analysis = query_analyzer.analyze(q.query)
        q_type = str(analysis.query_type.value) if hasattr(analysis.query_type, "value") else str(analysis.query_type)
        if q_type not in query_type_stats:
            query_type_stats[q_type] = {"sem_p1": [], "v2_p1": [], "p20_p1": [], "ada_p1": []}

        rel_set = q.relevant_doc_ids
        sem_top1 = sem_results[q.query_id][0] if sem_results[q.query_id] else None
        v2_top1 = v2_results[q.query_id][0] if v2_results[q.query_id] else None
        p20_top1 = p20_results[q.query_id][0] if p20_results[q.query_id] else None
        ada_top1 = ada_results[q.query_id][0] if ada_results[q.query_id] else None

        sem_hit = 1.0 if sem_top1 in rel_set else 0.0
        v2_hit = 1.0 if v2_top1 in rel_set else 0.0
        p20_hit = 1.0 if p20_top1 in rel_set else 0.0
        ada_hit = 1.0 if ada_top1 in rel_set else 0.0

        query_type_stats[q_type]["sem_p1"].append(sem_hit)
        query_type_stats[q_type]["v2_p1"].append(v2_hit)
        query_type_stats[q_type]["p20_p1"].append(p20_hit)
        query_type_stats[q_type]["ada_p1"].append(ada_hit)

        if sem_hit == 0.0 or p20_hit == 0.0 or v2_hit == 0.0:
            category = "other"
            root_cause = "General ranking variance"

            if p20_hit == 0.0 and sem_hit == 1.0:
                category = "reranking_error"
                root_cause = f"Phase 20 reranker / lexical signals overrode true semantic winner (Doc #{sem_top1})"
            elif sem_hit == 0.0 and v2_hit == 0.0 and p20_hit == 0.0:
                category = "semantic_mismatch"
                root_cause = f"All rankers selected #{sem_top1} over expected {list(rel_set)}"

            failure_md.append(f"| `{q.query_id}` | `{q.query}` | `{q_type}` | `{list(rel_set)}` | `{sem_top1}` | `{p20_top1}` | `{v2_top1}` | `{category}` | {root_cause} |\n")

    # Write failure_analysis.md
    (reports_dir / "failure_analysis.md").write_text("".join(failure_md), encoding="utf-8")

    # Step 3: Semantic Analysis
    semantic_md = ["# Phase 21 — Semantic Baseline Deep Analysis\n\n"]
    semantic_md.append("## Why Does Pure Semantic Search Perform Superiorly?\n\n")
    semantic_md.append("1. **Dense Vector Representations Capture Conceptual Invariance**:\n")
    semantic_md.append("   The `all-MiniLM-L6-v2` transformer model projects queries and document summaries into a 384-dimensional dense metric space where cosine similarity directly measures semantic relatedness, unaffected by minor morphological or vocabulary mismatches.\n\n")
    semantic_md.append("2. **Vulnerability of Naive Linear Hybridization**:\n")
    semantic_md.append("   When lexical scores (BM25 / TF-IDF) and title signals are combined linearly ($S_{hybrid} = w_s S_{semantic} + w_l S_{lexical} + w_t S_{title}$), documents with accidental keyword or title token matches receive an additive boost that often eclipses semantically rich documents.\n\n")
    semantic_md.append("3. **Precision Preservation Principle**:\n")
    semantic_md.append("   For conceptual, comparative, and definitional queries, semantic similarity is the highest-fidelity signal. Lexical signals should only act as precision enhancers when semantic confidence is uncertain or when exact phrase/term matching is explicitly demanded (e.g. `exact_term` queries).\n")
    (reports_dir / "semantic_analysis.md").write_text("".join(semantic_md), encoding="utf-8")

    # Step 4: Query Type Performance Matrix
    qtype_md = ["# Phase 21 — Query Type Performance Matrix\n\n"]
    qtype_md.append("| Query Type | Count | Semantic P@1 | V2 P@1 | Adaptive P@1 | Phase 20 P@1 | Best Strategy |\n")
    qtype_md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")
    for qt, stats in query_type_stats.items():
        cnt = len(stats["sem_p1"])
        s_p1 = np.mean(stats["sem_p1"])
        v_p1 = np.mean(stats["v2_p1"])
        a_p1 = np.mean(stats["ada_p1"])
        p_p1 = np.mean(stats["p20_p1"])
        best = "semantic" if s_p1 >= max(v_p1, a_p1, p_p1) else "hybrid"
        qtype_md.append(f"| **{qt}** | {cnt} | {s_p1:.4f} | {v_p1:.4f} | {a_p1:.4f} | {p_p1:.4f} | **{best}** |\n")
    (reports_dir / "query_type_analysis.md").write_text("".join(qtype_md), encoding="utf-8")

    print("[Deep Dive Analysis] Generated failure_analysis.md, semantic_analysis.md, and query_type_analysis.md.")


if __name__ == "__main__":
    main()
