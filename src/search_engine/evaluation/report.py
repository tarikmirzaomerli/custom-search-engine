from typing import List

from search_engine.evaluation.models import ComparisonReport, RankerEvaluationResult


class EvaluationReportFormatter:
    """Formats ComparisonReport into clean CLI ASCII tables and Markdown reports."""

    @staticmethod
    def format_summary_table(report: ComparisonReport) -> str:
        """Generates the primary mandatory evaluation summary table."""
        lines = []
        lines.append("=========================================================================================")
        lines.append("                         INFORMATION RETRIEVAL EVALUATION SUMMARY                        ")
        lines.append("=========================================================================================")
        header = f"| {'Ranker':<14} | {'P@5':<8} | {'R@5':<8} | {'F1@5':<8} | {'MRR':<8} | {'MAP':<8} | {'NDCG@5':<8} |"
        lines.append(header)
        lines.append("-" * len(header))

        for r_name, r_res in report.ranker_results.items():
            p5 = r_res.mean_precision_at_k.get(5, 0.0)
            r5 = r_res.mean_recall_at_k.get(5, 0.0)
            f1_5 = r_res.mean_f1_at_k.get(5, 0.0)
            mrr = r_res.mrr
            map_score = r_res.map_score
            ndcg5 = r_res.mean_ndcg_at_k.get(5, 0.0)

            row = f"| {r_name.upper():<14} | {p5:<8.4f} | {r5:<8.4f} | {f1_5:<8.4f} | {mrr:<8.4f} | {map_score:<8.4f} | {ndcg5:<8.4f} |"
            lines.append(row)

        lines.append("=========================================================================================")
        return "\n".join(lines)

    @staticmethod
    def format_detailed_metrics_table(report: ComparisonReport, metric_type: str = "precision") -> str:
        """Generates detailed metric tables across K=1, 3, 5, 10."""
        title = f"{metric_type.upper()} AT DIFFERENT K VALUES"
        lines = []
        lines.append(f"--- {title} ---")
        header = f"| {'Ranker':<14} | {'@1':<8} | {'@3':<8} | {'@5':<8} | {'@10':<8} |"
        lines.append(header)
        lines.append("-" * len(header))

        for r_name, r_res in report.ranker_results.items():
            if metric_type.lower() == "precision":
                dict_metric = r_res.mean_precision_at_k
            elif metric_type.lower() == "recall":
                dict_metric = r_res.mean_recall_at_k
            elif metric_type.lower() == "f1":
                dict_metric = r_res.mean_f1_at_k
            elif metric_type.lower() == "ndcg":
                dict_metric = r_res.mean_ndcg_at_k
            else:
                raise ValueError(f"Unknown metric_type: {metric_type}")

            val1 = dict_metric.get(1, 0.0)
            val3 = dict_metric.get(3, 0.0)
            val5 = dict_metric.get(5, 0.0)
            val10 = dict_metric.get(10, 0.0)

            row = f"| {r_name.upper():<14} | {val1:<8.4f} | {val3:<8.4f} | {val5:<8.4f} | {val10:<8.4f} |"
            lines.append(row)

        return "\n".join(lines)

    @staticmethod
    def format_per_query_winners_table(report: ComparisonReport) -> str:
        """Generates per-query breakdown table with NDCG@5 scores and winner decision."""
        lines = []
        lines.append("=========================================================================================")
        lines.append("                           PER-QUERY RANKER BREAKDOWN & WINNERS                          ")
        lines.append("=========================================================================================")
        header = f"| {'QID':<5} | {'Query':<25} | {'Baseline':<8} | {'TF-IDF':<8} | {'BM25':<8} | {'BM25+Boost':<10} | {'Winner':<10} |"
        lines.append(header)
        lines.append("-" * len(header))

        first_ranker = list(report.ranker_results.keys())[0]
        eval_queries = report.ranker_results[first_ranker].per_query_results

        winner_counts = {}

        for q_res in eval_queries:
            qid = q_res.query_id
            q_text = q_res.query[:25]
            scores = {}

            for r_name in report.ranker_results.keys():
                q_r = next(r for r in report.ranker_results[r_name].per_query_results if r.query_id == qid)
                scores[r_name] = q_r.ndcg_at_k.get(5, 0.0)

            winner = report.query_winners.get(qid, "Tie")
            winner_counts[winner] = winner_counts.get(winner, 0) + 1

            s_base = scores.get("baseline", 0.0)
            s_tfidf = scores.get("tfidf", 0.0)
            s_bm25 = scores.get("bm25", 0.0)
            s_boost = scores.get("bm25+boost", 0.0)

            row = f"| {qid:<5} | {q_text:<25} | {s_base:<8.3f} | {s_tfidf:<8.3f} | {s_bm25:<8.3f} | {s_boost:<10.3f} | {winner.upper():<10} |"
            lines.append(row)

        lines.append("-----------------------------------------------------------------------------------------")
        lines.append("WINNER DISTRIBUTION SUMMARY:")
        for w_name, count in sorted(winner_counts.items()):
            lines.append(f"  - {w_name.upper():<14}: {count} queries")

        lines.append("=========================================================================================")
        return "\n".join(lines)
