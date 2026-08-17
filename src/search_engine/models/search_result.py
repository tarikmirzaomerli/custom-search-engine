from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class SearchResult:
    """
    Represents a single document result returned for a search query.
    
    Attributes:
        doc_id (int): Unique identifier of the document.
        score (float): Relevance score (Phase 5 Baseline: sum of matching term frequencies).
        matched_terms (List[str]): List of query terms that matched in this document.
        title (str): Title of the matching document.
        snippet (str): Extracted text snippet around the matching terms.
        metadata (Dict[str, Any]): Additional document metadata (e.g. category, format).
    """
    doc_id: int
    score: float
    matched_terms: List[str]
    title: str
    snippet: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __repr__(self) -> str:
        return (
            f"<SearchResult doc_id={self.doc_id} score={self.score:.2f} "
            f"title='{self.title}' matched={self.matched_terms}>"
        )
