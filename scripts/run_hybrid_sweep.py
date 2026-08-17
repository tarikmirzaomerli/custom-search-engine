import csv
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.metrics import (
    average_precision,
    f1_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)

from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.search.hybrid_ranker import HybridConfig, HybridRanker
from search_engine.storage.document_store import DocumentStore


def run_hybrid_sweep():
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_15"
    reports_dir.mkdir(parents=True, exist_ok=True)

    tuning_path = root_dir / "data" / "phase_15_tuning_queries.json"
    holdout_path = root_dir / "data" / "phase_15_holdout_queries.json"
    full_path = root_dir / "data" / "evaluation_queries.json"

    tuning_queries = EvaluationRunner.load_queries_from_json(tuning_path)
    holdout_queries = EvaluationRunner.load_queries_from_json(holdout_path)
    full_queries = EvaluationRunner.load_queries_from_json(full_path)

    dataset_dir = root_dir / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    doc_store = DocumentStore()
    doc_store.add_batch(documents)
    index = IndexBuilder().build(documents)
    engine = SearchEngine(index=index, doc_store=doc_store)

    # Grid search over hybrid weights
    w_bm25_list = [0.4, 0.5, 0.6]
    w_tfidf_list = [0.1, 0.2, 0.3]
    w_title_list = [0.1, 0.2, 0.3]
    w_phrase_list = [0.1, 0.2]

    sweep_results = []
    best_combo = None
    best_ndcg5 = -1.0

    print(f"[Hybrid Sweep] Testing weight combinations on {len(tuning_queries)} tuning queries...")

    for w_b in w_bm25_list:
        for w_t in w_tfidf_list:
            for w_title in w_title_list:
                for w_p in w_phrase_list:
                    config = HybridConfig(
                        w_bm25=w_b, w_tfidf=w_t, w_title=w_title, w_phrase=w_p, k1=1.5, b=0.0
                    )
                    hybrid_ranker = HybridRanker(config=config)

                    per_query = []
                    t0 = time.perf_counter()
                    for eq in tuning_queries:
                        q_res = engine.search(eq.query, top_k=10, ranker=hybrid_ranker)
                        retrieved_ids = [r.doc_id for r in q_res]
                        relevant_ids = list(eq.relevant_doc_ids)

                        p5_val = precision_at_k(retrieved_ids, relevant_ids, 5)
                        r5_val = recall_at_k(retrieved_ids, relevant_ids, 5)
                        f1_5_val = f1_at_k(retrieved_ids, relevant_ids, 5)
                        rr_val = reciprocal_rank(retrieved_ids, relevant_ids)
                        map_val = average_precision(retrieved_ids, relevant_ids)
                        ndcg5_val = ndcg_at_k(retrieved_ids, eq.judgments, 5)
                        ndcg10_val = ndcg_at_k(retrieved_ids, eq.judgments, 10)

                        per_query.append({
                            "p5": p5_val, "r5": r5_val, "f1_5": f1_5_val,
                            "mrr": rr_val, "map": map_val,
                            "ndcg5": ndcg5_val, "ndcg10": ndcg10_val
                        })
                    t1 = time.perf_counter()

                    num_q = len(tuning_queries)
                    mean_p5 = sum(q["p5"] for q in per_query) / num_q
                    mean_r5 = sum(q["r5"] for q in per_query) / num_q
                    mean_f1_5 = sum(q["f1_5"] for q in per_query) / num_q
                    mean_mrr = sum(q["mrr"] for q in per_query) / num_q
                    mean_map = sum(q["map"] for q in per_query) / num_q
                    mean_ndcg5 = sum(q["ndcg5"] for q in per_query) / num_q
                    mean_ndcg10 = sum(q["ndcg10"] for q in per_query) / num_q
                    avg_lat = ((t1 - t0) * 1000.0) / num_q

                    entry = {
                        "w_bm25": w_b, "w_tfidf": w_t, "w_title": w_title, "w_phrase": w_p,
                        "p5": round(mean_p5, 4), "r5": round(mean_r5, 4), "f1_5": round(mean_f1_5, 4),
                        "mrr": round(mean_mrr, 4), "map": round(mean_map, 4),
                        "ndcg5": round(mean_ndcg5, 4), "ndcg10": round(mean_ndcg10, 4),
                        "avg_latency_ms": round(avg_lat, 3)
                    }
                    sweep_results.append(entry)

                    if mean_ndcg5 > best_ndcg5:
                        best_ndcg5 = mean_ndcg5
                        best_combo = entry

    csv_file = reports_dir / "hybrid_weight_sweep.csv"
    with open(csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(sweep_results[0].keys()))
        writer.writeheader()
        writer.writerows(sweep_results)

    print(f"[Hybrid Sweep] Saved {csv_file}")
    print(f"[Hybrid Sweep] Optimal weights on Tuning set: BM25={best_combo['w_bm25']}, TFIDF={best_combo['w_tfidf']}, Title={best_combo['w_title']}, Phrase={best_combo['w_phrase']} (NDCG@5={best_combo['ndcg5']})")

    # Evaluate best hybrid on Holdout queries and Full queries
    optimal_config = HybridConfig(
        w_bm25=best_combo["w_bm25"],
        w_tfidf=best_combo["w_tfidf"],
        w_title=best_combo["w_title"],
        w_phrase=best_combo["w_phrase"],
        k1=1.5,
        b=0.0
    )
    optimal_hybrid = HybridRanker(config=optimal_config)

    runner = EvaluationRunner()
    
    # Evaluate baseline vs optimal hybrid on Holdout set
    print("\n--- HOLDOUT EVALUATION (8 Queries) ---")
    holdout_report = runner.evaluate_all_rankers(
        engine=engine,
        eval_queries=holdout_queries,
        ranker_names=["baseline", "tfidf", "bm25", "bm25+boost"]
    )
    # Add hybrid to holdout results
    hybrid_holdout_res = runner.evaluate_ranker(engine, holdout_queries, ranker_name="hybrid", k_values=[1, 5, 10])
    # Evaluate hybrid on full queries
    hybrid_full_res = runner.evaluate_ranker(engine, full_queries, ranker_name="hybrid", k_values=[1, 5, 10])

    print(f"Baseline Holdout NDCG@5: {holdout_report.ranker_results['baseline'].mean_ndcg_at_k.get(5, 0.0):.4f}")
    print(f"Hybrid Holdout NDCG@5: {hybrid_holdout_res.mean_ndcg_at_k.get(5, 0.0):.4f}")

    print("\n--- FULL EVALUATION (25 Queries) ---")
    full_report = runner.evaluate_all_rankers(
        engine=engine,
        eval_queries=full_queries,
        ranker_names=["baseline", "tfidf", "bm25", "bm25+boost"]
    )
    # Inject hybrid into full_report.ranker_results
    full_report.ranker_results["hybrid"] = runner.evaluate_ranker(engine, full_queries, ranker_name="hybrid", k_values=[1, 5, 10])

    final_json = reports_dir / "final_results.json"
    runner.export_to_json(full_report, final_json)
    print(f"[Final] Saved final results to: {final_json}")

    return best_combo, full_report


if __name__ == "__main__":
    run_hybrid_sweep()
