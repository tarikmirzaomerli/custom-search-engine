from typing import Dict, Iterable, Iterator, Optional

from search_engine.models.document import Document


class DocumentStore:
    """
    In-memory repository mapping doc_id -> Document.
    
    Provides O(1) document retrieval for populating search results
    (titles, raw content for snippets, and metadata).
    """

    def __init__(self) -> None:
        self._store: Dict[int, Document] = {}

    def add(self, document: Document) -> None:
        """Adds or updates a Document in the store."""
        if not isinstance(document, Document):
            raise TypeError(f"Expected Document object, got: {type(document)}")
        self._store[document.doc_id] = document

    def add_batch(self, documents: Iterable[Document]) -> None:
        """Adds a collection of Document objects."""
        for doc in documents:
            self.add(doc)

    def get(self, doc_id: int) -> Optional[Document]:
        """Retrieves a Document by doc_id, or None if not found."""
        return self._store.get(doc_id)

    def contains(self, doc_id: int) -> bool:
        """Checks if a doc_id exists in the store."""
        return doc_id in self._store

    def count(self) -> int:
        """Returns the number of documents in the store."""
        return len(self._store)

    def get_all(self) -> Iterable[Document]:
        """Returns iterable of all documents in the store."""
        return list(self._store.values())

    def __len__(self) -> int:
        return len(self._store)

    def __iter__(self) -> Iterator[Document]:
        return iter(self._store.values())

    def __repr__(self) -> str:
        return f"<DocumentStore docs={len(self._store)}>"
