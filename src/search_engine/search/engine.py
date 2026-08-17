from typing import List, Optional, Set, Union

from search_engine.boolean.ast import AndNode, ASTNode, NotNode, OrNode, PhraseNode, TermNode
from search_engine.boolean.evaluator import BooleanQueryEvaluator
from search_engine.boolean.parser import BooleanParser, BooleanSyntaxError
from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.query import Query
from search_engine.models.search_result import SearchResult
from search_engine.query.processor import QueryProcessor
from search_engine.query.union import union_posting_lists
from search_engine.search.field_boost import FieldBoostConfig, FieldBooster
from search_engine.search.ranking import BaselineRanker, RankerFactory
from search_engine.search.ranking_strategy import RankingStrategy
from search_engine.search.snippet import SnippetGenerator
from search_engine.storage.document_store import DocumentStore


def _extract_positive_terms(node: Optional[ASTNode]) -> List[str]:
    """Helper extracting positive terms from AST (skipping NOT children) for scoring/snippets."""
    if node is None:
        return []
    if isinstance(node, TermNode):
        return [node.term]
    elif isinstance(node, PhraseNode):
        return node.terms
    elif isinstance(node, AndNode) or isinstance(node, OrNode):
        return _extract_positive_terms(node.left) + _extract_positive_terms(node.right)
    elif isinstance(node, NotNode):
        return []
    return []


class SearchEngine:
    """
    Main Search Engine Query Execution Engine.
    
    Supports Multi-term Keyword Search, Boolean Queries, Phrase Queries,
    Pluggable Relevance Ranking Strategies (Baseline, TF-IDF, BM25),
    and Field Weighting & Metadata Boosting (Title, Category, Exact Title Match).
    """

    def __init__(
        self,
        index: InvertedIndex,
        doc_store: DocumentStore,
        query_processor: Optional[QueryProcessor] = None,
        snippet_generator: Optional[SnippetGenerator] = None,
        default_ranker: Union[str, RankingStrategy] = "baseline",
        field_booster: Optional[FieldBooster] = None,
    ) -> None:
        self.index: InvertedIndex = index
        self.doc_store: DocumentStore = doc_store
        self.query_processor: QueryProcessor = (
            query_processor if query_processor is not None else QueryProcessor()
        )
        self.snippet_generator: SnippetGenerator = (
            snippet_generator if snippet_generator is not None else SnippetGenerator()
        )
        self.boolean_parser: BooleanParser = BooleanParser(query_processor=self.query_processor)
        self.boolean_evaluator: BooleanQueryEvaluator = BooleanQueryEvaluator(index=self.index)
        self.default_ranker: RankingStrategy = RankerFactory.get_ranker(default_ranker)
        self.field_booster: Optional[FieldBooster] = field_booster

    def _is_boolean_or_phrase_query(self, query_text: str) -> bool:
        """Determines if query text contains Boolean operators, parentheses, or phrase quotes."""
        tokens = query_text.upper().split()
        ops = {"AND", "OR", "NOT"}
        if any(tok in ops for tok in tokens) or "(" in query_text or ")" in query_text or '"' in query_text:
            return True
        return False

    def search(
        self,
        query_text: str,
        top_k: int = 10,
        ranker: Optional[Union[str, RankingStrategy]] = None,
        enable_field_boosting: bool = False,
        field_booster: Optional[FieldBooster] = None,
    ) -> List[SearchResult]:
        """
        Main search API. Auto-detects Boolean/Phrase queries or falls back to multi-term keyword search.
        
        Args:
            query_text (str): Query string.
            top_k (int): Maximum number of top results to return.
            ranker (Optional[Union[str, RankingStrategy]]): Ranker name ('baseline', 'tfidf', 'bm25', 'bm25+boost') or RankingStrategy instance.
            enable_field_boosting (bool): Enables Field Weighting & Metadata Boosting if True.
            field_booster (Optional[FieldBooster]): Custom FieldBooster instance.
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return []

        # Check if ranker name contains '+boost' suffix (e.g. 'bm25+boost')
        boost_enabled = enable_field_boosting
        ranker_input = ranker

        if isinstance(ranker_input, str) and ranker_input.lower().endswith("+boost"):
            boost_enabled = True
            ranker_input = ranker_input[:-6].strip()

        active_ranker = (
            RankerFactory.get_ranker(ranker_input) if ranker_input is not None else self.default_ranker
        )

        active_booster = field_booster or self.field_booster
        if boost_enabled and active_booster is None:
            active_booster = FieldBooster()

        if self._is_boolean_or_phrase_query(query_text):
            try:
                return self.search_boolean(
                    query_text, top_k=top_k, ranker=active_ranker, field_booster=active_booster
                )
            except BooleanSyntaxError:
                # Fallback to standard search if parse fails
                pass

        return self._search_standard(
            query_text, top_k=top_k, ranker=active_ranker, field_booster=active_booster
        )

    def search_boolean(
        self,
        query_text: str,
        top_k: int = 10,
        ranker: Optional[Union[str, RankingStrategy]] = None,
        field_booster: Optional[FieldBooster] = None,
    ) -> List[SearchResult]:
        """
        Executes a Boolean or Phrase search query using Lexer -> Parser -> AST -> Evaluator -> RankingStrategy -> FieldBooster.
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return []

        active_ranker = (
            RankerFactory.get_ranker(ranker) if ranker is not None else self.default_ranker
        )

        ast = self.boolean_parser.parse(query_text)
        if ast is None:
            return []

        matching_doc_ids = self.boolean_evaluator.evaluate(ast)
        if not matching_doc_ids:
            return []

        positive_terms = _extract_positive_terms(ast)
        unique_pos_terms = list(dict.fromkeys(positive_terms))

        results: List[SearchResult] = []
        for doc_id in matching_doc_ids:
            doc = self.doc_store.get(doc_id)
            matched_terms = [
                t for t in unique_pos_terms
                if self.index.contains(t) and self.index.get_postings(t).contains(doc_id)
            ]

            base_score = active_ranker.score_document(doc_id, matched_terms, self.index)
            if base_score == 0.0:
                base_score = 1.0  # Base score for docs matched via NOT queries

            if field_booster and doc:
                final_score = field_booster.apply_boost(base_score, doc, matched_terms, query_text)
            else:
                final_score = base_score

            title = doc.title if doc else f"Document #{doc_id}"
            snippet = (
                self.snippet_generator.generate(doc.content, matched_terms) if doc else ""
            )
            metadata = doc.metadata if doc else {}

            results.append(
                SearchResult(
                    doc_id=doc_id,
                    score=final_score,
                    matched_terms=matched_terms,
                    title=title,
                    snippet=snippet,
                    metadata=metadata,
                )
            )

        results.sort(key=lambda r: (-r.score, r.doc_id))
        return results[:top_k]

    def _search_standard(
        self,
        query_text: str,
        top_k: int = 10,
        ranker: Optional[Union[str, RankingStrategy]] = None,
        field_booster: Optional[FieldBooster] = None,
    ) -> List[SearchResult]:
        """Phase 5 Standard Keyword Search with Ranker Strategy and Field Booster."""
        active_ranker = (
            RankerFactory.get_ranker(ranker) if ranker is not None else self.default_ranker
        )

        query: Query = self.query_processor.process(query_text)
        if query.is_empty:
            return []

        unique_terms = query.unique_terms
        term_postings = {}
        for term in unique_terms:
            if self.index.contains(term):
                term_postings[term] = self.index.get_postings(term)

        if not term_postings:
            return []

        doc_matches = union_posting_lists(term_postings)
        results: List[SearchResult] = []

        for doc_id, match_info in doc_matches.items():
            matched_terms = match_info["matched_terms"]
            base_score = active_ranker.score_document(doc_id, matched_terms, self.index)

            doc = self.doc_store.get(doc_id)

            if field_booster and doc:
                final_score = field_booster.apply_boost(base_score, doc, matched_terms, query_text)
            else:
                final_score = base_score

            title = doc.title if doc else f"Document #{doc_id}"
            snippet = (
                self.snippet_generator.generate(doc.content, matched_terms) if doc else ""
            )
            metadata = doc.metadata if doc else {}

            results.append(
                SearchResult(
                    doc_id=doc_id,
                    score=final_score,
                    matched_terms=matched_terms,
                    title=title,
                    snippet=snippet,
                    metadata=metadata,
                )
            )

        results.sort(key=lambda r: (-r.score, r.doc_id))
        return results[:top_k]
