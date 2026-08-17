import statistics
from dataclasses import dataclass, field
from typing import Dict, List, Set, Union


@dataclass
class EvaluationQuery:
    """
    Ground-truth query representation with graded relevance scale.

    Attributes:
        query_id (str): Unique query identifier (e.g. 'q01').
        query (str): Query text string.
        query_type (str): Query category (e.g. 'multi_term', 'technical', 'phrase').
        judgments (Dict[int, int]): Map of doc_id (int) -> relevance grade (0=Not, 1=Partial, 2=Relevant, 3=Highly).
        judgment_rationale (Dict[int, str]): Rationale explanation for each judgment.
    """
    query_id: str
    query: str
    query_type: str = "general"
    judgments: Dict[int, int] = field(default_factory=dict)
    judgment_rationale: Dict[int, str] = field(default_factory=dict)

    @property
    def relevant_doc_ids(self) -> Set[int]:
        """Returns doc_ids considered relevant (grade >= 1)."""
        return {doc_id for doc_id, grade in self.judgments.items() if grade >= 1}

    @property
    def highly_relevant_doc_ids(self) -> Set[int]:
        """Returns doc_ids considered highly relevant (grade >= 2)."""
        return {doc_id for doc_id, grade in self.judgments.items() if grade >= 2}


@dataclass
class QueryEvaluationResult:
    """Evaluation metrics and execution timing for a single query and ranker."""
    query_id: str
    query: str
    ranker_name: str
    retrieved_doc_ids: List[int]
    relevant_doc_ids: List[int]
    precision_at_k: Dict[int, float]
    recall_at_k: Dict[int, float]
    f1_at_k: Dict[int, float]
    reciprocal_rank: float
    average_precision: float
    ndcg_at_k: Dict[int, float]
    latency_ms: float = 0.0


@dataclass
class RankerEvaluationResult:
    """Aggregated relevance and latency metrics for a specific ranker across all queries."""
    ranker_name: str
    query_count: int
    mean_precision_at_k: Dict[int, float]
    mean_recall_at_k: Dict[int, float]
    mean_f1_at_k: Dict[int, float]
    mrr: float
    map_score: float
    mean_ndcg_at_k: Dict[int, float]
    avg_latency_ms: float = 0.0
    min_latency_ms: float = 0.0
    max_latency_ms: float = 0.0
    median_latency_ms: float = 0.0
    per_query_results: List[QueryEvaluationResult] = field(default_factory=list)


@dataclass
class ComparisonReport:
    """Comparison report aggregating evaluation results across multiple rankers."""
    ranker_results: Dict[str, RankerEvaluationResult]
    query_winners: Dict[str, str] = field(default_factory=dict)

    def calculate_relative_improvement(
        self, target_ranker: str, baseline_ranker: str, metric_type: str = "ndcg", k: int = 10
    ) -> float:
        """
        Calculates percentage improvement of target_ranker over baseline_ranker for a specific metric.
        Formula: ((target_score - baseline_score) / baseline_score) * 100
        """
        if target_ranker not in self.ranker_results or baseline_ranker not in self.ranker_results:
            return 0.0

        t_res = self.ranker_results[target_ranker]
        b_res = self.ranker_results[baseline_ranker]

        if metric_type == "ndcg":
            t_score = t_res.mean_ndcg_at_k.get(k, 0.0)
            b_score = b_res.mean_ndcg_at_k.get(k, 0.0)
        elif metric_type == "precision":
            t_score = t_res.mean_precision_at_k.get(k, 0.0)
            b_score = b_res.mean_precision_at_k.get(k, 0.0)
        elif metric_type == "recall":
            t_score = t_res.mean_recall_at_k.get(k, 0.0)
            b_score = b_res.mean_recall_at_k.get(k, 0.0)
        elif metric_type == "mrr":
            t_score = t_res.mrr
            b_score = b_res.mrr
        elif metric_type == "map":
            t_score = t_res.map_score
            b_score = b_res.map_score
        else:
            return 0.0

        if b_score == 0.0:
            return 0.0

        return ((t_score - b_score) / b_score) * 100.0
