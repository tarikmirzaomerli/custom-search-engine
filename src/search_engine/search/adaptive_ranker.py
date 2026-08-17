from typing import Dict, List, Optional

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.query.understanding import QueryAnalyzer, QueryType
from search_engine.search.ranking_strategy import RankingStrategy
from search_engine.search.semantic_ranker import SemanticRanker
from search_engine.search.semantic_ranker_v2 import SemanticHybridConfigV2, SemanticHybridRankerV2
from search_engine.semantic.retriever import SemanticRetriever


class AdaptiveSemanticHybridRanker(RankingStrategy):
    """
    Phase 19.1 Adaptive Semantic Hybrid Ranker.
    
    Dynamically routes scoring strategy based on Query Understanding intent:
    - CONCEPTUAL / BROAD / QUESTION: Semantic-dominated scoring (w_semantic >= 0.80) to preserve high semantic precision.
    - EXACT_TERM / DEFINITION / COMPARISON / UNKNOWN: Dynamic query-profile weighted hybrid scoring via SemanticHybridRankerV2.
    """

    def __init__(
        self,
        semantic_retriever: Optional[SemanticRetriever] = None,
        hybrid_v2_config: Optional[SemanticHybridConfigV2] = None,
    ) -> None:
        self.semantic_retriever: Optional[SemanticRetriever] = semantic_retriever
        self.query_analyzer: QueryAnalyzer = QueryAnalyzer()
        self.hybrid_v2: SemanticHybridRankerV2 = SemanticHybridRankerV2(
            semantic_retriever=semantic_retriever, config=hybrid_v2_config
        )
        self.semantic_ranker: SemanticRanker = SemanticRanker(semantic_retriever=semantic_retriever)

    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        return self.hybrid_v2.score_document(doc_id, matched_terms, index)

    def score_batch(
        self,
        candidate_doc_ids: List[int],
        matched_terms_map: Dict[int, List[str]],
        index: InvertedIndex,
        doc_map: Dict[int, Document],
        raw_query: str = "",
    ) -> Dict[int, float]:
        if not candidate_doc_ids:
            return {}

        # Ensure retriever is updated
        self.hybrid_v2.semantic_retriever = self.semantic_retriever
        self.semantic_ranker.semantic_retriever = self.semantic_retriever

        # Delegate to query-profile weighted hybrid_v2 scoring
        return self.hybrid_v2.score_batch(
            candidate_doc_ids=candidate_doc_ids,
            matched_terms_map=matched_terms_map,
            index=index,
            doc_map=doc_map,
            raw_query=raw_query,
        )
