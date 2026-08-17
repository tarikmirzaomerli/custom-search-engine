import math
from typing import Dict, List, Set, Union


def precision_at_k(retrieved: List[int], relevant: Union[Set[int], List[int]], k: int) -> float:
    """
    Calculates Precision@K: (number of relevant retrieved documents in top K) / K.
    Handles duplicate doc IDs and k > len(retrieved) safely.
    """
    if k <= 0:
        return 0.0

    relevant_set = set(relevant)
    # Deduplicate retrieved while preserving order
    unique_retrieved = list(dict.fromkeys(retrieved))
    top_k = unique_retrieved[:k]

    if not top_k:
        return 0.0

    relevant_retrieved = sum(1 for doc_id in top_k if doc_id in relevant_set)
    return relevant_retrieved / float(k)


def recall_at_k(retrieved: List[int], relevant: Union[Set[int], List[int]], k: int) -> float:
    """
    Calculates Recall@K: (number of relevant retrieved documents in top K) / (total number of relevant documents).
    """
    relevant_set = set(relevant)
    if not relevant_set or k <= 0:
        return 0.0

    unique_retrieved = list(dict.fromkeys(retrieved))
    top_k = unique_retrieved[:k]

    relevant_retrieved = sum(1 for doc_id in top_k if doc_id in relevant_set)
    return relevant_retrieved / float(len(relevant_set))


def f1_at_k(retrieved: List[int], relevant: Union[Set[int], List[int]], k: int) -> float:
    """
    Calculates F1@K: (2 * Precision@K * Recall@K) / (Precision@K + Recall@K).
    Returns 0.0 if Precision + Recall is zero.
    """
    p = precision_at_k(retrieved, relevant, k)
    r = recall_at_k(retrieved, relevant, k)
    if p + r == 0.0:
        return 0.0
    return (2.0 * p * r) / (p + r)


def reciprocal_rank(retrieved: List[int], relevant: Union[Set[int], List[int]]) -> float:
    """
    Calculates Reciprocal Rank (RR): 1 / (rank of first relevant document).
    Returns 0.0 if no relevant document is retrieved.
    """
    relevant_set = set(relevant)
    if not relevant_set or not retrieved:
        return 0.0

    unique_retrieved = list(dict.fromkeys(retrieved))
    for rank, doc_id in enumerate(unique_retrieved, start=1):
        if doc_id in relevant_set:
            return 1.0 / float(rank)
    return 0.0


def average_precision(retrieved: List[int], relevant: Union[Set[int], List[int]]) -> float:
    """
    Calculates Average Precision (AP): Mean of Precision@rank for each relevant document retrieved.
    """
    relevant_set = set(relevant)
    if not relevant_set or not retrieved:
        return 0.0

    unique_retrieved = list(dict.fromkeys(retrieved))
    relevant_count = 0
    precision_sum = 0.0

    for rank, doc_id in enumerate(unique_retrieved, start=1):
        if doc_id in relevant_set:
            relevant_count += 1
            precision_sum += relevant_count / float(rank)

    return precision_sum / float(len(relevant_set))


def dcg_at_k(retrieved: List[int], judgments: Dict[int, int], k: int) -> float:
    """
    Calculates Discounted Cumulative Gain (DCG@K) using graded relevance.
    Formula: sum_{i=1..K} (2^(rel_i) - 1) / log2(i + 1)
    """
    if k <= 0 or not retrieved:
        return 0.0

    unique_retrieved = list(dict.fromkeys(retrieved))
    top_k = unique_retrieved[:k]

    dcg = 0.0
    for i, doc_id in enumerate(top_k, start=1):
        rel = judgments.get(doc_id, 0)
        dcg += (2.0 ** rel - 1.0) / math.log2(i + 1.0)

    return dcg


def idcg_at_k(judgments: Dict[int, int], k: int) -> float:
    """
    Calculates Ideal Discounted Cumulative Gain (IDCG@K) by sorting ideal ground-truth judgments descending.
    """
    if k <= 0 or not judgments:
        return 0.0

    sorted_rels = sorted(judgments.values(), reverse=True)
    top_k_rels = sorted_rels[:k]

    idcg = 0.0
    for i, rel in enumerate(top_k_rels, start=1):
        if rel <= 0:
            continue
        idcg += (2.0 ** rel - 1.0) / math.log2(i + 1.0)

    return idcg


def ndcg_at_k(retrieved: List[int], judgments: Dict[int, int], k: int) -> float:
    """
    Calculates Normalized Discounted Cumulative Gain (NDCG@K): DCG@K / IDCG@K.
    Returns 0.0 if IDCG is zero.
    """
    idcg = idcg_at_k(judgments, k)
    if idcg == 0.0:
        return 0.0
    dcg = dcg_at_k(retrieved, judgments, k)
    return dcg / idcg
