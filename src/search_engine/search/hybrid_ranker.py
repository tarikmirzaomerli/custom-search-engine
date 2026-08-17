from dataclasses import dataclass
from typing import Dict, List, Optional

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.search.ranking import BM25Ranker, TFIDFRanker
from search_engine.search.ranking_strategy import RankingStrategy
from search_engine.search.signals import RankingSignalExtractor


@dataclass
class HybridConfig:
    """
    Configuration parameters for Hybrid Ranker score fusion.
    
    Attributes:
        w_bm25 (float): Normalized weight for BM25 score.
        w_tfidf (float): Normalized weight for TF-IDF score.
        w_title (float): Normalized weight for Title Match Signal.
        w_phrase (float): Normalized weight for Phrase Match Signal.
        k1 (float): BM25 term frequency saturation parameter.
        b (float): BM25 document length normalization parameter.
    """
    w_bm25: float = 0.5
    w_tfidf: float = 0.2
    w_title: float = 0.15
    w_phrase: float = 0.15
    k1: float = 1.5
    b: float = 0.0

    def __post_init__(self) -> None:
        total = self.w_bm25 + self.w_tfidf + self.w_title + self.w_phrase
        if total <= 0.0:
            raise ValueError("Total hybrid weights must be positive.")
        # Normalize weights to sum to 1.0
        self.w_bm25 /= total
        self.w_tfidf /= total
        self.w_title /= total
        self.w_phrase /= total


class HybridRanker(RankingStrategy):
    """
    Phase 15 Hybrid Search Ranker Engine.
    
    Combines:
    1. Tuned BM25 Score (k1=1.5, b=0.0)
    2. TF-IDF Score
    3. Title Match Signal
    4. Exact Phrase Match Signal
    
    Performs Min-Max score normalization across candidate documents before linear weighted fusion.
    """

    def __init__(self, config: Optional[HybridConfig] = None) -> None:
        self.config: HybridConfig = config if config is not None else HybridConfig()
        self.bm25_ranker: BM25Ranker = BM25Ranker(k1=self.config.k1, b=self.config.b)
        self.tfidf_ranker: TFIDFRanker = TFIDFRanker()

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        """
        Single document scoring fallback implementing RankingStrategy interface.
        """
        bm25_val = self.bm25_ranker.score_document(doc_id, matched_terms, index)
        tfidf_val = self.tfidf_ranker.score_document(doc_id, matched_terms, index)
        return (self.config.w_bm25 * bm25_val) + (self.config.w_tfidf * tfidf_val)

    def score_batch(
        self,
        candidate_doc_ids: List[int],
        matched_terms_map: Dict[int, List[str]],
        index: InvertedIndex,
        doc_map: Dict[int, Document],
        raw_query: str = "",
    ) -> Dict[int, float]:
        """
        Batch score fusion with Min-Max normalization across all candidate documents.
        """
        if not candidate_doc_ids:
            return {}

        bm25_raw: Dict[int, float] = {}
        tfidf_raw: Dict[int, float] = {}
        title_signals: Dict[int, float] = {}
        phrase_signals: Dict[int, float] = {}

        for doc_id in candidate_doc_ids:
            matched_terms = matched_terms_map.get(doc_id, [])
            doc = doc_map.get(doc_id)

            bm25_raw[doc_id] = self.bm25_ranker.score_document(doc_id, matched_terms, index)
            tfidf_raw[doc_id] = self.tfidf_ranker.score_document(doc_id, matched_terms, index)
            title_signals[doc_id] = RankingSignalExtractor.extract_title_signal(doc, raw_query, matched_terms)
            phrase_signals[doc_id] = RankingSignalExtractor.extract_phrase_signal(doc, raw_query, index, doc_id)

        # Min-Max Normalization Helper
        def min_max_norm(raw_dict: Dict[int, float]) -> Dict[int, float]:
            vals = list(raw_dict.values())
            if not vals:
                return raw_dict
            min_v, max_v = min(vals), max(vals)
            if max_v == min_v:
                return {k: 1.0 if max_v > 0 else 0.0 for k in raw_dict}
            return {k: (v - min_v) / (max_v - min_v) for k, v in raw_dict.items()}

        norm_bm25 = min_max_norm(bm25_raw)
        norm_tfidf = min_max_norm(tfidf_raw)

        final_scores: Dict[int, float] = {}
        for doc_id in candidate_doc_ids:
            score = (
                (self.config.w_bm25 * norm_bm25[doc_id])
                + (self.config.w_tfidf * norm_tfidf[doc_id])
                + (self.config.w_title * title_signals[doc_id])
                + (self.config.w_phrase * phrase_signals[doc_id])
            )
            final_scores[doc_id] = score

        return final_scores
