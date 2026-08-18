import math
from typing import List, Union

from search_engine.index.inverted_index import InvertedIndex
from search_engine.search.ranking_strategy import RankingStrategy


class BaselineRanker(RankingStrategy):
    """
    Phase 5 Baseline Ranking Engine.
    
    Computes a baseline relevance score for a document as the sum of term frequencies (TF)
    across all matched query terms:
      score(doc) = sum(TF(term, doc) for term in matched_query_terms)
    """

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        score = 0.0
        for term in matched_terms:
            posting_list = index.get_postings(term)
            posting = posting_list.get(doc_id)
            if posting:
                score += float(posting.term_frequency)
        return score


class TFIDFRanker(RankingStrategy):
    """
    TF-IDF (Term Frequency - Inverse Document Frequency) Ranking Engine.
    
    Formulas:
      TF(t, d)  = frequency of term t in document d
      IDF(t)    = ln((N + 1) / (df(t) + 1)) + 1.0  (Smoothed IDF)
      Score(d)  = sum(TF(t, d) * IDF(t) for t in unique_matched_terms)
    """

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        score = 0.0
        n_docs = index.document_count()
        unique_terms = list(dict.fromkeys(matched_terms))

        for term in unique_terms:
            df = index.document_frequency(term)
            if df == 0:
                continue

            idf = math.log((float(n_docs) + 1.0) / (float(df) + 1.0)) + 1.0
            posting_list = index.get_postings(term)
            posting = posting_list.get(doc_id)
            if posting:
                tf = float(posting.term_frequency)
                score += tf * idf

        return score


class BM25Ranker(RankingStrategy):
    """
    Okapi BM25 Relevance Ranking Engine.
    
    Formulas:
      IDF_BM25(t) = ln(((N - df(t) + 0.5) / (df(t) + 0.5)) + 1.0)
      TF_BM25(t, d) = (TF * (k1 + 1)) / (TF + k1 * (1 - b + b * (|D| / avgdl)))
      Score(d) = sum(IDF_BM25(t) * TF_BM25(t, d) for t in unique_matched_terms)
      
    Args:
        k1 (float): Term Frequency Saturation parameter (default: 1.2).
        b (float): Document Length Normalization parameter (default: 0.75).
    """

    def __init__(self, k1: float = 1.2, b: float = 0.75) -> None:
        if k1 < 0.0:
            raise ValueError(f"k1 parameter must be non-negative, got: {k1}")
        if not (0.0 <= b <= 1.0):
            raise ValueError(f"b parameter must be between 0.0 and 1.0, got: {b}")

        self.k1: float = k1
        self.b: float = b

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        score = 0.0
        n_docs = index.document_count()
        avgdl = index.avg_doc_length()
        doc_len = float(index.doc_length(doc_id))
        unique_terms = list(dict.fromkeys(matched_terms))

        for term in unique_terms:
            df = index.document_frequency(term)
            if df == 0:
                continue

            # Robertson-Spärck Jones / Lucene BM25 IDF variant (floored at 0.0)
            idf_val = math.log(((float(n_docs) - float(df) + 0.5) / (float(df) + 0.5)) + 1.0)
            if idf_val < 0.0:
                idf_val = 0.0

            posting_list = index.get_postings(term)
            posting = posting_list.get(doc_id)
            if posting:
                tf = float(posting.term_frequency)
                if avgdl > 0.0:
                    denom = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / avgdl))
                else:
                    denom = tf + self.k1

                tf_component = (tf * (self.k1 + 1.0)) / denom if denom > 0.0 else 0.0
                score += idf_val * tf_component

        return score


class RankerFactory:
    """Factory helper creating or resolving RankingStrategy instances."""

    @staticmethod
    def get_ranker(ranker_arg: Union[str, RankingStrategy]) -> RankingStrategy:
        if isinstance(ranker_arg, RankingStrategy):
            return ranker_arg

        if isinstance(ranker_arg, str):
            name = ranker_arg.lower().strip()
            if name == "baseline":
                return BaselineRanker()
            elif name == "tfidf":
                return TFIDFRanker()
            elif name in ("bm25", "bm25+boost", "bm25_boost", "bm25-boost"):
                return BM25Ranker()
            elif name == "hybrid":
                from search_engine.search.hybrid_ranker import HybridRanker
                return HybridRanker()
            elif name in ("semantic", "semantic_ranker"):
                from search_engine.search.semantic_ranker import SemanticRanker
                return SemanticRanker()
            elif name in ("semantic_hybrid", "semantic-hybrid", "semantic hybrid"):
                from search_engine.search.semantic_ranker import SemanticHybridRanker
                return SemanticHybridRanker()
            elif name in ("semantic_hybrid_v2", "semantic-hybrid-v2", "semantic hybrid v2", "semantic_v2"):
                from search_engine.search.semantic_ranker_v2 import SemanticHybridRankerV2
                return SemanticHybridRankerV2()
            elif name in ("adaptive_semantic_hybrid", "adaptive-semantic-hybrid", "adaptive_hybrid", "adaptive"):
                from search_engine.search.adaptive_ranker import AdaptiveSemanticHybridRanker
                return AdaptiveSemanticHybridRanker()
            elif name in ("phase20_ranker", "phase20_reranker", "phase20", "search_quality_2_0"):
                from search_engine.search.phase20_ranker import Phase20AdaptiveRanker
                return Phase20AdaptiveRanker()
            elif name in ("quality_adaptive_ranker", "quality_adaptive", "quality_ranker", "phase21_ranker", "phase21"):
                from search_engine.search.quality_adaptive_ranker import QualityAdaptiveRanker
                return QualityAdaptiveRanker()
            else:
                raise ValueError(
                    f"Unknown ranker name '{ranker_arg}'. Supported: 'baseline', 'tfidf', 'bm25', 'hybrid', 'semantic', 'semantic_hybrid', 'semantic_hybrid_v2', 'adaptive_semantic_hybrid', 'phase20_ranker', 'quality_adaptive_ranker'."
                )

        raise TypeError(f"Invalid ranker type: {type(ranker_arg)}. Expected str or RankingStrategy.")
