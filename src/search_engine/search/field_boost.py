from dataclasses import dataclass
from typing import List, Optional

from search_engine.models.document import Document
from search_engine.pipeline.normalizer import turkish_lowercase


@dataclass
class FieldBoostConfig:
    """
    Configuration parameters for Field Weighting and Metadata Boosting.
    
    Attributes:
        title_boost (float): Multiplier factor for query terms matching the document title.
        category_boost (float): Multiplier factor for query terms matching document category metadata.
        exact_title_match_boost (float): Bonus factor when the entire query matches document title exactly.
        exact_title_phrase_boost (float): Bonus factor when a query phrase occurs inside the document title.
        max_boost_cap (Optional[float]): Upper cap on total multiplicative boost factor.
        mode (str): Boosting mode - 'multiplicative' (default) or 'additive'.
    """
    title_boost: float = 2.0
    category_boost: float = 1.5
    exact_title_match_boost: float = 5.0
    exact_title_phrase_boost: float = 3.0
    max_boost_cap: Optional[float] = None
    mode: str = "multiplicative"

    def __post_init__(self) -> None:
        if self.title_boost < 0.0 or self.category_boost < 0.0:
            raise ValueError("Boost factors must be non-negative floats.")
        if self.mode.lower() not in {"multiplicative", "additive"}:
            raise ValueError("mode must be 'multiplicative' or 'additive'.")


class FieldBooster:
    """
    Field Weighting and Metadata Boosting Engine.
    
    Calculates relevance score boosts for document fields (Title, Category, Tags, Author)
    decoupled from the underlying Base Ranker (BM25 / TF-IDF / Baseline).
    """

    def __init__(self, config: Optional[FieldBoostConfig] = None) -> None:
        self.config: FieldBoostConfig = config if config is not None else FieldBoostConfig()

    def compute_boost(self, doc: Document, matched_terms: List[str], raw_query: str = "") -> float:
        """
        Computes total field boost factor for a given document and query.
        """
        if not doc or not matched_terms:
            return 1.0 if self.config.mode == "multiplicative" else 0.0

        raw_query_norm = turkish_lowercase(raw_query.strip()) if raw_query else ""
        doc_title_norm = turkish_lowercase(doc.title.strip()) if doc.title else ""

        doc_category = ""
        if doc.metadata and isinstance(doc.metadata, dict):
            cat_val = doc.metadata.get("category", "")
            if isinstance(cat_val, str):
                doc_category = turkish_lowercase(cat_val.strip())

        factor = 0.0

        # 1. Title Match Checks (Exact Match vs Phrase Match)
        if raw_query_norm and doc_title_norm:
            if raw_query_norm == doc_title_norm:
                factor += self.config.exact_title_match_boost
            elif len(raw_query_norm.split()) > 1 and raw_query_norm in doc_title_norm:
                factor += self.config.exact_title_phrase_boost

        # 2. Individual Term Matches in Title and Category
        unique_matched = list(dict.fromkeys(matched_terms))
        title_words = set(doc_title_norm.split())

        for term in unique_matched:
            norm_t = turkish_lowercase(term.strip())
            # Title term match
            if norm_t in title_words or norm_t in doc_title_norm:
                factor += self.config.title_boost
            # Category match
            if doc_category and (norm_t in doc_category.split() or norm_t in doc_category):
                factor += self.config.category_boost

        if self.config.mode == "multiplicative":
            total = 1.0 + factor
            if self.config.max_boost_cap is not None:
                total = min(total, self.config.max_boost_cap)
            return total
        else:
            return factor

    def apply_boost(self, base_score: float, doc: Document, matched_terms: List[str], raw_query: str = "") -> float:
        """
        Applies field boosting to a base relevance score (BM25 / TF-IDF / Baseline).
        """
        boost_val = self.compute_boost(doc, matched_terms, raw_query)
        if self.config.mode == "multiplicative":
            return base_score * boost_val
        else:
            return base_score + boost_val
