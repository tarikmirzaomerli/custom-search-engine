import csv
import json
from pathlib import Path
import statistics
import time
from typing import Dict, List, Optional, Union

from search_engine.evaluation.metrics import (
    average_precision,
    f1_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from search_engine.evaluation.models import (
    ComparisonReport,
    EvaluationQuery,
    QueryEvaluationResult,
    RankerEvaluationResult,
)
from search_engine.search.engine import SearchEngine


class EvaluationRunner:
    """
    Orchestrates Information Retrieval Evaluation and system benchmarking across multiple rankers.
    Calls SearchEngine as a black-box search interface.
    """

    @staticmethod
    def load_queries_from_json(json_path: Union[str, Path]) -> List[EvaluationQuery]:
        """Loads and parses ground-truth evaluation queries from a JSON file."""
        path = Path(json_path)
        if not path.exists():
            raise FileNotFoundError(f"Evaluation dataset not found at: {path}")

        with open(path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        queries: List[EvaluationQuery] = []
        for item in raw_data:
            judgments_dict = {int(k): int(v) for k, v in item.get("judgments", {}).items()}
            rationale_dict = {int(k): str(v) for k, v in item.get("judgment_rationale", {}).items()}

            queries.append(
                EvaluationQuery(
                    query_id=str(item["query_id"]),
                    query=str(item["query"]),
                    query_type=str(item.get("query_type", "general")),
                    judgments=judgments_dict,
                    judgment_rationale=rationale_dict,
                )
            )

        return queries

    @staticmethod
    def evaluate_single_query(
        engine: SearchEngine,
        eval_query: EvaluationQuery,
        ranker_name: str,
        k_values: List[int] = [1, 5, 10],
        max_top_k: int = 10,
    ) -> QueryEvaluationResult:
        """Evaluates a single query for a specific ranker and measures execution latency."""
        t0 = time.perf_counter()
        results = engine.search(eval_query.query, top_k=max_top_k, ranker=ranker_name)
        t1 = time.perf_counter()
        latency_ms = (t1 - t0) * 1000.0

        retrieved_ids = [r.doc_id for r in results]
        relevant_ids = list(eval_query.relevant_doc_ids)

        p_at_k = {k: precision_at_k(retrieved_ids, relevant_ids, k) for k in k_values}
        r_at_k = {k: recall_at_k(retrieved_ids, relevant_ids, k) for k in k_values}
        f1_k = {k: f1_at_k(retrieved_ids, relevant_ids, k) for k in k_values}
        ndcg_k = {k: ndcg_at_k(retrieved_ids, eval_query.judgments, k) for k in k_values}

        rr = reciprocal_rank(retrieved_ids, relevant_ids)
        ap = average_precision(retrieved_ids, relevant_ids)

        return QueryEvaluationResult(
            query_id=eval_query.query_id,
            query=eval_query.query,
            ranker_name=ranker_name,
            retrieved_doc_ids=retrieved_ids,
            relevant_doc_ids=relevant_ids,
            precision_at_k=p_at_k,
            recall_at_k=r_at_k,
            f1_at_k=f1_k,
            reciprocal_rank=rr,
            average_precision=ap,
            ndcg_at_k=ndcg_k,
            latency_ms=latency_ms,
        )

    def evaluate_ranker(
        self,
        engine: SearchEngine,
        eval_queries: List[EvaluationQuery],
        ranker_name: str,
        k_values: List[int] = [1, 5, 10],
    ) -> RankerEvaluationResult:
        """Evaluates a specific ranker across all ground-truth queries and aggregates metrics and latency."""
        if not eval_queries:
            raise ValueError("eval_queries list cannot be empty.")

        max_k = max(k_values)
        per_query_res: List[QueryEvaluationResult] = []

        for eq in eval_queries:
            res = self.evaluate_single_query(
                engine, eq, ranker_name=ranker_name, k_values=k_values, max_top_k=max_k
            )
            per_query_res.append(res)

        num_q = len(per_query_res)
        mean_p = {
            k: sum(r.precision_at_k[k] for r in per_query_res) / float(num_q) for k in k_values
        }
        mean_r = {
            k: sum(r.recall_at_k[k] for r in per_query_res) / float(num_q) for k in k_values
        }
        mean_f1 = {
            k: sum(r.f1_at_k[k] for r in per_query_res) / float(num_q) for k in k_values
        }
        mean_ndcg = {
            k: sum(r.ndcg_at_k[k] for r in per_query_res) / float(num_q) for k in k_values
        }

        mrr = sum(r.reciprocal_rank for r in per_query_res) / float(num_q)
        map_score = sum(r.average_precision for r in per_query_res) / float(num_q)

        latencies = [r.latency_ms for r in per_query_res]
        avg_lat = sum(latencies) / float(num_q)
        min_lat = min(latencies)
        max_lat = max(latencies)
        med_lat = statistics.median(latencies)

        return RankerEvaluationResult(
            ranker_name=ranker_name,
            query_count=num_q,
            mean_precision_at_k=mean_p,
            mean_recall_at_k=mean_r,
            mean_f1_at_k=mean_f1,
            mrr=mrr,
            map_score=map_score,
            mean_ndcg_at_k=mean_ndcg,
            avg_latency_ms=avg_lat,
            min_latency_ms=min_lat,
            max_latency_ms=max_lat,
            median_latency_ms=med_lat,
            per_query_results=per_query_res,
        )

    def evaluate_all_rankers(
        self,
        engine: SearchEngine,
        eval_queries: List[EvaluationQuery],
        ranker_names: Optional[List[str]] = None,
        k_values: List[int] = [1, 5, 10],
    ) -> ComparisonReport:
        """
        Evaluates multiple rankers against the exact same evaluation queries and computes comparison report.
        """
        if ranker_names is None:
            ranker_names = ["baseline", "tfidf", "bm25", "bm25+boost"]

        ranker_results: Dict[str, RankerEvaluationResult] = {}
        for r_name in ranker_names:
            ranker_results[r_name] = self.evaluate_ranker(
                engine, eval_queries, ranker_name=r_name, k_values=k_values
            )

        # Compute Per-Query Winners based on NDCG@5 (fallback to MAP)
        query_winners: Dict[str, str] = {}
        target_k = 5 if 5 in k_values else k_values[0]

        for eq in eval_queries:
            qid = eq.query_id
            scores: Dict[str, float] = {}

            for r_name in ranker_names:
                q_res = next(
                    r for r in ranker_results[r_name].per_query_results if r.query_id == qid
                )
                score = q_res.ndcg_at_k.get(target_k, 0.0)
                scores[r_name] = score

            max_val = max(scores.values()) if scores else 0.0
            winners = [r for r, s in scores.items() if abs(s - max_val) < 1e-6]

            if len(winners) == 1:
                best_ranker = winners[0]
            else:
                best_ranker = "Tie"

            query_winners[qid] = best_ranker

        return ComparisonReport(ranker_results=ranker_results, query_winners=query_winners)

    @staticmethod
    def export_to_json(report: ComparisonReport, output_path: Union[str, Path]) -> None:
        """Exports full benchmark results into a structured JSON file."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "summary": {},
            "per_query_winners": report.query_winners,
            "rankers": {},
        }

        for r_name, r_res in report.ranker_results.items():
            data["summary"][r_name] = {
                "p_at_1": r_res.mean_precision_at_k.get(1, 0.0),
                "p_at_5": r_res.mean_precision_at_k.get(5, 0.0),
                "p_at_10": r_res.mean_precision_at_k.get(10, 0.0),
                "r_at_1": r_res.mean_recall_at_k.get(1, 0.0),
                "r_at_5": r_res.mean_recall_at_k.get(5, 0.0),
                "r_at_10": r_res.mean_recall_at_k.get(10, 0.0),
                "f1_at_5": r_res.mean_f1_at_k.get(5, 0.0),
                "mrr": r_res.mrr,
                "map": r_res.map_score,
                "ndcg_at_5": r_res.mean_ndcg_at_k.get(5, 0.0),
                "ndcg_at_10": r_res.mean_ndcg_at_k.get(10, 0.0),
                "avg_latency_ms": r_res.avg_latency_ms,
                "min_latency_ms": r_res.min_latency_ms,
                "max_latency_ms": r_res.max_latency_ms,
                "median_latency_ms": r_res.median_latency_ms,
            }

            per_query_list = []
            for pq in r_res.per_query_results:
                per_query_list.append({
                    "query_id": pq.query_id,
                    "query": pq.query,
                    "retrieved_doc_ids": pq.retrieved_doc_ids,
                    "relevant_doc_ids": pq.relevant_doc_ids,
                    "precision_at_5": pq.precision_at_k.get(5, 0.0),
                    "recall_at_5": pq.recall_at_k.get(5, 0.0),
                    "mrr": pq.reciprocal_rank,
                    "ndcg_at_10": pq.ndcg_at_k.get(10, 0.0),
                    "latency_ms": pq.latency_ms,
                })

            data["rankers"][r_name] = per_query_list

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def export_to_csv(report: ComparisonReport, output_path: Union[str, Path]) -> None:
        """Exports benchmark summary metrics to CSV format."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = [
            "ranker",
            "p_at_1", "p_at_5", "p_at_10",
            "r_at_1", "r_at_5", "r_at_10",
            "f1_at_5", "mrr", "map",
            "ndcg_at_5", "ndcg_at_10",
            "avg_latency_ms", "min_latency_ms", "max_latency_ms", "median_latency_ms"
        ]

        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r_name, r_res in report.ranker_results.items():
                writer.writerow({
                    "ranker": r_name,
                    "p_at_1": round(r_res.mean_precision_at_k.get(1, 0.0), 4),
                    "p_at_5": round(r_res.mean_precision_at_k.get(5, 0.0), 4),
                    "p_at_10": round(r_res.mean_precision_at_k.get(10, 0.0), 4),
                    "r_at_1": round(r_res.mean_recall_at_k.get(1, 0.0), 4),
                    "r_at_5": round(r_res.mean_recall_at_k.get(5, 0.0), 4),
                    "r_at_10": round(r_res.mean_recall_at_k.get(10, 0.0), 4),
                    "f1_at_5": round(r_res.mean_f1_at_k.get(5, 0.0), 4),
                    "mrr": round(r_res.mrr, 4),
                    "map": round(r_res.map_score, 4),
                    "ndcg_at_5": round(r_res.mean_ndcg_at_k.get(5, 0.0), 4),
                    "ndcg_at_10": round(r_res.mean_ndcg_at_k.get(10, 0.0), 4),
                    "avg_latency_ms": round(r_res.avg_latency_ms, 3),
                    "min_latency_ms": round(r_res.min_latency_ms, 3),
                    "max_latency_ms": round(r_res.max_latency_ms, 3),
                    "median_latency_ms": round(r_res.median_latency_ms, 3),
                })
