from typing import Dict, List, Optional, Set, Union

from search_engine.boolean.ast import AndNode, ASTNode, NotNode, OrNode, PhraseNode, TermNode
from search_engine.boolean.evaluator import BooleanQueryEvaluator
from search_engine.boolean.parser import BooleanParser, BooleanSyntaxError
from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.query import Query
from search_engine.models.search_result import SearchResult
from search_engine.query.normalizer import QueryNormalizer
from search_engine.query.processor import QueryProcessor
from search_engine.query.union import union_posting_lists
from search_engine.search.field_boost import FieldBoostConfig, FieldBooster
from search_engine.search.hybrid_ranker import HybridRanker
from search_engine.search.ranking import BaselineRanker, RankerFactory
from search_engine.search.ranking_strategy import RankingStrategy
from search_engine.search.semantic_ranker import SemanticHybridRanker, SemanticRanker
from search_engine.search.snippet import SnippetGenerator
from search_engine.semantic.retriever import SemanticRetriever
from search_engine.semantic.store import VectorStore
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
    Pluggable Relevance Ranking Strategies (Baseline, TF-IDF, BM25, Hybrid, Semantic, Semantic Hybrid),
    Query Normalization, and Field Weighting & Metadata Boosting.
    """

    def __init__(
        self,
        index: InvertedIndex,
        doc_store: DocumentStore,
        query_processor: Optional[QueryProcessor] = None,
        snippet_generator: Optional[SnippetGenerator] = None,
        default_ranker: Union[str, RankingStrategy] = "baseline",
        field_booster: Optional[FieldBooster] = None,
        vector_store: Optional[VectorStore] = None,
        semantic_retriever: Optional[SemanticRetriever] = None,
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

        # Initialize Semantic Vector Storage and Retriever
        self.vector_store: Optional[VectorStore] = vector_store
        if self.vector_store is None and len(doc_store) > 0:
            self.vector_store = VectorStore()
            self.vector_store.build_or_load(list(doc_store.get_all()))

        if semantic_retriever is not None:
            self.semantic_retriever: Optional[SemanticRetriever] = semantic_retriever
        elif self.vector_store is not None:
            self.semantic_retriever = SemanticRetriever(vector_store=self.vector_store)
        else:
            self.semantic_retriever = None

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
        Main search API. Auto-detects Boolean/Phrase queries or falls back to multi-term keyword/semantic search.
        """
        if not query_text or not isinstance(query_text, str) or not query_text.strip():
            return []

        # Apply query normalization
        normalized_query = QueryNormalizer.normalize(query_text)

        # Check if ranker name contains '+boost' suffix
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

        # Pure Semantic Search Execution Path
        if isinstance(active_ranker, SemanticRanker) or (
            isinstance(ranker_input, str) and ranker_input.lower().strip() == "semantic"
        ):
            return self._search_semantic(query_text, top_k=top_k, field_booster=active_booster)

        # Boolean or Phrase Query Execution Path
        if self._is_boolean_or_phrase_query(query_text):
            try:
                return self.search_boolean(
                    query_text, top_k=top_k, ranker=active_ranker, field_booster=active_booster
                )
            except BooleanSyntaxError:
                # Fallback to standard search if parse fails
                pass

        return self._search_standard(
            query_text if query_text else normalized_query, top_k=top_k, ranker=active_ranker, field_booster=active_booster
        )

    def _search_semantic(
        self,
        query_text: str,
        top_k: int = 10,
        field_booster: Optional[FieldBooster] = None,
    ) -> List[SearchResult]:
        """Executes pure Semantic Vector Cosine Similarity Search."""
        if not self.semantic_retriever:
            return []

        scores = self.semantic_retriever.compute_similarity_all(query_text)
        query = self.query_processor.process(query_text)
        matched_terms = query.unique_terms

        results: List[SearchResult] = []
        sorted_doc_ids = sorted(scores.keys(), key=lambda d: (-scores[d], d))

        for doc_id in sorted_doc_ids:
            score = scores[doc_id]
            if score <= 0.0:
                continue

            doc = self.doc_store.get(doc_id)
            if not doc:
                continue

            doc_terms = [t for t in matched_terms if self.index.contains(t) and self.index.get_postings(t).contains(doc_id)]

            if field_booster:
                final_score = field_booster.apply_boost(score, doc, doc_terms, query_text)
            else:
                final_score = score

            snippet = self.snippet_generator.generate(doc.content, doc_terms if doc_terms else query_text.split())

            results.append(
                SearchResult(
                    doc_id=doc_id,
                    score=final_score,
                    matched_terms=doc_terms,
                    title=doc.title,
                    snippet=snippet,
                    metadata=doc.metadata,
                )
            )

        results.sort(key=lambda r: (-r.score, r.doc_id))
        return results[:top_k]

    def search_boolean(
        self,
        query_text: str,
        top_k: int = 10,
        ranker: Optional[Union[str, RankingStrategy]] = None,
        field_booster: Optional[FieldBooster] = None,
    ) -> List[SearchResult]:
        """
        Executes a Boolean or Phrase search query.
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

        matched_terms_map = {}
        doc_map = {}
        for doc_id in matching_doc_ids:
            doc = self.doc_store.get(doc_id)
            if doc:
                doc_map[doc_id] = doc
            matched_terms_map[doc_id] = [
                t for t in unique_pos_terms
                if self.index.contains(t) and self.index.get_postings(t).contains(doc_id)
            ]

        if isinstance(active_ranker, SemanticHybridRanker):
            active_ranker.semantic_retriever = self.semantic_retriever
            scores = active_ranker.score_batch(
                candidate_doc_ids=list(matching_doc_ids),
                matched_terms_map=matched_terms_map,
                index=self.index,
                doc_map=doc_map,
                raw_query=query_text,
            )
        elif isinstance(active_ranker, HybridRanker):
            scores = active_ranker.score_batch(
                candidate_doc_ids=list(matching_doc_ids),
                matched_terms_map=matched_terms_map,
                index=self.index,
                doc_map=doc_map,
                raw_query=query_text,
            )
        else:
            scores = {}
            for doc_id in matching_doc_ids:
                base_score = active_ranker.score_document(doc_id, matched_terms_map[doc_id], self.index)
                if base_score == 0.0:
                    base_score = 1.0  # Base score for docs matched via NOT queries
                scores[doc_id] = base_score

        results: List[SearchResult] = []
        for doc_id in matching_doc_ids:
            doc = doc_map.get(doc_id)
            base_score = scores.get(doc_id, 0.0)
            matched_terms = matched_terms_map.get(doc_id, [])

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
        """Standard Keyword Search with Candidate Union (Lexical ∪ Semantic)."""
        active_ranker = (
            RankerFactory.get_ranker(ranker) if ranker is not None else self.default_ranker
        )

        query: Query = self.query_processor.process(query_text)
        unique_terms = query.unique_terms

        # 1. Lexical Candidate Retrieval
        lexical_candidate_ids: Set[int] = set()
        matched_terms_map: Dict[int, List[str]] = {}

        term_postings = {}
        for term in unique_terms:
            if self.index.contains(term):
                term_postings[term] = self.index.get_postings(term)

        if term_postings:
            doc_matches = union_posting_lists(term_postings)
            lexical_candidate_ids = set(doc_matches.keys())
            for doc_id in lexical_candidate_ids:
                matched_terms_map[doc_id] = doc_matches[doc_id]["matched_terms"]

        # 2. Semantic Candidate Retrieval (Top 50 semantic candidates)
        semantic_candidate_ids: Set[int] = set()
        if self.semantic_retriever and isinstance(active_ranker, SemanticHybridRanker):
            sem_top = self.semantic_retriever.retrieve(query_text, top_k=50)
            semantic_candidate_ids = {doc_id for doc_id, sim in sem_top if sim > 0.05}

        # 3. Candidate Set Union
        candidate_ids = list(lexical_candidate_ids.union(semantic_candidate_ids))
        if not candidate_ids:
            return []

        doc_map = {
            doc_id: self.doc_store.get(doc_id)
            for doc_id in candidate_ids
            if self.doc_store.get(doc_id)
        }

        # Fill matched_terms_map for pure semantic candidates
        for doc_id in candidate_ids:
            if doc_id not in matched_terms_map:
                matched_terms_map[doc_id] = [
                    t for t in unique_terms
                    if self.index.contains(t) and self.index.get_postings(t).contains(doc_id)
                ]

        # 4. Scoring Batch Strategy Execution
        if isinstance(active_ranker, SemanticHybridRanker):
            active_ranker.semantic_retriever = self.semantic_retriever
            scores = active_ranker.score_batch(
                candidate_doc_ids=candidate_ids,
                matched_terms_map=matched_terms_map,
                index=self.index,
                doc_map=doc_map,
                raw_query=query_text,
            )
        elif isinstance(active_ranker, HybridRanker):
            scores = active_ranker.score_batch(
                candidate_doc_ids=candidate_ids,
                matched_terms_map=matched_terms_map,
                index=self.index,
                doc_map=doc_map,
                raw_query=query_text,
            )
        else:
            scores = {
                doc_id: active_ranker.score_document(doc_id, matched_terms_map[doc_id], self.index)
                for doc_id in candidate_ids
            }

        results: List[SearchResult] = []
        for doc_id in candidate_ids:
            matched_terms = matched_terms_map.get(doc_id, [])
            base_score = scores.get(doc_id, 0.0)
            doc = doc_map.get(doc_id)

            if field_booster and doc:
                final_score = field_booster.apply_boost(base_score, doc, matched_terms, query_text)
            else:
                final_score = base_score

            title = doc.title if doc else f"Document #{doc_id}"
            snippet = (
                self.snippet_generator.generate(doc.content, matched_terms if matched_terms else query_text.split()) if doc else ""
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
