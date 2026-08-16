from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class Document:
    """
    Represents a single document in the Information Retrieval system.
    
    Attributes:
        doc_id (int): Unique integer identifier for the document.
                      In IR systems, integer IDs enable compact posting lists
                      and efficient set intersection/union operations.
        title (str): Title of the document.
        content (str): The raw text body of the document.
        metadata (dict): Optional key-value metadata (e.g., category, author, format, file_path).
    """
    doc_id: int
    title: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate input types and ensure doc_id is valid."""
        if not isinstance(self.doc_id, int) or self.doc_id < 0:
            raise ValueError(f"doc_id must be a non-negative integer, got: {self.doc_id}")
        if not isinstance(self.title, str):
            self.title = str(self.title)
        if not isinstance(self.content, str):
            self.content = str(self.content)
        if self.metadata is None:
            self.metadata = {}

    @property
    def character_count(self) -> int:
        """Returns total character count of the document body."""
        return len(self.content)

    @property
    def raw_word_count(self) -> int:
        """Returns simple whitespace-split word count of the document body."""
        return len(self.content.split())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes document object to a plain Python dictionary."""
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "content": self.content,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Document":
        """Reconstructs a Document instance from a dictionary."""
        if "doc_id" not in data or "title" not in data or "content" not in data:
            raise KeyError("Dictionary must contain 'doc_id', 'title', and 'content' keys.")
        return cls(
            doc_id=int(data["doc_id"]),
            title=str(data["title"]),
            content=str(data["content"]),
            metadata=dict(data.get("metadata", {})),
        )

    def __repr__(self) -> str:
        snippet = self.content[:40] + "..." if len(self.content) > 40 else self.content
        return f"<Document doc_id={self.doc_id} title='{self.title}' words={self.raw_word_count} snippet='{snippet}'>"
