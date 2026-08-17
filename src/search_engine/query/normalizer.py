import re
import unicodedata
from search_engine.pipeline.normalizer import turkish_lowercase


class QueryNormalizer:
    """
    Deterministic, clean query normalization engine.
    
    Applies standard NLP preprocessing steps without non-deterministic LLMs or external model dependencies:
    1. Unicode NFKC Normalization
    2. Turkish-aware lowercasing
    3. Punctuation & hyphen normalization (replaces hyphens and punctuation with spaces)
    4. Duplicate whitespace collapse
    5. Clean string trimming
    
    Example:
        "  Binary-Search   Algorithm!!! " -> "binary search algorithm"
    """

    @staticmethod
    def normalize(query_text: str) -> str:
        if not query_text or not isinstance(query_text, str):
            return ""

        # 1. Unicode NFKC normalization
        normalized = unicodedata.normalize("NFKC", query_text)

        # 2. Turkish-aware lowercasing
        lowered = turkish_lowercase(normalized)

        # 3. Replace hyphens, underscores, and punctuation with spaces (preserve quotes for phrase queries)
        cleaned = re.sub(r"[^\w\s\"]", " ", lowered)

        # 4. Replace underscores and hyphens explicitly
        cleaned = cleaned.replace("_", " ").replace("-", " ")

        # 5. Collapse multiple spaces while preserving quotes if present
        collapsed = re.sub(r"\s+", " ", cleaned).strip()

        return collapsed
