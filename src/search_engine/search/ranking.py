from typing import Dict, List

from search_engine.index.inverted_index import InvertedIndex


class BaselineRanker:
    """
    Phase 5 Baseline Ranking Engine.
    
    Computes a baseline relevance score for a document as the sum of term frequencies (TF)
    across all matched query terms:
      score(doc) = sum(TF(term, doc) for term in matched_query_terms)
    
    Note: TF-IDF and BM25 ranking algorithms will replace/extend this in Phase 7 & Phase 10.
    """

    @staticmethod
    def score_document(doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        """
        Calculates baseline TF score for a given doc_id over a set of matched terms.
        """
        score = 0.0
        for term in matched_terms:
            posting_list = index.get_postings(term)
            posting = posting_list.get(doc_id)
            if posting:
                score += float(posting.term_frequency)
        return score
