from dataclasses import dataclass, field
import math
from typing import Any, Dict, List, Optional, Tuple, Union

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.pipeline.normalizer import turkish_lowercase
from search_engine.query.normalizer import QueryNormalizer
from search_engine.query.understanding import QueryAnalysis, QueryAnalyzer, QueryType
from search_engine.search.ranking import BM25Ranker, RankingStrategy, TFIDFRanker
from search_engine.search.signals import RankingSignalExtractor


@dataclass
class QualityRankerConfig:
    """
    Configuration parameters for QualityAdaptiveRanker.
    """
    rerank_k: int = 20
    min_semantic_weight: float = 0.70
    max_semantic_weight: float = 0.95
    exact_title_bonus: float = 0.04
    title_phrase_bonus: float = 0.02
    content_phrase_bonus: float = 0.015
    overlap_weight: float = 0.05
    bm25_weight: float = 0.05
    enable_adaptive_fallback: bool = True


@dataclass
class QualityQueryProfile:
    name: str
    w_semantic: float
    w_bm25: float
    w_tfidf: float
    w_title: float
    w_phrase: float
    w_overlap: float

    def __post_init__(self) -> None:
        total = (
            self.w_semantic
            + self.w_bm25
            + self.w_tfidf
            + self.w_title
            + self.w_phrase
            + self.w_overlap
        )
        if total > 0 and not math.isclose(total, 1.0, abs_tol=1e-5):
            self.w_semantic /= total
            self.w_bm25 /= total
            self.w_tfidf /= total
            self.w_title /= total
            self.w_phrase /= total
            self.w_overlap /= total


DEFAULT_QUALITY_PROFILES: Dict[str, QualityQueryProfile] = {
    QueryType.EXACT_TERM.value: QualityQueryProfile(
        name="exact_term",
        w_semantic=0.55,
        w_bm25=0.15,
        w_tfidf=0.10,
        w_title=0.10,
        w_phrase=0.05,
        w_overlap=0.05,
    ),
    QueryType.CONCEPTUAL.value: QualityQueryProfile(
        name="conceptual",
        w_semantic=0.85,
        w_bm25=0.04,
        w_tfidf=0.02,
        w_title=0.04,
        w_phrase=0.03,
        w_overlap=0.02,
    ),
    QueryType.QUESTION.value: QualityQueryProfile(
        name="question",
        w_semantic=0.88,
        w_bm25=0.03,
        w_tfidf=0.02,
        w_title=0.03,
        w_phrase=0.02,
        w_overlap=0.02,
    ),
    QueryType.COMPARISON.value: QualityQueryProfile(
        name="comparison",
        w_semantic=0.82,
        w_bm25=0.05,
        w_tfidf=0.03,
        w_title=0.05,
        w_phrase=0.03,
        w_overlap=0.02,
    ),
    QueryType.DEFINITION.value: QualityQueryProfile(
        name="definition",
        w_semantic=0.80,
        w_bm25=0.05,
        w_tfidf=0.03,
        w_title=0.06,
        w_phrase=0.04,
        w_overlap=0.02,
    ),
    QueryType.BROAD.value: QualityQueryProfile(
        name="broad",
        w_semantic=0.86,
        w_bm25=0.04,
        w_tfidf=0.02,
        w_title=0.04,
        w_phrase=0.02,
        w_overlap=0.02,
    ),
    QueryType.UNKNOWN.value: QualityQueryProfile(
        name="unknown",
        w_semantic=0.85,
        w_bm25=0.04,
        w_tfidf=0.03,
        w_title=0.04,
        w_phrase=0.02,
        w_overlap=0.02,
    ),
}


class QualityAdaptiveRanker(RankingStrategy):
    """
    Phase 21 Search Quality & Benchmark-Driven Adaptive Ranker.
    Anchors on dense semantic cosine similarity while selectively integrating
    query-type specific lexical, phrase, and title signals without degrading P@1 or MRR.
    """

    def __init__(
        self,
        config: Optional[QualityRankerConfig] = None,
        query_analyzer: Optional[QueryAnalyzer] = None,
        profiles: Optional[Dict[str, QualityQueryProfile]] = None,
    ) -> None:
        self.config = config or QualityRankerConfig()
        self.query_analyzer = query_analyzer or QueryAnalyzer()
        self.profiles = profiles or DEFAULT_QUALITY_PROFILES
        self.bm25_ranker = BM25Ranker()
        self.tfidf_ranker = TFIDFRanker()
        self.semantic_retriever = None

    def get_name(self) -> str:
        return "quality_adaptive_ranker"

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        return self.score(doc_id, matched_terms, index)

    def score(
        self,
        doc_id: int,
        matched_terms: List[str],
        index: InvertedIndex,
        doc: Optional[Document] = None,
        raw_query: Optional[str] = None,
    ) -> float:
        if doc_id <= 0 or not index:
            return 0.0
        doc_map = {doc_id: doc} if doc else {}
        matched_map = {doc_id: matched_terms}
        res = self.score_batch([doc_id], matched_map, index, doc_map, raw_query)
        return res.get(doc_id, 0.0)

    def score_batch(
        self,
        candidate_doc_ids: List[int],
        matched_terms_map: Dict[int, List[str]],
        index: InvertedIndex,
        doc_map: Dict[int, Document],
        raw_query: Optional[str] = None,
    ) -> Dict[int, float]:
        if not candidate_doc_ids:
            return {}

        query_text = raw_query or ""
        analysis = self.query_analyzer.analyze(query_text) if query_text else None
        q_type_str = (
            str(analysis.query_type.value)
            if (analysis and hasattr(analysis.query_type, "value"))
            else str(analysis.query_type) if analysis else QueryType.UNKNOWN.value
        )

        profile = self.profiles.get(q_type_str, self.profiles[QueryType.UNKNOWN.value])

        # 1. Direct Dense Semantic Similarity (Anchored metric in [0, 1])
        semantic_scores: Dict[int, float] = {}
        if self.semantic_retriever and query_text.strip():
            try:
                all_sims = self.semantic_retriever.compute_similarity_all(query_text)
                semantic_scores = {did: float(all_sims.get(did, 0.0)) for did in candidate_doc_ids}
            except Exception:
                semantic_scores = {did: 0.0 for did in candidate_doc_ids}
        else:
            semantic_scores = {did: 0.0 for did in candidate_doc_ids}

        # 2. Raw Lexical Scores
        bm25_raw: Dict[int, float] = {}
        tfidf_raw: Dict[int, float] = {}
        for did in candidate_doc_ids:
            m_terms = matched_terms_map.get(did, [])
            bm25_raw[did] = self.bm25_ranker.score_document(did, m_terms, index)
            tfidf_raw[did] = self.tfidf_ranker.score_document(did, m_terms, index)

        # 3. Explicit Signals (Title, Phrase, Overlap)
        title_signals: Dict[int, float] = {}
        phrase_signals: Dict[int, float] = {}
        overlap_signals: Dict[int, float] = {}

        query_terms = QueryNormalizer.normalize(query_text).split() if query_text else []
        n_qterms = max(1, len(query_terms))

        for did in candidate_doc_ids:
            doc = doc_map.get(did)
            m_terms = matched_terms_map.get(did, [])
            title_signals[did] = RankingSignalExtractor.extract_title_signal(doc, query_text, m_terms)
            phrase_signals[did] = RankingSignalExtractor.extract_phrase_signal(doc, query_text, index, did)
            overlap_signals[did] = min(1.0, len(m_terms) / float(n_qterms))

        # 4. Normalization for auxiliary signals
        norm_bm25 = self._min_max_normalize(bm25_raw)
        norm_tfidf = self._min_max_normalize(tfidf_raw)

        # 5. Intent-Adaptive Weight Allocation
        w_sem = profile.w_semantic
        w_bm25 = profile.w_bm25
        w_tfidf = profile.w_tfidf
        w_title = profile.w_title
        w_phrase = profile.w_phrase
        w_overlap = profile.w_overlap

        # Stage 1 Score computation
        stage1_scores: Dict[int, float] = {}
        for did in candidate_doc_ids:
            s_sem = semantic_scores.get(did, 0.0)
            s_bm25 = norm_bm25.get(did, 0.0)
            s_tfidf = norm_tfidf.get(did, 0.0)
            s_title = title_signals.get(did, 0.0)
            s_phrase = phrase_signals.get(did, 0.0)
            s_overlap = overlap_signals.get(did, 0.0)

            score_val = (
                w_sem * s_sem
                + w_bm25 * s_bm25
                + w_tfidf * s_tfidf
                + w_title * s_title
                + w_phrase * s_phrase
                + w_overlap * s_overlap
            )
            stage1_scores[did] = round(score_val, 6)

        # Stage 2 Safe Reranking (Refines Top-K candidate ordering)
        rerank_k = min(self.config.rerank_k, len(candidate_doc_ids))
        sorted_cand = sorted(candidate_doc_ids, key=lambda d: (-stage1_scores[d], d))
        top_k_ids = sorted_cand[:rerank_k]
        rest_ids = sorted_cand[rerank_k:]

        final_scores: Dict[int, float] = {}
        for did in top_k_ids:
            base_s = stage1_scores[did]
            t_sig = title_signals.get(did, 0.0)
            p_sig = phrase_signals.get(did, 0.0)

            bonus = 0.0
            if t_sig == 1.0:
                bonus += self.config.exact_title_bonus
            elif t_sig >= 0.85:
                bonus += self.config.title_phrase_bonus
            if p_sig == 1.0:
                bonus += self.config.content_phrase_bonus

            final_scores[did] = round(base_s + bonus, 6)

        for did in rest_ids:
            final_scores[did] = stage1_scores[did]

        return final_scores

    def _min_max_normalize(self, scores: Dict[int, float]) -> Dict[int, float]:
        if not scores:
            return {}
        vals = list(scores.values())
        min_v = min(vals)
        max_v = max(vals)
        rng = max_v - min_v
        if rng <= 1e-9:
            return {k: (1.0 if max_v > 0 else 0.0) for k in scores}
        return {k: (v - min_v) / rng for k, v in scores.items()}
