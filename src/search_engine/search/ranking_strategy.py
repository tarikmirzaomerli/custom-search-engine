from abc import ABC, abstractmethod
from typing import List

from search_engine.index.inverted_index import InvertedIndex


class RankingStrategy(ABC):
    """
    Abstract Base Class for Search Engine relevance ranking algorithms.
    
    Defines the Strategy interface for scoring a candidate document against matched query terms.
    """

    @abstractmethod
    def score_document(self, doc_id: int, matched_terms: List[str], index: InvertedIndex) -> float:
        """
        Calculates a relevance score for a document given matched query terms and the InvertedIndex.
        
        Args:
            doc_id (int): ID of the candidate document to score.
            matched_terms (List[str]): List of matched query terms.
            index (InvertedIndex): The corpus inverted index.
            
        Returns:
            float: Computed relevance score (>= 0.0).
        """
        pass
