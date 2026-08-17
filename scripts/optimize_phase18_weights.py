import csv
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.search.semantic_ranker_v2 import (
    DEFAULT_QUERY_PROFILES,
    QueryTypeRankingProfile,
    SemanticHybridConfigV2,
    SemanticHybridRankerV2,
)
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def optimize_phase18_weights():
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_18"
    reports_dir.mkdir(parents=True, exist_ok=True)

    print("[Phase 18 Grid Search] Loading evaluation queries and 301-doc corpus...", flush=True)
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

    runner = EvaluationRunner()

    # Candidate Weight Configurations for Grid Search
    candidate_weights = [
        # (w_bm25, w_tfidf, w_title, w_phrase, w_semantic, w_overlap, enable_query_aware)
        {"w_bm25": 0.25, "w_tfidf": 0.10, "w_title": 0.15, "w_phrase": 0.10, "w_semantic": 0.30, "w_term_overlap": 0.10, "enable_query_aware": True},
        {"w_bm25": 0.20, "w_tfidf": 0.10, "w_title": 0.20, "w_phrase": 0.10, "w_semantic": 0.30, "w_term_overlap": 0.10, "enable_query_aware": True},
        {"w_bm25": 0.30, "w_tfidf": 0.10, "w_title": 0.10, "w_phrase": 0.10, "w_semantic": 0.30, "w_term_overlap": 0.10, "enable_query_aware": True},
        {"w_bm25": 0.15, "w_tfidf": 0.05, "w_title": 0.15, "w_phrase": 0.10, "w_semantic": 0.45, "w_term_overlap": 0.10, "enable_query_aware": True},
        {"w_bm25": 0.25, "w_tfidf": 0.10, "w_title": 0.15, "w_phrase": 0.10, "w_semantic": 0.30, "w_term_overlap": 0.10, "enable_query_aware": False},
        {"w_bm25": 0.20, "w_tfidf": 0.10, "w_title": 0.15, "w_phrase": 0.05, "w_semantic": 0.40, "w_term_overlap": 0.10, "enable_query_aware": True},
        {"w_bm25": 0.10, "w_tfidf": 0.05, "w_title": 0.15, "w_phrase": 0.05, "w_semantic": 0.55, "w_term_overlap": 0.10, "enable_query_aware": True},
    ]

    grid_results = []
    best_candidate = None
    best_ndcg5 = -1.0

    print(f"[Phase 18 Grid Search] Evaluating {len(candidate_weights)} candidate configurations...", flush=True)

    for idx, cw in enumerate(candidate_weights, start=1):
        cfg = SemanticHybridConfigV2(
            w_bm25=cw["w_bm25"],
            w_tfidf=cw["w_tfidf"],
            w_title=cw["w_title"],
            w_phrase=cw["w_phrase"],
            w_semantic=cw["w_semantic"],
            w_term_overlap=cw["w_term_overlap"],
            enable_query_aware_profiles=cw["enable_query_aware"],
        )
        ranker_inst = SemanticHybridRankerV2(semantic_retriever=semantic_retriever, config=cfg)

        engine = SearchEngine(
            index=index,
            doc_store=doc_store,
            vector_store=vector_store,
            semantic_retriever=semantic_retriever,
            default_ranker=ranker_inst,
        )

        metrics = runner.evaluate_ranker(engine, eval_queries, ranker_name="semantic_hybrid_v2")

        p1 = round(metrics.mean_precision_at_k.get(1, 0.0), 4)
        p5 = round(metrics.mean_precision_at_k.get(5, 0.0), 4)
        r5 = round(metrics.mean_recall_at_k.get(5, 0.0), 4)
        f1_5 = round(metrics.mean_f1_at_k.get(5, 0.0), 4)
        mrr = round(metrics.mrr, 4)
        map_score = round(metrics.map_score, 4)
        ndcg5 = round(metrics.mean_ndcg_at_k.get(5, 0.0), 4)
        ndcg10 = round(metrics.mean_ndcg_at_k.get(10, 0.0), 4)
        latency = round(metrics.avg_latency_ms, 3)

        row = {
            "config_id": idx,
            "w_bm25": cw["w_bm25"],
            "w_tfidf": cw["w_tfidf"],
            "w_title": cw["w_title"],
            "w_phrase": cw["w_phrase"],
            "w_semantic": cw["w_semantic"],
            "w_term_overlap": cw["w_term_overlap"],
            "query_aware": cw["enable_query_aware"],
            "p1": p1,
            "p5": p5,
            "r5": r5,
            "f1_5": f1_5,
            "mrr": mrr,
            "map": map_score,
            "ndcg5": ndcg5,
            "ndcg10": ndcg10,
            "latency_ms": latency,
        }
        grid_results.append(row)
        print(f" Candidate #{idx}: NDCG@5={ndcg5:.4f}, MRR={mrr:.4f}, P@1={p1:.4f}, P@5={p5:.4f}, Latency={latency}ms", flush=True)

        if ndcg5 > best_ndcg5:
            best_ndcg5 = ndcg5
            best_candidate = row

    # Write optimization_results.csv
    csv_path = reports_dir / "optimization_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(grid_results[0].keys()))
        writer.writeheader()
        writer.writerows(grid_results)

    # Write best_configuration.json
    json_path = reports_dir / "best_configuration.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(best_candidate, f, indent=2)

    print(f"\n[Phase 18 Grid Search] Best Configuration Saved: {json_path}")
    print(f"[Phase 18 Grid Search] Results Saved: {csv_path}")
    return best_candidate


if __name__ == "__main__":
    optimize_phase18_weights()
