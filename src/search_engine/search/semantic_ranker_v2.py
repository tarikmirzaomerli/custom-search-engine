from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.ranking import BM25Ranker, TFIDFRanker
from search_engine.search.ranking_strategy import RankingStrategy
from search_engine.search.signals import RankingSignalExtractor
from search_engine.semantic.retriever import SemanticRetriever


@dataclass
class QueryTypeRankingProfile:
    """
    Weight configuration profile tailored to a specific query intent type.
    """
    w_bm25: float = 0.25
    w_tfidf: float = 0.10
    w_title: float = 0.15
    w_phrase: float = 0.10
    w_semantic: float = 0.30
    w_term_overlap: float = 0.10

    def __post_init__(self) -> None:
        total = (
            self.w_bm25 + self.w_tfidf + self.w_title + self.w_phrase + self.w_semantic + self.w_term_overlap
        )
        if total > 0.0:
            self.w_bm25 /= total
            self.w_tfidf /= total
            self.w_title /= total
            self.w_phrase /= total
            self.w_semantic /= total
            self.w_term_overlap /= total


# Default Query-Aware Ranking Profiles for the 7 Query Types
DEFAULT_QUERY_PROFILES: Dict[str, QueryTypeRankingProfile] = {
    QueryType.EXACT_TERM.value: QueryTypeRankingProfile(
        w_bm25=0.30, w_tfidf=0.10, w_title=0.30, w_phrase=0.15, w_semantic=0.10, w_term_overlap=0.05
    ),
    QueryType.CONCEPTUAL.value: QueryTypeRankingProfile(
        w_bm25=0.20, w_tfidf=0.10, w_title=0.10, w_phrase=0.05, w_semantic=0.45, w_term_overlap=0.10
    ),
    QueryType.QUESTION.value: QueryTypeRankingProfile(
        w_bm25=0.15, w_tfidf=0.10, w_title=0.10, w_phrase=0.05, w_semantic=0.50, w_term_overlap=0.10
    ),
    QueryType.COMPARISON.value: QueryTypeRankingProfile(
        w_bm25=0.25, w_tfidf=0.10, w_title=0.25, w_phrase=0.15, w_semantic=0.15, w_term_overlap=0.10
    ),
    QueryType.DEFINITION.value: QueryTypeRankingProfile(
        w_bm25=0.20, w_tfidf=0.10, w_title=0.25, w_phrase=0.10, w_semantic=0.25, w_term_overlap=0.10
    ),
    QueryType.BROAD.value: QueryTypeRankingProfile(
        w_bm25=0.20, w_tfidf=0.10, w_title=0.15, w_phrase=0.05, w_semantic=0.35, w_term_overlap=0.15
    ),
    QueryType.UNKNOWN.value: QueryTypeRankingProfile(
        w_bm25=0.25, w_tfidf=0.10, w_title=0.15, w_phrase=0.10, w_semantic=0.30, w_term_overlap=0.10
    ),
}


@dataclass
class SemanticHybridConfigV2:
    """
    Phase 18 Semantic Hybrid Ranker 2.0 configuration parameters.
    """
    w_bm25: float = 0.25
    w_tfidf: float = 0.10
    w_title: float = 0.15
    w_phrase: float = 0.10
    w_semantic: float = 0.30
    w_term_overlap: float = 0.10
    k1: float = 1.5
    b: float = 0.0
    enable_query_aware_profiles: bool = True
    custom_profiles: Dict[str, QueryTypeRankingProfile] = field(default_factory=dict)

    def __post_init__(self) -> None:
        total = (
            self.w_bm25 + self.w_tfidf + self.w_title + self.w_phrase + self.w_semantic + self.w_term_overlap
        )
        if total <= 0.0:
            raise ValueError("Total weights must be positive.")
        self.w_bm25 /= total
        self.w_tfidf /= total
        self.w_title /= total
        self.w_phrase /= total
        self.w_semantic /= total
        self.w_term_overlap /= total


class SemanticHybridRankerV2(RankingStrategy):
    """
    Phase 18 Semantic Hybrid Ranker 2.0.
    
    Features:
    1. Clean Min-Max Score Normalization per query
    2. Explorable Score Components (BM25, TFIDF, Title, Phrase, Term Overlap, Semantic)
    3. Query-Aware Profile Overrides via QueryAnalyzer (exact_term, conceptual, question, etc.)
    4. Deterministic and Fully Configurable Weights
    """

    def __init__(
        self,
        semantic_retriever: Optional[SemanticRetriever] = None,
        config: Optional[SemanticHybridConfigV2] = None,
    ) -> None:
        self.config: SemanticHybridConfigV2 = config or SemanticHybridConfigV2()
        self.semantic_retriever: Optional[SemanticRetriever] = semantic_retriever
        self.bm25_ranker: BM25Ranker = BM25Ranker(k1=self.config.k1, b=self.config.b)
        self.tfidf_ranker: TFIDFRanker = TFIDFRanker()
        self.query_analyzer: QueryAnalyzer = QueryAnalyzer()

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        bm25_val = self.bm25_ranker.score_document(doc_id, matched_terms, index)
        tfidf_val = self.tfidf_ranker.score_document(doc_id, matched_terms, index)
        return (self.config.w_bm25 * bm25_val) + (self.config.w_tfidf * tfidf_val)

    def get_profile_for_query(self, raw_query: str) -> QueryTypeRankingProfile:
        """Determines ranking weight profile for raw query."""
        if not self.config.enable_query_aware_profiles or not raw_query.strip():
            return QueryTypeRankingProfile(
                w_bm25=self.config.w_bm25,
                w_tfidf=self.config.w_tfidf,
                w_title=self.config.w_title,
                w_phrase=self.config.w_phrase,
                w_semantic=self.config.w_semantic,
                w_term_overlap=self.config.w_term_overlap,
            )

        analysis = self.query_analyzer.analyze(raw_query)
        q_type = analysis.query_type

        if q_type in self.config.custom_profiles:
            return self.config.custom_profiles[q_type]
        elif q_type in DEFAULT_QUERY_PROFILES:
            return DEFAULT_QUERY_PROFILES[q_type]

        return DEFAULT_QUERY_PROFILES[QueryType.UNKNOWN.value]

    def score_batch(
        self,
        candidate_doc_ids: List[int],
        matched_terms_map: Dict[int, List[str]],
        index: InvertedIndex,
        doc_map: Dict[int, Document],
        raw_query: str = "",
    ) -> Dict[int, float]:
        if not candidate_doc_ids:
            return {}

        profile = self.get_profile_for_query(raw_query)

        # 1. Compute Semantic Scores
        semantic_scores: Dict[int, float] = {}
        if self.semantic_retriever is not None and raw_query.strip():
            all_sims = self.semantic_retriever.compute_similarity_all(raw_query)
            semantic_scores = {doc_id: all_sims.get(doc_id, 0.0) for doc_id in candidate_doc_ids}
        else:
            semantic_scores = {doc_id: 0.0 for doc_id in candidate_doc_ids}

        # 2. Compute Raw Component Signals
        bm25_raw: Dict[int, float] = {}
        tfidf_raw: Dict[int, float] = {}
        title_signals: Dict[int, float] = {}
        phrase_signals: Dict[int, float] = {}
        overlap_signals: Dict[int, float] = {}

        query_tokens = [t for t in raw_query.lower().split() if len(t) > 1]
        num_q_tokens = max(len(query_tokens), 1)

        for doc_id in candidate_doc_ids:
            matched_terms = matched_terms_map.get(doc_id, [])
            doc = doc_map.get(doc_id)

            bm25_raw[doc_id] = self.bm25_ranker.score_document(doc_id, matched_terms, index)
            tfidf_raw[doc_id] = self.tfidf_ranker.score_document(doc_id, matched_terms, index)
            title_signals[doc_id] = RankingSignalExtractor.extract_title_signal(doc, raw_query, matched_terms)
            phrase_signals[doc_id] = RankingSignalExtractor.extract_phrase_signal(doc, raw_query, index, doc_id)
            overlap_signals[doc_id] = min(len(matched_terms) / float(num_q_tokens), 1.0)

        # 3. Min-Max Score Normalization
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
        norm_semantic = min_max_norm(semantic_scores)

        # 4. Weighted Linear Score Fusion
        final_scores: Dict[int, float] = {}
        for doc_id in candidate_doc_ids:
            score = (
                (profile.w_bm25 * norm_bm25[doc_id])
                + (profile.w_tfidf * norm_tfidf[doc_id])
                + (profile.w_title * title_signals[doc_id])
                + (profile.w_phrase * phrase_signals[doc_id])
                + (profile.w_semantic * norm_semantic[doc_id])
                + (profile.w_term_overlap * overlap_signals[doc_id])
            )
            final_scores[doc_id] = score

        return final_scores
