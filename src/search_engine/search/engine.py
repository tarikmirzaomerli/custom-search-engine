from typing import List, Optional, Set

from search_engine.boolean.ast import AndNode, ASTNode, NotNode, OrNode, TermNode
from search_engine.boolean.evaluator import BooleanQueryEvaluator
from search_engine.boolean.parser import BooleanParser, BooleanSyntaxError
from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.query import Query
from search_engine.models.search_result import SearchResult
from search_engine.query.processor import QueryProcessor
from search_engine.query.union import union_posting_lists
from search_engine.search.ranking import BaselineRanker
from search_engine.search.snippet import SnippetGenerator
from search_engine.storage.document_store import DocumentStore


def _extract_positive_terms(node: Optional[ASTNode]) -> List[str]:
    """Helper extracting positive terms from AST (skipping NOT children) for scoring/snippets."""
    if node is None:
        return []
    if isinstance(node, TermNode):
        return [node.term]
    elif isinstance(node, AndNode) or isinstance(node, OrNode):
        return _extract_positive_terms(node.left) + _extract_positive_terms(node.right)
    elif isinstance(node, NotNode):
        # Do not include terms that are negated in positive terms list
        return []
    return []


class SearchEngine:
    """
    Main Search Engine Query Execution Engine.
    
    Supports both Phase 5 Keyword Search and Phase 6 Boolean Query Search (AND, OR, NOT, Parentheses).
    """

    def __init__(
        self,
        index: InvertedIndex,
        doc_store: DocumentStore,
        query_processor: Optional[QueryProcessor] = None,
        snippet_generator: Optional[SnippetGenerator] = None,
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

    def _is_boolean_query(self, query_text: str) -> bool:
        """Determines if query text contains Boolean operators or parentheses."""
        tokens = query_text.upper().split()
        ops = {"AND", "OR", "NOT"}
        if any(tok in ops for tok in tokens) or "(" in query_text or ")" in query_text:
            return True
        return False

    def search(self, query_text: str, top_k: int = 10) -> List[SearchResult]:
        """
        Main search API. Auto-detects Boolean queries or falls back to multi-term keyword search.
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return []

        if self._is_boolean_query(query_text):
            try:
                return self.search_boolean(query_text, top_k=top_k)
            except BooleanSyntaxError:
                # Fallback to standard search if boolean parse fails gracefully
                pass

        return self._search_standard(query_text, top_k=top_k)

    def search_boolean(self, query_text: str, top_k: int = 10) -> List[SearchResult]:
        """
        Executes a Boolean search query using Lexer -> Parser -> AST -> Evaluator.
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return []

        ast = self.boolean_parser.parse(query_text)
        if ast is None:
            return []

        # Evaluate AST to get exact matching doc_ids
        matching_doc_ids = self.boolean_evaluator.evaluate(ast)
        if not matching_doc_ids:
            return []

        positive_terms = _extract_positive_terms(ast)
        unique_pos_terms = list(dict.fromkeys(positive_terms))

        results: List[SearchResult] = []
        for doc_id in matching_doc_ids:
            doc = self.doc_store.get(doc_id)
            matched_terms = [t for t in unique_pos_terms if self.index.get_postings(t).contains(doc_id)]

            # Compute baseline score over positive terms
            score = BaselineRanker.score_document(doc_id, matched_terms, self.index)
            if score == 0.0:
                score = 1.0  # Base score for docs matched via NOT query

            title = doc.title if doc else f"Document #{doc_id}"
            snippet = (
                self.snippet_generator.generate(doc.content, matched_terms) if doc else ""
            )
            metadata = doc.metadata if doc else {}

            results.append(
                SearchResult(
                    doc_id=doc_id,
                    score=score,
                    matched_terms=matched_terms,
                    title=title,
                    snippet=snippet,
                    metadata=metadata,
                )
            )

        results.sort(key=lambda r: (-r.score, r.doc_id))
        return results[:top_k]

    def _search_standard(self, query_text: str, top_k: int = 10) -> List[SearchResult]:
        """Phase 5 Standard Keyword Search (Multi-term OR fallback)."""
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
            term_freqs = match_info["term_frequencies"]
            score = float(sum(term_freqs.values()))

            doc = self.doc_store.get(doc_id)
            title = doc.title if doc else f"Document #{doc_id}"
            snippet = (
                self.snippet_generator.generate(doc.content, matched_terms) if doc else ""
            )
            metadata = doc.metadata if doc else {}

            results.append(
                SearchResult(
                    doc_id=doc_id,
                    score=score,
                    matched_terms=matched_terms,
                    title=title,
                    snippet=snippet,
                    metadata=metadata,
                )
            )

        results.sort(key=lambda r: (-r.score, r.doc_id))
        return results[:top_k]
