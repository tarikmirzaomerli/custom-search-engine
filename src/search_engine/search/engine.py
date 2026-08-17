from typing import List, Optional

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.query import Query
from search_engine.models.search_result import SearchResult
from search_engine.query.processor import QueryProcessor
from search_engine.query.union import union_posting_lists
from search_engine.search.ranking import BaselineRanker
from search_engine.search.snippet import SnippetGenerator
from search_engine.storage.document_store import DocumentStore


class SearchEngine:
    """
    Main Search Engine Query Execution Engine.
    
    Orchestrates Query Processing, Index Lookup, Multi-term OR Union,
    Baseline Ranking, Document Storage Lookup, and Snippet Generation.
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

    def search(self, query_text: str, top_k: int = 10) -> List[SearchResult]:
        """
        Executes a search query and returns top_k ranked SearchResult items.
        
        Rules:
          1. Empty / whitespace queries return [].
          2. Unknown terms return [].
          3. Partial unknown terms evaluate remaining known terms.
          4. Case-insensitive and Turkish-aware normalization applied automatically.
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return []

        # 1. Normalize raw query text into a Query object
        query: Query = self.query_processor.process(query_text)
        if query.is_empty:
            return []

        # 2. Extract unique terms while preserving order
        unique_terms = query.unique_terms

        # 3. Retrieve posting lists for known terms in vocabulary
        term_postings = {}
        for term in unique_terms:
            if self.index.contains(term):
                term_postings[term] = self.index.get_postings(term)

        if not term_postings:
            # All query terms are unknown in index vocabulary
            return []

        # 4. Multi-term OR Union across known posting lists
        doc_matches = union_posting_lists(term_postings)

        # 5. Build and score SearchResult candidate items
        results: List[SearchResult] = []
        for doc_id, match_info in doc_matches.items():
            matched_terms = match_info["matched_terms"]
            term_freqs = match_info["term_frequencies"]

            # Phase 5 Baseline Score: Sum of matching term frequencies (TF)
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

        # 6. Rank results: Primary sort by score descending, secondary by doc_id ascending
        results.sort(key=lambda r: (-r.score, r.doc_id))

        return results[:top_k]
