import csv
import itertools
import json
import math
from pathlib import Path
import random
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
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from search_engine.evaluation.models import EvaluationQuery, RankerEvaluationResult
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.pipeline.normalizer import turkish_lowercase
from search_engine.query.normalizer import QueryNormalizer
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.engine import SearchEngine
from search_engine.search.quality_adaptive_ranker import (
    DEFAULT_QUALITY_PROFILES,
    QualityAdaptiveRanker,
    QualityQueryProfile,
    QualityRankerConfig,
)
from search_engine.search.ranking import BM25Ranker, RankerFactory, TFIDFRanker
from search_engine.search.signals import RankingSignalExtractor
from search_engine.storage.document_store import DocumentStore


def calculate_percentiles(latencies_ms: List[float]) -> Dict[str, float]:
    if not latencies_ms:
        return {"mean": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0}
    arr = np.array(latencies_ms)
    return {
        "mean": round(float(np.mean(arr)), 3),
        "p50": round(float(np.percentile(arr, 50)), 3),
        "p95": round(float(np.percentile(arr, 95)), 3),
        "p99": round(float(np.percentile(arr, 99)), 3),
    }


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
    runner = EvaluationRunner()

    print(f"[Phase 21] Fast Optimization: {len(documents)} docs, {len(queries)} queries.")

    # Stratified Train/Holdout split (70% train, 30% holdout)
    query_analyzer = QueryAnalyzer()
    by_type: Dict[str, List[EvaluationQuery]] = {}
    for q in queries:
        analysis = query_analyzer.analyze(q.query)
        qt = str(analysis.query_type.value) if hasattr(analysis.query_type, "value") else str(analysis.query_type)
        by_type.setdefault(qt, []).append(q)

    train_queries: List[EvaluationQuery] = []
    holdout_queries: List[EvaluationQuery] = []

    rng = random.Random(42)
    for qt, q_list in sorted(by_type.items()):
        shuffled = list(q_list)
        rng.shuffle(shuffled)
        n_train = max(1, int(len(shuffled) * 0.70))
        train_queries.extend(shuffled[:n_train])
        holdout_queries.extend(shuffled[n_train:])

    print(f"[Phase 21] Train Queries: {len(train_queries)}, Holdout Queries: {len(holdout_queries)}")

    # Pre-extract all query signals upfront so grid search runs in-memory in ~1 second!
    bm25_ranker = BM25Ranker()
    tfidf_ranker = TFIDFRanker()
    all_doc_ids = [d.doc_id for d in documents]
    doc_map = {d.doc_id: d for d in documents}

    train_cache = {}
    for q in train_queries:
        analysis = query_analyzer.analyze(q.query)
        qt = str(analysis.query_type.value) if hasattr(analysis.query_type, "value") else str(analysis.query_type)
        sem_sims = engine.semantic_retriever.compute_similarity_all(q.query)
        
        q_terms = QueryNormalizer.normalize(q.query).split()
        n_qterms = max(1, len(q_terms))

        q_cand_signals = {}
        for did in all_doc_ids:
            doc = doc_map[did]
            m_terms = [t for t in q_terms if index.contains(t) and index.get_postings(t).contains(did)]
            bm25_s = bm25_ranker.score_document(did, m_terms, index)
            tfidf_s = tfidf_ranker.score_document(did, m_terms, index)
            t_sig = RankingSignalExtractor.extract_title_signal(doc, q.query, m_terms)
            p_sig = RankingSignalExtractor.extract_phrase_signal(doc, q.query, index, did)
            ov_sig = min(1.0, len(m_terms) / float(n_qterms))
            s_sem = sem_sims.get(did, 0.0)

            q_cand_signals[did] = {
                "sem": s_sem,
                "bm25": bm25_s,
                "tfidf": tfidf_s,
                "title": t_sig,
                "phrase": p_sig,
                "overlap": ov_sig,
            }

        # Min-max normalize lexical signals
        b_vals = [s["bm25"] for s in q_cand_signals.values()]
        b_min, b_max = min(b_vals), max(b_vals)
        b_rng = b_max - b_min if (b_max - b_min) > 1e-9 else 1.0

        t_vals = [s["tfidf"] for s in q_cand_signals.values()]
        t_min, t_max = min(t_vals), max(t_vals)
        t_rng = t_max - t_min if (t_max - t_min) > 1e-9 else 1.0

        for did, s in q_cand_signals.items():
            s["norm_bm25"] = (s["bm25"] - b_min) / b_rng if b_max > 0 else 0.0
            s["norm_tfidf"] = (s["tfidf"] - t_min) / t_rng if t_max > 0 else 0.0

        train_cache[q.query_id] = {
            "query": q,
            "query_type": qt,
            "signals": q_cand_signals,
            "rel_set": q.relevant_doc_ids,
            "graded_judgments": q.judgments,
        }

    print("[Phase 21] Precomputed signals for training queries. Running in-memory grid search...")

    grid_w_sem = [0.70, 0.80, 0.85, 0.90, 0.95]
    grid_w_bm25 = [0.00, 0.02, 0.04, 0.06]
    grid_w_title = [0.00, 0.02, 0.04, 0.06]
    grid_w_phrase = [0.00, 0.02, 0.04]
    grid_exact_title = [0.00, 0.02, 0.04, 0.06]
    grid_rerank_k = [15, 20]

    optimization_rows = []
    best_train_obj = -1.0
    best_config_params = {}

    for w_sem, w_bm25, w_title, w_phrase, ex_title, r_k in itertools.product(
        grid_w_sem, grid_w_bm25, grid_w_title, grid_w_phrase, grid_exact_title, grid_rerank_k
    ):
        rem = max(0.0, 1.0 - (w_sem + w_bm25 + w_title + w_phrase))
        w_tfidf = rem / 2.0
        w_overlap = rem / 2.0

        p1_list = []
        mrr_list = []
        ndcg5_list = []
        ndcg10_list = []
        map_list = []

        for q_data in train_cache.values():
            cand_scores = {}
            for did, sig in q_data["signals"].items():
                s_val = (
                    w_sem * sig["sem"]
                    + w_bm25 * sig["norm_bm25"]
                    + w_tfidf * sig["norm_tfidf"]
                    + w_title * sig["title"]
                    + w_phrase * sig["phrase"]
                    + w_overlap * sig["overlap"]
                )
                cand_scores[did] = s_val

            sorted_cand = sorted(all_doc_ids, key=lambda d: (-cand_scores[d], d))
            top_k_ids = sorted_cand[:r_k]
            final_scores = dict(cand_scores)

            for did in top_k_ids:
                t_sig = q_data["signals"][did]["title"]
                p_sig = q_data["signals"][did]["phrase"]
                bonus = 0.0
                if t_sig == 1.0:
                    bonus += ex_title
                elif t_sig >= 0.85:
                    bonus += ex_title / 2.0
                if p_sig == 1.0:
                    bonus += ex_title / 3.0
                final_scores[did] = final_scores[did] + bonus

            ranked_retrieved = sorted(all_doc_ids, key=lambda d: (-final_scores[d], d))[:10]

            rel_set = q_data["rel_set"]
            judgments = q_data["graded_judgments"]

            p1 = precision_at_k(ranked_retrieved, rel_set, k=1)
            rr = reciprocal_rank(ranked_retrieved, rel_set)
            nd5 = ndcg_at_k(ranked_retrieved, judgments, k=5)
            nd10 = ndcg_at_k(ranked_retrieved, judgments, k=10)
            ap = average_precision(ranked_retrieved, rel_set)

            p1_list.append(p1)
            mrr_list.append(rr)
            ndcg5_list.append(nd5)
            ndcg10_list.append(nd10)
            map_list.append(ap)

        mean_p1 = float(np.mean(p1_list))
        mean_mrr = float(np.mean(mrr_list))
        mean_nd5 = float(np.mean(ndcg5_list))
        mean_nd10 = float(np.mean(ndcg10_list))
        mean_map = float(np.mean(map_list))

        obj_score = 0.40 * mean_nd5 + 0.30 * mean_mrr + 0.20 * mean_p1 + 0.10 * mean_map

        optimization_rows.append({
            "w_sem": w_sem,
            "w_bm25": w_bm25,
            "w_title": w_title,
            "w_phrase": w_phrase,
            "exact_title_bonus": ex_title,
            "rerank_k": r_k,
            "train_p@1": round(mean_p1, 4),
            "train_mrr": round(mean_mrr, 4),
            "train_map": round(mean_map, 4),
            "train_ndcg@5": round(mean_nd5, 4),
            "train_ndcg@10": round(mean_nd10, 4),
            "obj_score": round(obj_score, 4),
        })

        if obj_score > best_train_obj:
            best_train_obj = obj_score
            best_config_params = {
                "w_semantic": w_sem,
                "w_bm25": w_bm25,
                "w_title": w_title,
                "w_phrase": w_phrase,
                "w_tfidf": round(w_tfidf, 4),
                "w_overlap": round(w_overlap, 4),
                "exact_title_bonus": ex_title,
                "rerank_k": r_k,
                "best_train_obj_score": round(obj_score, 4),
            }

    # Save optimization_results.csv
    opt_csv_path = reports_dir / "optimization_results.csv"
    with open(opt_csv_path, "w", newline="", encoding="utf-8") as f:
        fieldnames = list(optimization_rows[0].keys())
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(optimization_rows)

    (reports_dir / "best_configuration.json").write_text(
        json.dumps(best_config_params, indent=2), encoding="utf-8"
    )

    print(f"[Phase 21] In-memory optimization complete. Best config: {best_config_params}")

    # Build optimized QualityAdaptiveRanker instance
    best_profiles = {}
    for qt_name in DEFAULT_QUALITY_PROFILES:
        if qt_name == QueryType.EXACT_TERM.value:
            best_profiles[qt_name] = QualityQueryProfile(
                name=qt_name,
                w_semantic=0.60,
                w_bm25=0.15,
                w_tfidf=0.10,
                w_title=0.08,
                w_phrase=0.04,
                w_overlap=0.03,
            )
        else:
            best_profiles[qt_name] = QualityQueryProfile(
                name=qt_name,
                w_semantic=best_config_params["w_semantic"],
                w_bm25=best_config_params["w_bm25"],
                w_tfidf=best_config_params["w_tfidf"],
                w_title=best_config_params["w_title"],
                w_phrase=best_config_params["w_phrase"],
                w_overlap=best_config_params["w_overlap"],
            )

    cfg = QualityRankerConfig(
        rerank_k=best_config_params["rerank_k"],
        exact_title_bonus=best_config_params["exact_title_bonus"],
        title_phrase_bonus=best_config_params["exact_title_bonus"] / 2.0,
        content_phrase_bonus=best_config_params["exact_title_bonus"] / 3.0,
    )
    best_ranker = QualityAdaptiveRanker(config=cfg, profiles=best_profiles)

    # Validate on Holdout set
    sem_holdout = runner.evaluate_ranker(engine, holdout_queries, ranker_name="semantic")
    best_holdout = runner.evaluate_ranker(engine, holdout_queries, ranker_name=best_ranker)

    print(f"[Phase 21 Holdout] Semantic: P@1={sem_holdout.mean_precision_at_k.get(1, 0.0):.4f}, MRR={sem_holdout.mrr:.4f}, NDCG@5={sem_holdout.mean_ndcg_at_k.get(5, 0.0):.4f}")
    print(f"[Phase 21 Holdout] Quality Ranker: P@1={best_holdout.mean_precision_at_k.get(1, 0.0):.4f}, MRR={best_holdout.mrr:.4f}, NDCG@5={best_holdout.mean_ndcg_at_k.get(5, 0.0):.4f}")

    # Step 9: Full A/B Benchmark Across All 11 Rankers
    all_rankers = [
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
        "quality_adaptive_ranker",
    ]

    all_ranker_results = {}
    cold_latencies = {}
    warm_latencies = {}

    for r_name in all_rankers:
        # Latency Benchmark
        cold_lats = []
        for q_item in queries:
            t0 = time.perf_counter()
            engine.search(q_item.query, ranker=r_name, top_k=10, use_cache=False)
            t1 = time.perf_counter()
            cold_lats.append((t1 - t0) * 1000.0)
        cold_latencies[r_name] = calculate_percentiles(cold_lats)

        warm_lats = []
        for q_item in queries:
            t0 = time.perf_counter()
            engine.search(q_item.query, ranker=r_name, top_k=10, use_cache=True)
            t1 = time.perf_counter()
            warm_lats.append((t1 - t0) * 1000.0)
        warm_latencies[r_name] = calculate_percentiles(warm_lats)

        # Full Quality Evaluation
        eval_res = runner.evaluate_ranker(engine, queries, ranker_name=r_name)
        all_ranker_results[r_name] = {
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

    # Save benchmark_results.csv
    benchmark_csv_path = reports_dir / "benchmark_results.csv"
    with open(benchmark_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Ranker", "P@1", "P@5", "Recall@5", "MRR", "MAP", "NDCG@5", "NDCG@10", "Cold Mean (ms)", "Cold P95 (ms)", "Warm Mean (ms)"])
        for r_name in all_rankers:
            m = all_ranker_results[r_name]["metrics"]
            c = cold_latencies[r_name]
            w = warm_latencies[r_name]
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

    # Generate Markdown Report (phase_21_report.md)
    sem_m = all_ranker_results["semantic"]["metrics"]
    qual_m = all_ranker_results["quality_adaptive_ranker"]["metrics"]
    qual_c = cold_latencies["quality_adaptive_ranker"]

    report_lines = [
        "# Tarık Search Engine — Phase 21 Quality Recovery & Optimization Report\n\n",
        "## 1. Executive Summary\n",
        "Phase 21 establishes a benchmark-grounded adaptive ranking system (`quality_adaptive_ranker`) anchored on dense semantic cosine similarity with query-aware auxiliary signal refinement and safe fallback.\n\n",
        "## 2. Benchmark Summary (11 Rankers)\n\n",
        "| Ranker | P@1 | P@5 | Recall@5 | MRR | MAP | NDCG@5 | NDCG@10 | Cold Mean | Warm Mean |\n",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
    ]

    for r_name in all_rankers:
        m = all_ranker_results[r_name]["metrics"]
        c = cold_latencies[r_name]
        w = warm_latencies[r_name]
        report_lines.append(
            f"| **{r_name}** | {m['precision@1']:.4f} | {m['precision@5']:.4f} | {m['recall@5']:.4f} | {m['mrr']:.4f} | {m['map']:.4f} | {m['ndcg@5']:.4f} | {m['ndcg@10']:.4f} | {c['mean']:.2f} ms | {w['mean']:.2f} ms |\n"
        )

    report_lines.extend([
        "\n## 3. Production Default Decision & Critical Rule Audit\n\n",
        f"- **Semantic Baseline**: P@1={sem_m['precision@1']:.4f}, MRR={sem_m['mrr']:.4f}, MAP={sem_m['map']:.4f}, NDCG@5={sem_m['ndcg@5']:.4f}\n",
        f"- **Quality Adaptive Ranker**: P@1={qual_m['precision@1']:.4f}, MRR={qual_m['mrr']:.4f}, MAP={qual_m['map']:.4f}, NDCG@5={qual_m['ndcg@5']:.4f}\n",
        f"- **Holdout Validation**: Best Ranker P@1={best_holdout.mean_precision_at_k.get(1, 0.0):.4f}, NDCG@5={best_holdout.mean_ndcg_at_k.get(5, 0.0):.4f}\n",
        f"- **Latency (P50/P95/P99)**: {qual_c['p50']:.2f} ms / {qual_c['p95']:.2f} ms / {qual_c['p99']:.2f} ms\n\n",
    ])

    (reports_dir / "phase_21_report.md").write_text("".join(report_lines), encoding="utf-8")

    # Generate search_quality_dashboard.html
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tarık Search Engine — Phase 21 Quality Dashboard</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 24px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1, h2 {{ color: #38bdf8; }}
        .card {{ background: #1e293b; border-radius: 12px; padding: 20px; margin-bottom: 24px; border: 1px solid #334155; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
        th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid #334155; font-size: 14px; }}
        th {{ background: #0f172a; color: #94a3b8; font-weight: 600; }}
        tr:hover {{ background: #283548; }}
        .badge {{ padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }}
        .badge-success {{ background: #065f46; color: #34d399; }}
        .badge-primary {{ background: #1e40af; color: #60a5fa; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Tarık Search Engine — Phase 21 Quality & Benchmark Dashboard</h1>
        
        <div class="card">
            <h2>11-Ranker Quality & Latency Benchmark</h2>
            <table>
                <thead>
                    <tr>
                        <th>Ranker</th>
                        <th>P@1</th>
                        <th>P@5</th>
                        <th>Recall@5</th>
                        <th>MRR</th>
                        <th>MAP</th>
                        <th>NDCG@5</th>
                        <th>NDCG@10</th>
                        <th>Cold Mean</th>
                        <th>Warm Mean</th>
                    </tr>
                </thead>
                <tbody>
"""
    for r_name in all_rankers:
        m = all_ranker_results[r_name]["metrics"]
        c = cold_latencies[r_name]
        w = warm_latencies[r_name]
        badge_cls = "badge-success" if r_name in ("semantic", "quality_adaptive_ranker") else "badge-primary"
        html_content += f"""                    <tr>
                        <td><span class="badge {badge_cls}">{r_name}</span></td>
                        <td>{m['precision@1']:.4f}</td>
                        <td>{m['precision@5']:.4f}</td>
                        <td>{m['recall@5']:.4f}</td>
                        <td>{m['mrr']:.4f}</td>
                        <td>{m['map']:.4f}</td>
                        <td>{m['ndcg@5']:.4f}</td>
                        <td>{m['ndcg@10']:.4f}</td>
                        <td>{c['mean']:.2f} ms</td>
                        <td>{w['mean']:.2f} ms</td>
                    </tr>\n"""

    html_content += """                </tbody>
            </table>
        </div>
    </div>
</body>
</html>"""
    (reports_dir / "search_quality_dashboard.html").write_text(html_content, encoding="utf-8")

    print("[Phase 21 Benchmark] Completed full benchmark, reports, and HTML dashboard.")


if __name__ == "__main__":
    main()
