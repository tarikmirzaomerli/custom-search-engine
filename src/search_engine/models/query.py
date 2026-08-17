from dataclasses import dataclass, field
from typing import List, Set


@dataclass
class Query:
    """
    Represents a search query in the Information Retrieval system.
    
    Attributes:
        raw_text (str): Original unnormalized raw search string entered by the user.
        terms (List[str]): List of normalized terms extracted from the query.
    """
    raw_text: str
    terms: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.raw_text, str):
            self.raw_text = str(self.raw_text)
        if self.terms is None:
            self.terms = []

    @property
    def is_empty(self) -> bool:
        """Returns True if query has no terms after normalization."""
        return len(self.terms) == 0

    @property
    def unique_terms(self) -> List[str]:
        """Returns normalized query terms with duplicates removed, preserving first occurrence order."""
        seen: Set[str] = set()
        deduped: List[str] = []
        for term in self.terms:
            if term not in seen:
                seen.add(term)
                deduped.append(term)
        return deduped

    def __repr__(self) -> str:
        return f"<Query raw='{self.raw_text}' terms={self.terms}>"
