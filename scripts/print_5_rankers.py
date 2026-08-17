import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.report import EvaluationReportFormatter
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.search.hybrid_ranker import HybridConfig, HybridRanker
from search_engine.storage.document_store import DocumentStore

def print_all_5_rankers():
    root_dir = Path(__file__).parent.parent
    dataset_dir = root_dir / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)
    doc_store = DocumentStore()
    doc_store.add_batch(documents)
    index = IndexBuilder().build(documents)
    engine = SearchEngine(index=index, doc_store=doc_store)

    eval_json_path = root_dir / "data" / "evaluation_queries.json"
    eval_queries = EvaluationRunner.load_queries_from_json(eval_json_path)

    runner = EvaluationRunner()
    
    # 1. Base rankers
    report = runner.evaluate_all_rankers(
        engine=engine,
        eval_queries=eval_queries,
        ranker_names=["baseline", "tfidf", "bm25", "bm25+boost"]
    )

    # 2. Add Hybrid ranker
    opt_hybrid = HybridRanker(config=HybridConfig(w_bm25=0.4, w_tfidf=0.1, w_title=0.1, w_phrase=0.1, k1=1.5, b=0.0))
    report.ranker_results["hybrid"] = runner.evaluate_ranker(engine, eval_queries, ranker_name="hybrid", k_values=[1, 5, 10])

    print(EvaluationReportFormatter.format_summary_table(report))
    print()
    print(EvaluationReportFormatter.format_latency_table(report))

if __name__ == "__main__":
    print_all_5_rankers()
