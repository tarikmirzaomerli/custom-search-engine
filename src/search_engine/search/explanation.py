from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ResultExplanation:
    """
    Mathematical and human-readable explanation of why a document matched a search query.
    """
    semantic_similarity: Optional[float] = None
    bm25_score: Optional[float] = None
    tfidf_score: Optional[float] = None
    title_match: bool = False
    phrase_match: bool = False
    matched_terms: List[str] = field(default_factory=list)
    reason: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "semantic_similarity": round(self.semantic_similarity, 4) if self.semantic_similarity is not None else None,
            "bm25_score": round(self.bm25_score, 4) if self.bm25_score is not None else None,
            "tfidf_score": round(self.tfidf_score, 4) if self.tfidf_score is not None else None,
            "title_match": self.title_match,
            "phrase_match": self.phrase_match,
            "matched_terms": self.matched_terms,
            "reason": self.reason,
        }


class ResultExplainer:
    """
    Generates deterministic, score-grounded explanations for search results.
    Does NOT alter search ranking. Runs purely post-retrieval.
    """

    def explain(
        self,
        query: str,
        title: str,
        snippet: str,
        matched_terms: List[str],
        score: float,
        ranker_name: str,
        semantic_sim: Optional[float] = None,
        bm25_score: Optional[float] = None,
        tfidf_score: Optional[float] = None,
    ) -> ResultExplanation:
        clean_q = query.lower().strip()
        clean_title = title.lower().strip()

        # Check title match
        q_tokens = [t for t in clean_q.split() if len(t) > 2]
        title_match = any(t in clean_title for t in q_tokens) if q_tokens else False

        # Check phrase match
        phrase_match = clean_q in clean_title or clean_q in snippet.lower()

        # Build clean reason string
        reasons: List[str] = []
        if semantic_sim is not None and semantic_sim >= 0.4:
            reasons.append("Strong semantic match")
        if title_match:
            reasons.append("Title match")
        if phrase_match:
            reasons.append("Exact phrase match")
        if matched_terms:
            reasons.append(f"Query terms ({', '.join(matched_terms[:3])})")

        if not reasons:
            reason_text = f"Matched via {ranker_name} relevance scoring."
        else:
            reason_text = " • ".join(reasons)

        return ResultExplanation(
            semantic_similarity=semantic_sim,
            bm25_score=bm25_score,
            tfidf_score=tfidf_score,
            title_match=title_match,
            phrase_match=phrase_match,
            matched_terms=matched_terms,
            reason=reason_text,
        )
