import csv
import json
from pathlib import Path
import random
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
from search_engine.search.field_boost import FieldBoostConfig, FieldBooster
from search_engine.search.ranking import BM25Ranker
from search_engine.storage.document_store import DocumentStore


def create_deterministic_split():
    root_dir = Path(__file__).parent.parent
    eval_json_path = root_dir / "data" / "evaluation_queries.json"
    
    with open(eval_json_path, "r", encoding="utf-8") as f:
        all_queries = json.load(f)

    # Set seed for reproducible split (70% tuning = 17 queries, 30% holdout = 8 queries)
    rng = random.Random(42)
    shuffled = list(all_queries)
    rng.shuffle(shuffled)

    tuning = shuffled[:17]
    holdout = shuffled[17:]

    tuning_path = root_dir / "data" / "phase_15_tuning_queries.json"
    holdout_path = root_dir / "data" / "phase_15_holdout_queries.json"

    with open(tuning_path, "w", encoding="utf-8") as f:
        json.dump(tuning, f, indent=2)

    with open(holdout_path, "w", encoding="utf-8") as f:
        json.dump(holdout, f, indent=2)

    print(f"[Split] Created deterministic tuning queries ({len(tuning)}) -> {tuning_path.name}")
    print(f"[Split] Created deterministic holdout queries ({len(holdout)}) -> {holdout_path.name}")

    return EvaluationRunner.load_queries_from_json(tuning_path), EvaluationRunner.load_queries_from_json(holdout_path)


def run_bm25_parameter_sweep(engine, tuning_queries):
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_15"
    reports_dir.mkdir(parents=True, exist_ok=True)

    k1_values = [0.8, 1.0, 1.2, 1.5, 1.8, 2.0]
    b_values = [0.0, 0.25, 0.5, 0.75, 1.0]

    sweep_results = []
    best_combo = None
    best_ndcg5 = -1.0

    print(f"[BM25 Sweep] Testing {len(k1_values) * len(b_values)} combinations on {len(tuning_queries)} tuning queries...")

    for k1 in k1_values:
        for b in b_values:
            custom_ranker = BM25Ranker(k1=k1, b=b)
            
            per_query = []
            t0 = time.perf_counter()
            for eq in tuning_queries:
                q_res = engine.search(eq.query, top_k=10, ranker=custom_ranker)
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
                "k1": k1, "b": b,
                "p5": round(mean_p5, 4), "r5": round(mean_r5, 4), "f1_5": round(mean_f1_5, 4),
                "mrr": round(mean_mrr, 4), "map": round(mean_map, 4),
                "ndcg5": round(mean_ndcg5, 4), "ndcg10": round(mean_ndcg10, 4),
                "avg_latency_ms": round(avg_lat, 3)
            }
            sweep_results.append(entry)

            if mean_ndcg5 > best_ndcg5:
                best_ndcg5 = mean_ndcg5
                best_combo = entry

    # Save to CSV and JSON
    csv_file = reports_dir / "bm25_parameter_sweep.csv"
    json_file = reports_dir / "bm25_parameter_sweep.json"

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(sweep_results, f, indent=2)

    with open(csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(sweep_results[0].keys()))
        writer.writeheader()
        writer.writerows(sweep_results)

    print(f"[BM25 Sweep] Saved {csv_file}")
    print(f"[BM25 Sweep] Saved {json_file}")
    print(f"[BM25 Sweep] Best combination on Tuning set: k1={best_combo['k1']}, b={best_combo['b']} (NDCG@5={best_combo['ndcg5']})")

    return best_combo


def run_metadata_boost_sweep(engine, tuning_queries):
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_15"
    reports_dir.mkdir(parents=True, exist_ok=True)

    title_boosts = [1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0]
    category_boosts = [1.0, 1.1, 1.25, 1.5, 1.75, 2.0]

    sweep_results = []
    best_combo = None
    best_ndcg5 = -1.0
    worst_combo = None
    worst_ndcg5 = 999.0

    print(f"[Metadata Boost Sweep] Testing {len(title_boosts) * len(category_boosts)} combinations on {len(tuning_queries)} tuning queries...")

    for tb in title_boosts:
        for cb in category_boosts:
            booster = FieldBooster(config=FieldBoostConfig(title_boost=tb, category_boost=cb))
            
            per_query = []
            t0 = time.perf_counter()
            for eq in tuning_queries:
                q_res = engine.search(eq.query, top_k=10, ranker="bm25", enable_field_boosting=True, field_booster=booster)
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
                "title_boost": tb, "category_boost": cb,
                "p5": round(mean_p5, 4), "r5": round(mean_r5, 4), "f1_5": round(mean_f1_5, 4),
                "mrr": round(mean_mrr, 4), "map": round(mean_map, 4),
                "ndcg5": round(mean_ndcg5, 4), "ndcg10": round(mean_ndcg10, 4),
                "avg_latency_ms": round(avg_lat, 3)
            }
            sweep_results.append(entry)

            if mean_ndcg5 > best_ndcg5:
                best_ndcg5 = mean_ndcg5
                best_combo = entry

            if mean_ndcg5 < worst_ndcg5:
                worst_ndcg5 = mean_ndcg5
                worst_combo = entry

    csv_file = reports_dir / "metadata_boost_sweep.csv"
    with open(csv_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(sweep_results[0].keys()))
        writer.writeheader()
        writer.writerows(sweep_results)

    print(f"[Metadata Boost Sweep] Saved {csv_file}")
    print(f"[Metadata Boost Sweep] Best: Title={best_combo['title_boost']}, Category={best_combo['category_boost']} (NDCG@5={best_combo['ndcg5']})")
    print(f"[Metadata Boost Sweep] Worst: Title={worst_combo['title_boost']}, Category={worst_combo['category_boost']} (NDCG@5={worst_combo['ndcg5']})")

    return best_combo


def main():
    tuning_queries, holdout_queries = create_deterministic_split()

    root_dir = Path(__file__).parent.parent
    dataset_dir = root_dir / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    index = builder.build(documents)

    engine = SearchEngine(index=index, doc_store=doc_store)

    run_bm25_parameter_sweep(engine, tuning_queries)
    run_metadata_boost_sweep(engine, tuning_queries)


if __name__ == "__main__":
    main()
