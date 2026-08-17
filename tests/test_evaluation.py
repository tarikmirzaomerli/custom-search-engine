import json
from pathlib import Path
import pytest

from search_engine.evaluation.benchmark import run_benchmark
from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.metrics import (
    average_precision,
    dcg_at_k,
    f1_at_k,
    idcg_at_k,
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
from search_engine.evaluation.report import EvaluationReportFormatter
from search_engine.index.index_builder import IndexBuilder
from search_engine.models.document import Document
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


# --- METRICS TESTS ---

def test_precision_at_k_basic():
    retrieved = [1, 2, 3, 4, 5]
    relevant = {1, 3, 6}
    # Top 5: 1 and 3 are relevant -> 2 / 5 = 0.4
    assert precision_at_k(retrieved, relevant, k=5) == pytest.approx(0.4)
    # Top 3: 1 and 3 are relevant -> 2 / 3 = 0.6667
    assert precision_at_k(retrieved, relevant, k=3) == pytest.approx(2.0 / 3.0)
    # Top 1: 1 is relevant -> 1 / 1 = 1.0
    assert precision_at_k(retrieved, relevant, k=1) == 1.0


def test_precision_at_k_edge_cases():
    assert precision_at_k([], {1, 2}, k=5) == 0.0
    assert precision_at_k([1, 2], set(), k=5) == 0.0
    assert precision_at_k([1, 2], {1}, k=0) == 0.0
    assert precision_at_k([1, 2], {1}, k=-1) == 0.0


def test_recall_at_k_basic():
    retrieved = [1, 2, 3, 4, 5]
    relevant = {1, 3, 6, 7}
    # Total relevant = 4. Top 5 contains 1 and 3 -> 2 / 4 = 0.5
    assert recall_at_k(retrieved, relevant, k=5) == pytest.approx(0.5)
    # Top 1 contains 1 -> 1 / 4 = 0.25
    assert recall_at_k(retrieved, relevant, k=1) == pytest.approx(0.25)


def test_recall_at_k_empty_relevant():
    assert recall_at_k([1, 2, 3], set(), k=3) == 0.0


def test_f1_at_k_calculation_and_zero_division():
    retrieved = [1, 2, 3, 4, 5]
    relevant = {1, 3}
    # P@5 = 2/5 = 0.4, R@5 = 2/2 = 1.0 -> F1 = (2 * 0.4 * 1.0) / (0.4 + 1.0) = 0.8 / 1.4 = 0.5714
    assert f1_at_k(retrieved, relevant, k=5) == pytest.approx(0.8 / 1.4)
    # Zero overlap -> 0.0
    assert f1_at_k([4, 5], {1, 2}, k=2) == 0.0


def test_reciprocal_rank_perfect_and_none():
    assert reciprocal_rank([1, 2, 3], {1}) == 1.0
    assert reciprocal_rank([2, 1, 3], {1}) == 0.5
    assert reciprocal_rank([2, 3, 1], {1}) == pytest.approx(1.0 / 3.0)
    assert reciprocal_rank([2, 3, 4], {1}) == 0.0


def test_average_precision_perfect_and_partial():
    # Perfect ranking: [1, 2] relevant out of 2 total relevant -> P@1=1/1, P@2=2/2 -> AP = (1.0 + 1.0)/2 = 1.0
    assert average_precision([1, 2, 3], {1, 2}) == 1.0

    # Partial ranking: [1, 3, 2] for relevant {1, 2}.
    # Rank 1 (doc 1): P@1 = 1/1 = 1.0
    # Rank 2 (doc 3): non-relevant
    # Rank 3 (doc 2): P@3 = 2/3 = 0.6667
    # AP = (1.0 + 2/3) / 2 = (5/3) / 2 = 5/6 = 0.8333
    assert average_precision([1, 3, 2], {1, 2}) == pytest.approx(5.0 / 6.0)


def test_dcg_and_idcg_graded_relevance():
    judgments = {1: 3, 2: 2, 3: 1}
    # Retrieved: [1, 2, 3] -> DCG@3 = (2^3-1)/log2(2) + (2^2-1)/log2(3) + (2^1-1)/log2(4)
    dcg = dcg_at_k([1, 2, 3], judgments, k=3)
    idcg = idcg_at_k(judgments, k=3)

    assert dcg > 0.0
    assert dcg == pytest.approx(idcg)  # Ideal order -> DCG == IDCG


def test_ndcg_at_k_perfect_and_zero():
    judgments = {1: 3, 2: 2}
    # Perfect order -> NDCG = 1.0
    assert ndcg_at_k([1, 2], judgments, k=2) == 1.0
    # Zero overlap / no relevant docs -> NDCG = 0.0
    assert ndcg_at_k([99, 100], judgments, k=2) == 0.0
    # IDCG zero -> 0.0
    assert ndcg_at_k([1, 2], {}, k=2) == 0.0


def test_duplicate_doc_ids_metrics_handling():
    # Duplicate doc IDs in retrieved list should be deduplicated safely
    retrieved_with_dups = [1, 1, 2, 2, 3]
    relevant = {1, 2}
    assert precision_at_k(retrieved_with_dups, relevant, k=2) == 1.0


def test_k_larger_than_retrieved_count():
    retrieved = [1]
    relevant = {1, 2}
    # P@5 = 1 / 5 = 0.2
    assert precision_at_k(retrieved, relevant, k=5) == 0.2
    # R@5 = 1 / 2 = 0.5
    assert recall_at_k(retrieved, relevant, k=5) == 0.5


def test_reversed_ranking_metrics():
    # Relevant doc is at position 3 instead of 1
    retrieved = [9, 8, 1]
    relevant = {1}
    assert reciprocal_rank(retrieved, relevant) == pytest.approx(1.0 / 3.0)


# --- DATASET & RUNNER TESTS ---

def test_evaluation_query_dataset_loading():
    json_path = Path(__file__).parent.parent / "data" / "evaluation_queries.json"
    queries = EvaluationRunner.load_queries_from_json(json_path)

    assert len(queries) >= 20
    q1 = queries[0]
    assert isinstance(q1, EvaluationQuery)
    assert q1.query_id == "q01"
    assert q1.query == "binary search algorithm"
    assert 1 in q1.judgments
    assert q1.judgments[1] == 3


def test_evaluation_query_missing_json_file_raises_error():
    with pytest.raises(FileNotFoundError):
        EvaluationRunner.load_queries_from_json("non_existent_file.json")


def test_evaluator_single_query_execution():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={})
    d2 = Document(doc_id=2, title="Other", content="other text", metadata={})
    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq = EvaluationQuery(
        query_id="q1",
        query="binary search",
        judgments={1: 3, 2: 0}
    )

    runner = EvaluationRunner()
    res = runner.evaluate_single_query(engine, eq, ranker_name="bm25", k_values=[1, 3])

    assert res.query_id == "q1"
    assert res.ranker_name == "bm25"
    assert 1 in res.retrieved_doc_ids
    assert res.precision_at_k[1] == 1.0
    assert res.reciprocal_rank == 1.0
    assert res.latency_ms >= 0.0


def test_evaluator_ranker_macro_aggregation():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={})
    d2 = Document(doc_id=2, title="Quick Sort", content="quick sort text", metadata={})
    ds = DocumentStore()
    ds.add_batch([d1, d2])
    idx = IndexBuilder().build([d1, d2])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq1 = EvaluationQuery(query_id="q1", query="binary search", judgments={1: 3})
    eq2 = EvaluationQuery(query_id="q2", query="quick sort", judgments={2: 3})

    runner = EvaluationRunner()
    ranker_res = runner.evaluate_ranker(engine, [eq1, eq2], ranker_name="bm25", k_values=[1, 5])

    assert ranker_res.query_count == 2
    assert ranker_res.mrr == 1.0
    assert ranker_res.map_score == 1.0
    assert ranker_res.mean_precision_at_k[1] == 1.0
    assert ranker_res.avg_latency_ms >= 0.0
    assert ranker_res.min_latency_ms <= ranker_res.max_latency_ms


def test_evaluator_all_rankers_comparison():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={"category": "Algorithms"})
    ds = DocumentStore()
    ds.add(d1)
    idx = IndexBuilder().build([d1])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq1 = EvaluationQuery(query_id="q1", query="binary search", judgments={1: 3})

    runner = EvaluationRunner()
    report = runner.evaluate_all_rankers(engine, [eq1], ranker_names=["baseline", "tfidf", "bm25", "bm25+boost"])

    assert len(report.ranker_results) == 4
    assert "bm25+boost" in report.ranker_results
    assert "q1" in report.query_winners


def test_report_formatter_summary_table():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={})
    ds = DocumentStore()
    ds.add(d1)
    idx = IndexBuilder().build([d1])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq = EvaluationQuery(query_id="q1", query="binary search", judgments={1: 3})

    runner = EvaluationRunner()
    report = runner.evaluate_all_rankers(engine, [eq], ranker_names=["baseline", "bm25"])

    summary_tbl = EvaluationReportFormatter.format_summary_table(report)
    assert "INFORMATION RETRIEVAL EVALUATION SUMMARY" in summary_tbl
    assert "BASELINE" in summary_tbl
    assert "BM25" in summary_tbl


def test_report_formatter_per_query_winners():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={})
    ds = DocumentStore()
    ds.add(d1)
    idx = IndexBuilder().build([d1])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq = EvaluationQuery(query_id="q1", query="binary search", judgments={1: 3})

    runner = EvaluationRunner()
    report = runner.evaluate_all_rankers(engine, [eq], ranker_names=["baseline", "bm25"])

    winners_tbl = EvaluationReportFormatter.format_per_query_winners_table(report)
    assert "PER-QUERY RANKER BREAKDOWN & WINNERS" in winners_tbl
    assert "q1" in winners_tbl


# --- PHASE 14 EXTENDED TESTS ---

def test_relative_improvement_calculation():
    r_bm25 = RankerEvaluationResult(
        ranker_name="bm25",
        query_count=1,
        mean_precision_at_k={10: 0.4},
        mean_recall_at_k={10: 0.8},
        mean_f1_at_k={10: 0.533},
        mrr=0.9,
        map_score=0.8,
        mean_ndcg_at_k={10: 0.80},
    )
    r_boost = RankerEvaluationResult(
        ranker_name="bm25+boost",
        query_count=1,
        mean_precision_at_k={10: 0.5},
        mean_recall_at_k={10: 0.9},
        mean_f1_at_k={10: 0.643},
        mrr=0.95,
        map_score=0.85,
        mean_ndcg_at_k={10: 0.90},
    )
    report = ComparisonReport(ranker_results={"bm25": r_bm25, "bm25+boost": r_boost})

    # Relative improvement of ndcg@10: ((0.90 - 0.80) / 0.80) * 100 = 12.5%
    impr = report.calculate_relative_improvement("bm25+boost", "bm25", metric_type="ndcg", k=10)
    assert impr == pytest.approx(12.5)


def test_export_to_json_and_csv(tmp_path):
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={})
    ds = DocumentStore()
    ds.add(d1)
    idx = IndexBuilder().build([d1])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq = EvaluationQuery(query_id="q1", query="binary search", judgments={1: 3})
    runner = EvaluationRunner()
    report = runner.evaluate_all_rankers(engine, [eq], ranker_names=["bm25"])

    json_file = tmp_path / "test_results.json"
    csv_file = tmp_path / "test_results.csv"

    runner.export_to_json(report, json_file)
    runner.export_to_csv(report, csv_file)

    assert json_file.exists()
    assert csv_file.exists()

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert "summary" in data
        assert "bm25" in data["summary"]

    with open(csv_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        assert len(lines) == 2  # header + 1 ranker row
        assert "bm25" in lines[1]


def test_markdown_report_formatter():
    d1 = Document(doc_id=1, title="Binary Search", content="binary search text", metadata={})
    ds = DocumentStore()
    ds.add(d1)
    idx = IndexBuilder().build([d1])
    engine = SearchEngine(index=idx, doc_store=ds)

    eq = EvaluationQuery(query_id="q1", query="binary search", judgments={1: 3})
    runner = EvaluationRunner()
    report = runner.evaluate_all_rankers(engine, [eq], ranker_names=["bm25", "tfidf"])

    md_report = EvaluationReportFormatter.generate_markdown_report(report)
    assert "Tarık Search Engine" in md_report
    assert "Phase 14 — Search Quality & Information Retrieval Evaluation Report" in md_report
    assert "Relative Performance Improvement Analysis" in md_report


def test_full_benchmark_suite_execution(tmp_path):
    reports_dir = tmp_path / "reports_phase14"
    report = run_benchmark(reports_dir=reports_dir)

    assert isinstance(report, ComparisonReport)
    assert len(report.ranker_results) == 4
    assert (reports_dir / "benchmark_results.json").exists()
    assert (reports_dir / "benchmark_results.csv").exists()
    assert (reports_dir / "benchmark_report.md").exists()
