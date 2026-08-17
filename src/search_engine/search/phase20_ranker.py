from dataclasses import dataclass, field
import math
from typing import Any, Dict, List, Optional, Tuple, Union

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.pipeline.normalizer import turkish_lowercase
from search_engine.query.normalizer import QueryNormalizer
from search_engine.query.understanding import QueryAnalysis, QueryAnalyzer, QueryType
from search_engine.search.field_boost import FieldBooster
from search_engine.search.ranking import BM25Ranker, RankingStrategy, TFIDFRanker
from search_engine.search.signals import RankingSignalExtractor


@dataclass
class Phase20Config:
    """
    Configuration parameters for Phase 20 Search Quality & Adaptive Reranking.
    """
    rerank_k: int = 20
    disagreement_threshold: float = 0.30
    min_semantic_confidence: float = 0.65
    title_boost_cap: float = 1.50
    # Base weight bounds
    min_semantic_weight: float = 0.50
    max_semantic_weight: float = 0.85


@dataclass
class QueryTypeProfile20:
    name: str
    w_bm25: float
    w_tfidf: float
    w_title: float
    w_phrase: float
    w_semantic: float
    w_overlap: float

    def __post_init__(self) -> None:
        total = (
            self.w_bm25
            + self.w_tfidf
            + self.w_title
            + self.w_phrase
            + self.w_semantic
            + self.w_overlap
        )
        if total > 0 and not math.isclose(total, 1.0, abs_tol=1e-5):
            self.w_bm25 /= total
            self.w_tfidf /= total
            self.w_title /= total
            self.w_phrase /= total
            self.w_semantic /= total
            self.w_overlap /= total


DEFAULT_PHASE20_PROFILES: Dict[QueryType, QueryTypeProfile20] = {
    QueryType.EXACT_TERM: QueryTypeProfile20(
        name="exact_term",
        w_bm25=0.25,
        w_tfidf=0.15,
        w_title=0.20,
        w_phrase=0.15,
        w_semantic=0.15,
        w_overlap=0.10,
    ),
    QueryType.CONCEPTUAL: QueryTypeProfile20(
        name="conceptual",
        w_bm25=0.08,
        w_tfidf=0.05,
        w_title=0.10,
        w_phrase=0.05,
        w_semantic=0.67,
        w_overlap=0.05,
    ),
    QueryType.QUESTION: QueryTypeProfile20(
        name="question",
        w_bm25=0.05,
        w_tfidf=0.05,
        w_title=0.08,
        w_phrase=0.05,
        w_semantic=0.72,
        w_overlap=0.05,
    ),
    QueryType.COMPARISON: QueryTypeProfile20(
        name="comparison",
        w_bm25=0.10,
        w_tfidf=0.05,
        w_title=0.10,
        w_phrase=0.05,
        w_semantic=0.65,
        w_overlap=0.05,
    ),
    QueryType.DEFINITION: QueryTypeProfile20(
        name="definition",
        w_bm25=0.12,
        w_tfidf=0.08,
        w_title=0.15,
        w_phrase=0.10,
        w_semantic=0.50,
        w_overlap=0.05,
    ),
    QueryType.BROAD: QueryTypeProfile20(
        name="broad",
        w_bm25=0.10,
        w_tfidf=0.05,
        w_title=0.12,
        w_phrase=0.05,
        w_semantic=0.63,
        w_overlap=0.05,
    ),
    QueryType.UNKNOWN: QueryTypeProfile20(
        name="unknown",
        w_bm25=0.12,
        w_tfidf=0.08,
        w_title=0.12,
        w_phrase=0.05,
        w_semantic=0.58,
        w_overlap=0.05,
    ),
}


class Phase20AdaptiveRanker(RankingStrategy):
    """
    Phase 20 Search Quality 2.0 Adaptive Ranker & Reranker.
    Integrates query feature extraction, semantic/lexical disagreement detection,
    adaptive signal weighting, and top-K reranking.
    """

    def __init__(
        self,
        config: Optional[Phase20Config] = None,
        query_analyzer: Optional[QueryAnalyzer] = None,
        profiles: Optional[Dict[QueryType, QueryTypeProfile20]] = None,
    ) -> None:
        self.config = config or Phase20Config()
        self.query_analyzer = query_analyzer or QueryAnalyzer()
        self.profiles = profiles or DEFAULT_PHASE20_PROFILES
        self.bm25_ranker = BM25Ranker()
        self.tfidf_ranker = TFIDFRanker()
        self.semantic_retriever = None

    def get_name(self) -> str:
        return "phase20_ranker"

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
        q_type = analysis.query_type if analysis else QueryType.UNKNOWN

        profile = self.profiles.get(q_type, self.profiles[QueryType.UNKNOWN])

        # 1. Primary Component Scores
        bm25_scores: Dict[int, float] = {}
        tfidf_scores: Dict[int, float] = {}
        for did in candidate_doc_ids:
            m_terms = matched_terms_map.get(did, [])
            bm25_scores[did] = self.bm25_ranker.score_document(did, m_terms, index)
            tfidf_scores[did] = self.tfidf_ranker.score_document(did, m_terms, index)

        semantic_scores: Dict[int, float] = {}
        if self.semantic_retriever and query_text.strip():
            try:
                all_sims = self.semantic_retriever.compute_similarity_all(query_text)
                semantic_scores = {did: all_sims.get(did, 0.0) for did in candidate_doc_ids}
            except Exception:
                semantic_scores = {did: 0.0 for did in candidate_doc_ids}

        # Extract explicit signals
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

        # 2. Score Normalization
        norm_bm25 = self._min_max_normalize(bm25_scores)
        norm_tfidf = self._min_max_normalize(tfidf_scores)
        norm_semantic = self._min_max_normalize(semantic_scores) if semantic_scores else {did: 0.0 for did in candidate_doc_ids}

        # 3. Disagreement & Feature Adaptive Weight Adjustment
        w_bm25 = profile.w_bm25
        w_tfidf = profile.w_tfidf
        w_title = profile.w_title
        w_phrase = profile.w_phrase
        w_semantic = profile.w_semantic
        w_overlap = profile.w_overlap

        if norm_semantic:
            top_sem_doc = max(norm_semantic.keys(), key=lambda k: norm_semantic[k]) if norm_semantic else None
            top_lex_doc = max(norm_bm25.keys(), key=lambda k: norm_bm25[k]) if norm_bm25 else None
            sem_confidence = norm_semantic.get(top_sem_doc, 0.0) if top_sem_doc else 0.0

            # Disagreement check
            is_disagreement = (top_sem_doc != top_lex_doc) and sem_confidence > 0.40

            if is_disagreement:
                if sem_confidence >= self.config.min_semantic_confidence:
                    # Boost semantic weight when semantic confidence is high despite disagreement
                    w_semantic = min(self.config.max_semantic_weight, w_semantic + 0.10)
                else:
                    # Increase title and phrase weights as tie-breakers during ambiguity
                    w_title += 0.05
                    w_phrase += 0.05

        # Re-normalize active weights
        w_tot = w_bm25 + w_tfidf + w_title + w_phrase + w_semantic + w_overlap
        if w_tot > 0:
            w_bm25 /= w_tot
            w_tfidf /= w_tot
            w_title /= w_tot
            w_phrase /= w_tot
            w_semantic /= w_tot
            w_overlap /= w_tot

        # 4. Stage 1 Scoring
        stage1_scores: Dict[int, float] = {}
        for did in candidate_doc_ids:
            score_val = (
                w_bm25 * norm_bm25.get(did, 0.0)
                + w_tfidf * norm_tfidf.get(did, 0.0)
                + w_title * title_signals.get(did, 0.0)
                + w_phrase * phrase_signals.get(did, 0.0)
                + w_semantic * norm_semantic.get(did, 0.0)
                + w_overlap * overlap_signals.get(did, 0.0)
            )
            stage1_scores[did] = round(score_val, 6)

        # 5. Stage 2 Reranking on Top-K Candidates
        rerank_k = min(self.config.rerank_k, len(candidate_doc_ids))
        sorted_cand = sorted(candidate_doc_ids, key=lambda d: stage1_scores[d], reverse=True)
        top_k_ids = sorted_cand[:rerank_k]
        rest_ids = sorted_cand[rerank_k:]

        final_scores: Dict[int, float] = {}
        for did in top_k_ids:
            # Fine-grained top-K reranking logic
            base_s = stage1_scores[did]
            # Exact title match bonus
            t_sig = title_signals.get(did, 0.0)
            p_sig = phrase_signals.get(did, 0.0)
            bonus = 0.0
            if t_sig == 1.0:
                bonus += 0.08
            elif t_sig >= 0.85:
                bonus += 0.04
            if p_sig == 1.0:
                bonus += 0.05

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
