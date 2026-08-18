import csv
import json
import math
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Set, Tuple

import numpy as np

root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir / "src"))
sys.path.insert(0, str(root_dir / "scripts"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.metrics import (
    average_precision,
    f1_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from search_engine.evaluation.models import EvaluationQuery, RankerEvaluationResult
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.query.normalizer import QueryNormalizer
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.engine import SearchEngine
from search_engine.search.ranking import RankerFactory
from search_engine.search.signals import RankingSignalExtractor
from search_engine.storage.document_store import DocumentStore


def calculate_percentiles(latencies_ms: List[float]) -> Dict[str, float]:
    """Calculates Mean, P50, P95, and P99 latency percentiles."""
    if not latencies_ms:
        return {"mean": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0}
    arr = np.array(latencies_ms)
    return {
        "mean": round(float(np.mean(arr)), 3),
        "p50": round(float(np.percentile(arr, 50)), 3),
        "p95": round(float(np.percentile(arr, 95)), 3),
        "p99": round(float(np.percentile(arr, 99)), 3),
    }


def audit_baselines(
    engine: SearchEngine,
    eval_queries: List[EvaluationQuery],
    ranker_names: List[str],
) -> Tuple[Dict[str, Any], Dict[str, Dict[str, float]], Dict[str, Dict[str, float]]]:
    """Runs a complete baseline audit across all existing rankers."""
    runner = EvaluationRunner()
    quality_results: Dict[str, Any] = {}
    cold_latencies: Dict[str, Dict[str, float]] = {}
    warm_latencies: Dict[str, Dict[str, float]] = {}

    for r_name in ranker_names:
        # Cold Latency Benchmark
        cold_lats = []
        for q_item in eval_queries:
            t0 = time.perf_counter()
            engine.search(q_item.query, ranker=r_name, top_k=10, use_cache=False)
            t1 = time.perf_counter()
            cold_lats.append((t1 - t0) * 1000.0)
        cold_latencies[r_name] = calculate_percentiles(cold_lats)

        # Warm Latency Benchmark
        warm_lats = []
        for q_item in eval_queries:
            t0 = time.perf_counter()
            engine.search(q_item.query, ranker=r_name, top_k=10, use_cache=True)
            t1 = time.perf_counter()
            warm_lats.append((t1 - t0) * 1000.0)
        warm_latencies[r_name] = calculate_percentiles(warm_lats)

        # Quality Evaluation
        eval_res = runner.evaluate_ranker(engine, eval_queries, ranker_name=r_name)
        quality_results[r_name] = {
            "metrics": {
                "precision@1": eval_res.mean_precision_at_k.get(1, 0.0),
                "precision@5": eval_res.mean_precision_at_k.get(5, 0.0),
                "recall@5": eval_res.mean_recall_at_k.get(5, 0.0),
                "f1@5": eval_res.mean_f1_at_k.get(5, 0.0),
                "mrr": eval_res.mrr,
                "map": eval_res.map_score,
                "ndcg@5": eval_res.mean_ndcg_at_k.get(5, 0.0),
                "ndcg@10": eval_res.mean_ndcg_at_k.get(10, 0.0),
            },
            "per_query_results": eval_res.per_query_results,
        }

    return quality_results, cold_latencies, warm_latencies


if __name__ == "__main__":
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
    print(f"[Phase 21 Audit] Loaded {len(documents)} documents and {len(queries)} queries.")

    rankers = [
        "baseline",
        "tfidf",
        "bm25",
        "bm25+boost",
        "hybrid",
        "semantic",
        "semantic_hybrid",
        "semantic_hybrid_v2",
        "adaptive_semantic_hybrid",
        "phase20_ranker",
    ]

    quality_results, cold_lat, warm_lat = audit_baselines(engine, queries, rankers)

    # Save baseline_results.csv
    baseline_csv_path = reports_dir / "baseline_results.csv"
    with open(baseline_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Ranker", "P@1", "P@5", "Recall@5", "MRR", "MAP", "NDCG@5", "NDCG@10", "Cold Mean (ms)", "Cold P95 (ms)", "Warm Mean (ms)"])
        for r_name in rankers:
            m = quality_results[r_name]["metrics"]
            c = cold_lat[r_name]
            w = warm_lat[r_name]
            writer.writerow([
                r_name,
                f"{m['precision@1']:.4f}",
                f"{m['precision@5']:.4f}",
                f"{m['recall@5']:.4f}",
                f"{m['mrr']:.4f}",
                f"{m['map']:.4f}",
                f"{m['ndcg@5']:.4f}",
                f"{m['ndcg@10']:.4f}",
                f"{c['mean']:.2f}",
                f"{c['p95']:.2f}",
                f"{w['mean']:.2f}",
            ])

    print(f"[Phase 21 Audit] Saved baseline audit to {baseline_csv_path}")
