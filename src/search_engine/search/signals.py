from typing import List, Optional
from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.pipeline.normalizer import turkish_lowercase
from search_engine.query.normalizer import QueryNormalizer


class RankingSignalExtractor:
    """
    Extracts explicit, deterministic ranking signals (Title Match Signal, Phrase Match Signal)
    from documents and queries.
    """

    @staticmethod
    def extract_title_signal(doc: Optional[Document], query_text: str, matched_terms: List[str]) -> float:
        """
        Calculates a normalized Title Match Signal (0.0 to 1.0).
        - 1.0 for exact title match
        - 0.8 for exact multi-term phrase inside title
        - ratio of matched query terms present in title otherwise
        """
        if not doc or not doc.title or not query_text:
            return 0.0

        norm_query = QueryNormalizer.normalize(query_text)
        norm_title = QueryNormalizer.normalize(doc.title)

        if not norm_query or not norm_title:
            return 0.0

        if norm_query == norm_title:
            return 1.0

        if len(norm_query.split()) > 1 and norm_query in norm_title:
            return 0.85

        title_words = set(norm_title.split())
        query_terms = list(dict.fromkeys(matched_terms)) if matched_terms else norm_query.split()

        if not query_terms:
            return 0.0

        title_matches = sum(1 for t in query_terms if turkish_lowercase(t) in title_words or turkish_lowercase(t) in norm_title)
        return min(1.0, title_matches / float(len(query_terms)))

    @staticmethod
    def extract_phrase_signal(
        doc: Optional[Document], query_text: str, index: Optional[InvertedIndex] = None, doc_id: int = 0
    ) -> float:
        """
        Calculates a normalized Phrase Match Signal (0.0 to 1.0).
        Checks if the exact multi-term query sequence appears in document content or title.
        """
        if not doc or not doc.content or not query_text:
            return 0.0

        norm_query = QueryNormalizer.normalize(query_text)
        query_words = norm_query.split()

        if len(query_words) <= 1:
            return 0.0

        norm_content = QueryNormalizer.normalize(doc.content)
        norm_title = QueryNormalizer.normalize(doc.title) if doc.title else ""

        if norm_query in norm_title:
            return 1.0

        if norm_query in norm_content:
            return 0.75

        return 0.0
