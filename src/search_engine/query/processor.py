from typing import Optional

from search_engine.models.query import Query
from search_engine.pipeline.normalizer import NormalizerPipeline
from search_engine.pipeline.tokenizer import BaseTokenizer, RegexTokenizer


class QueryProcessor:
    """
    Processes raw query strings into normalized Query objects.
    
    Guarantees that Query normalization uses the EXACT SAME Tokenizer and NormalizerPipeline
    as document indexing, ensuring query terms match index terms perfectly.
    """

    def __init__(
        self,
        tokenizer: Optional[BaseTokenizer] = None,
        normalizer: Optional[NormalizerPipeline] = None,
    ) -> None:
        self.tokenizer: BaseTokenizer = tokenizer if tokenizer is not None else RegexTokenizer()
        self.normalizer: NormalizerPipeline = (
            normalizer if normalizer is not None else NormalizerPipeline.create_default_pipeline()
        )

    def process(self, raw_query: str) -> Query:
        """
        Processes a raw input string into a Query object.
        
        If raw_query is empty, whitespace, or contains no valid terms after normalization,
        returns a Query with an empty terms list.
        """
        if not raw_query or not isinstance(raw_query, str) or not raw_query.strip():
            return Query(raw_text="" if raw_query is None else str(raw_query), terms=[])

        # 1. Tokenize raw query
        raw_tokens = self.tokenizer.tokenize(raw_query)

        # 2. Apply same NormalizerPipeline as Document indexing
        norm_tokens = self.normalizer.process(raw_tokens)

        # 3. Extract normalized terms
        terms = [token.text for token in norm_tokens]

        return Query(raw_text=raw_query, terms=terms)
