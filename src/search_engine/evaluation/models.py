from dataclasses import dataclass, field
from typing import Dict, List, Set, Union


@dataclass
class EvaluationQuery:
    """
    Ground-truth query representation.
    
    Attributes:
        query_id (str): Unique query identifier (e.g. 'q01').
        query (str): Query string.
        query_type (str): Query category (e.g. 'multi_term', 'technical', 'phrase').
        judgments (Dict[int, int]): Map of doc_id (int) -> relevance grade (0=Not, 1=Partial, 2=Relevant, 3=Highly).
        judgment_rationale (Dict[int, str]): Explanation for each judgment.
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
    """Evaluation result for a single query and a specific ranker."""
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


@dataclass
class RankerEvaluationResult:
    """Aggregated evaluation metrics for a specific ranker across all queries."""
    ranker_name: str
    query_count: int
    mean_precision_at_k: Dict[int, float]
    mean_recall_at_k: Dict[int, float]
    mean_f1_at_k: Dict[int, float]
    mrr: float
    map_score: float
    mean_ndcg_at_k: Dict[int, float]
    per_query_results: List[QueryEvaluationResult] = field(default_factory=list)


@dataclass
class ComparisonReport:
    """Comparison report aggregating multiple ranker evaluation results."""
    ranker_results: Dict[str, RankerEvaluationResult]
    query_winners: Dict[str, str] = field(default_factory=dict)
