from pathlib import Path
import sys
import time
from typing import Optional

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.report import EvaluationReportFormatter
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def run_benchmark(reports_dir: Optional[Path] = None):
    """
    Main benchmark execution entrypoint.
    Loads corpus, runs IR evaluation across all rankers, prints summary tables, and exports reports.
    """
    root_dir = Path(__file__).parent.parent.parent.parent
    if reports_dir is None:
        reports_dir = root_dir / "reports" / "phase_14"

    reports_dir.mkdir(parents=True, exist_ok=True)

    print("=========================================================================================")
    print("                TARIK SEARCH ENGINE - PHASE 14 IR BENCHMARK SUITE                       ")
    print("=========================================================================================")

    dataset_dir = root_dir / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    print(f"[Dataset] Loaded {len(documents)} corpus documents from {dataset_dir.name}.")

    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    start_build = time.perf_counter()
    index = builder.build(documents)
    end_build = time.perf_counter()
    build_time_ms = (end_build - start_build) * 1000.0

    print(f"[Index] Built inverted index with {index.vocabulary_size()} terms in {build_time_ms:.2f} ms.")

    eval_json_path = root_dir / "data" / "evaluation_queries.json"
    eval_queries = EvaluationRunner.load_queries_from_json(eval_json_path)
    print(f"[Ground Truth] Loaded {len(eval_queries)} ground-truth evaluation queries.\n")

    engine = SearchEngine(index=index, doc_store=doc_store)
    runner = EvaluationRunner()

    ranker_names = ["baseline", "tfidf", "bm25", "bm25+boost"]
    k_values = [1, 5, 10]

    t0 = time.perf_counter()
    report = runner.evaluate_all_rankers(
        engine=engine, eval_queries=eval_queries, ranker_names=ranker_names, k_values=k_values
    )
    t1 = time.perf_counter()
    eval_duration_ms = (t1 - t0) * 1000.0

    # Print summary ASCII tables
    print(EvaluationReportFormatter.format_summary_table(report))
    print()

    for metric in ["precision", "recall", "f1", "ndcg"]:
        print(EvaluationReportFormatter.format_detailed_metrics_table(report, metric_type=metric))
        print()

    print(EvaluationReportFormatter.format_latency_table(report))
    print()

    print(EvaluationReportFormatter.format_per_query_winners_table(report))
    print()

    # Relative Improvements
    bm25_vs_tfidf = report.calculate_relative_improvement("bm25", "tfidf", metric_type="ndcg", k=10)
    boost_vs_bm25 = report.calculate_relative_improvement("bm25+boost", "bm25", metric_type="ndcg", k=10)
    boost_vs_tfidf = report.calculate_relative_improvement("bm25+boost", "tfidf", metric_type="ndcg", k=10)

    print(f"[Analysis] BM25 vs TF-IDF (nDCG@10): {bm25_vs_tfidf:+.2f}%")
    print(f"[Analysis] BM25+Boost vs BM25 (nDCG@10): {boost_vs_bm25:+.2f}%")
    print(f"[Analysis] BM25+Boost vs TF-IDF (nDCG@10): {boost_vs_tfidf:+.2f}%\n")

    # Export reports
    json_file = reports_dir / "benchmark_results.json"
    csv_file = reports_dir / "benchmark_results.csv"
    md_file = reports_dir / "benchmark_report.md"

    runner.export_to_json(report, json_file)
    runner.export_to_csv(report, csv_file)

    md_content = EvaluationReportFormatter.generate_markdown_report(report)
    with open(md_file, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"[Export] Saved JSON results to: {json_file}")
    print(f"[Export] Saved CSV results to: {csv_file}")
    print(f"[Export] Saved Markdown report to: {md_file}")

    print(f"\nEvaluation Execution Runtime: {eval_duration_ms:.2f} ms for {len(eval_queries) * len(ranker_names)} query evaluations.")
    print("=========================================================================================")
    print("[SUCCESS] Phase 14 Information Retrieval Benchmark Complete!")
    print("=========================================================================================")

    return report


if __name__ == "__main__":
    run_benchmark()
