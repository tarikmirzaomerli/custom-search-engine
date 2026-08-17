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
from search_engine.evaluation.report import EvaluationReportFormatter
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.search.semantic_ranker import SemanticHybridConfig, SemanticHybridRanker
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
from search_engine.storage.document_store import DocumentStore


def run_phase16_evaluation():
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_16"
    reports_dir.mkdir(parents=True, exist_ok=True)

    tuning_path = root_dir / "data" / "phase_16_tuning_queries.json"
    holdout_path = root_dir / "data" / "phase_16_holdout_queries.json"
    full_path = root_dir / "data" / "evaluation_queries_phase16.json"

    tuning_queries = EvaluationRunner.load_queries_from_json(tuning_path)
    holdout_queries = EvaluationRunner.load_queries_from_json(holdout_path)
    full_queries = EvaluationRunner.load_queries_from_json(full_path)

    print(f"[Phase 16 Eval] Loading corpus from data/sample_documents...", flush=True)
    dataset_dir = root_dir / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    print(f"[Phase 16 Eval] Total documents loaded: {len(documents)}", flush=True)

    doc_store = DocumentStore()
    doc_store.add_batch(documents)
    index = IndexBuilder().build(documents)

    vector_store = VectorStore(cache_dir=root_dir / "data")
    vector_store.build_or_load(documents)
    semantic_retriever = SemanticRetriever(vector_store=vector_store)

    engine = SearchEngine(
        index=index,
        doc_store=doc_store,
        vector_store=vector_store,
        semantic_retriever=semantic_retriever,
    )

    # 1. Semantic Weight Parameter Sweep on Tuning Queries (59 queries)
    w_sem_candidates = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    best_w_sem = 0.3
    best_tuning_ndcg5 = -1.0
    sweep_data = []

    print(f"[Phase 16 Sweep] Running semantic weight sweep on {len(tuning_queries)} tuning queries...", flush=True)
    for w_s in w_sem_candidates:
        w_bm25 = (1.0 - w_s) * 0.5
        w_tfidf = (1.0 - w_s) * 0.2
        w_title = (1.0 - w_s) * 0.15
        w_phrase = (1.0 - w_s) * 0.15

        cfg = SemanticHybridConfig(
            w_bm25=w_bm25,
            w_tfidf=w_tfidf,
            w_title=w_title,
            w_phrase=w_phrase,
            w_semantic=w_s,
            k1=1.5,
            b=0.0,
        )
        ranker = SemanticHybridRanker(semantic_retriever=semantic_retriever, config=cfg)

        per_q = []
        t0 = time.perf_counter()
        for eq in tuning_queries:
            q_res = engine.search(eq.query, top_k=10, ranker=ranker)
            ret_ids = [r.doc_id for r in q_res]
            rel_ids = list(eq.relevant_doc_ids)

            p5 = precision_at_k(ret_ids, rel_ids, 5)
            r5 = recall_at_k(ret_ids, rel_ids, 5)
            f1_5 = f1_at_k(ret_ids, rel_ids, 5)
            rr = reciprocal_rank(ret_ids, rel_ids)
            ap = average_precision(ret_ids, rel_ids)
            n5 = ndcg_at_k(ret_ids, eq.judgments, 5)
            n10 = ndcg_at_k(ret_ids, eq.judgments, 10)

            per_q.append({"p5": p5, "r5": r5, "f1_5": f1_5, "rr": rr, "ap": ap, "n5": n5, "n10": n10})
        t1 = time.perf_counter()

        n_q = len(tuning_queries)
        mean_p5 = sum(q["p5"] for q in per_q) / n_q
        mean_r5 = sum(q["r5"] for q in per_q) / n_q
        mean_f1_5 = sum(q["f1_5"] for q in per_q) / n_q
        mean_mrr = sum(q["rr"] for q in per_q) / n_q
        mean_map = sum(q["ap"] for q in per_q) / n_q
        mean_n5 = sum(q["n5"] for q in per_q) / n_q
        mean_n10 = sum(q["n10"] for q in per_q) / n_q
        lat_ms = ((t1 - t0) * 1000.0) / n_q

        row = {
            "w_semantic": w_s,
            "p5": round(mean_p5, 4),
            "r5": round(mean_r5, 4),
            "f1_5": round(mean_f1_5, 4),
            "mrr": round(mean_mrr, 4),
            "map": round(mean_map, 4),
            "ndcg5": round(mean_n5, 4),
            "ndcg10": round(mean_n10, 4),
            "avg_lat_ms": round(lat_ms, 3),
        }
        sweep_data.append(row)

        if mean_n5 > best_tuning_ndcg5:
            best_tuning_ndcg5 = mean_n5
            best_w_sem = w_s

    # Save sweep CSV
    csv_sweep = reports_dir / "semantic_weight_sweep.csv"
    with open(csv_sweep, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(sweep_data[0].keys()))
        writer.writeheader()
        writer.writerows(sweep_data)

    print(f"[Phase 16 Sweep] Saved {csv_sweep}", flush=True)
    print(f"[Phase 16 Sweep] Optimal w_semantic on Tuning set: {best_w_sem} (NDCG@5={best_tuning_ndcg5:.4f})", flush=True)

    # 2. Evaluate All 7 Rankers on Full Query Set (85 queries)
    runner = EvaluationRunner()
    ranker_names = ["baseline", "tfidf", "bm25", "bm25+boost", "hybrid", "semantic", "semantic_hybrid"]

    full_report = runner.evaluate_all_rankers(
        engine=engine, eval_queries=full_queries, ranker_names=ranker_names
    )

    print("\n=========================================================================================", flush=True)
    print("                      PHASE 16 FULL BENCHMARK RESULTS (85 QUERIES)                      ", flush=True)
    print("=========================================================================================", flush=True)
    print(EvaluationReportFormatter.format_summary_table(full_report), flush=True)
    print(flush=True)
    print(EvaluationReportFormatter.format_latency_table(full_report), flush=True)

    # Save JSON and CSV full results
    final_json = reports_dir / "final_results.json"
    runner.export_to_json(full_report, final_json)

    final_csv = reports_dir / "benchmark_results.csv"
    runner.export_to_csv(full_report, final_csv)

    print(f"\n[Phase 16 Eval] Saved full benchmark JSON to: {final_json}", flush=True)
    print(f"[Phase 16 Eval] Saved full benchmark CSV to: {final_csv}", flush=True)

    # 3. Evaluate on Holdout Set (26 queries)
    holdout_report = runner.evaluate_all_rankers(
        engine=engine, eval_queries=holdout_queries, ranker_names=ranker_names
    )
    holdout_json = reports_dir / "holdout_results.json"
    runner.export_to_json(holdout_report, holdout_json)
    print(f"[Phase 16 Eval] Saved holdout benchmark JSON to: {holdout_json}", flush=True)

    return full_report, holdout_report


if __name__ == "__main__":
    run_phase16_evaluation()
