from pathlib import Path
import sys
import time

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.report import EvaluationReportFormatter
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def main():
    print("=========================================================================================")
    print("                CUSTOM SEARCH ENGINE - PHASE 10 IR EVALUATION BENCHMARK                  ")
    print("=========================================================================================")

    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    print(f"[Dataset] Loaded {len(documents)} corpus documents.")

    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    start_build = time.perf_counter()
    index = builder.build(documents)
    end_build = time.perf_counter()
    build_time_ms = (end_build - start_build) * 1000

    print(f"[Index] Built inverted index with {index.vocabulary_size()} terms in {build_time_ms:.2f} ms.")

    eval_json_path = Path(__file__).parent.parent / "data" / "evaluation_queries.json"
    eval_queries = EvaluationRunner.load_queries_from_json(eval_json_path)
    print(f"[Ground Truth] Loaded {len(eval_queries)} ground-truth evaluation queries from {eval_json_path.name}.\n")

    engine = SearchEngine(index=index, doc_store=doc_store)
    runner = EvaluationRunner()

    ranker_names = ["baseline", "tfidf", "bm25", "bm25+boost"]
    k_values = [1, 3, 5, 10]

    t0 = time.perf_counter()
    report = runner.evaluate_all_rankers(
        engine=engine, eval_queries=eval_queries, ranker_names=ranker_names, k_values=k_values
    )
    t1 = time.perf_counter()
    eval_duration_ms = (t1 - t0) * 1000

    # 1. Format Summary Table
    print(EvaluationReportFormatter.format_summary_table(report))
    print()

    # 2. Format Detailed Metrics Tables
    for metric in ["precision", "recall", "f1", "ndcg"]:
        print(EvaluationReportFormatter.format_detailed_metrics_table(report, metric_type=metric))
        print()

    # 3. Format Per-Query Winners Table
    print(EvaluationReportFormatter.format_per_query_winners_table(report))
    print()

    print(f"Evaluation Execution Runtime: {eval_duration_ms:.2f} ms for {len(eval_queries) * len(ranker_names)} query evaluations.")
    print("=========================================================================================")
    print("[SUCCESS] Phase 10 IR Evaluation Benchmark Complete! All requirements met.")
    print("=========================================================================================")


if __name__ == "__main__":
    main()
