from typing import Iterator, List, Optional

from search_engine.models.posting import Posting


class PostingList:
    """
    Manages an ordered collection of Posting objects for a single term in the Inverted Index.
    
    Postings are strictly ordered by ascending doc_id (DocID Order).
    This ordering enables O(N + M) two-pointer intersection algorithms for Boolean and Phrase queries.
    """

    def __init__(self) -> None:
        self._postings: List[Posting] = []

    def add(self, doc_id: int, position: int) -> None:
        """
        Adds an occurrence of a term for a given doc_id and position.
        
        If doc_id is already the last posting in the list (sequential document indexing),
        it increments the term_frequency and appends position to the existing Posting.
        Otherwise, it creates a new Posting or inserts it in sorted order.
        """
        if not isinstance(doc_id, int) or doc_id <= 0:
            raise ValueError(f"doc_id must be a positive integer (> 0), got: {doc_id}")

        if not self._postings:
            # First posting in the list
            self._postings.append(Posting(doc_id=doc_id, term_frequency=1, positions=[position]))
            return

        last_posting = self._postings[-1]

        if doc_id == last_posting.doc_id:
            # Term occurs again in the same document
            last_posting.add_position(position)
        elif doc_id > last_posting.doc_id:
            # Sequential new document (Fast O(1) path)
            self._postings.append(Posting(doc_id=doc_id, term_frequency=1, positions=[position]))
        else:
            # Non-sequential document insertion (Fallback: Binary search or linear insertion)
            self._insert_sorted(doc_id, position)

    def _insert_sorted(self, doc_id: int, position: int) -> None:
        """Inserts or updates a Posting for out-of-order doc_ids while preserving sorted order."""
        for posting in self._postings:
            if posting.doc_id == doc_id:
                posting.add_position(position)
                return

        # Create new posting and insert maintaining doc_id ascending order
        new_posting = Posting(doc_id=doc_id, term_frequency=1, positions=[position])
        idx = 0
        while idx < len(self._postings) and self._postings[idx].doc_id < doc_id:
            idx += 1
        self._postings.insert(idx, new_posting)

    def get(self, doc_id: int) -> Optional[Posting]:
        """Returns the Posting for a given doc_id, or None if not found."""
        for posting in self._postings:
            if posting.doc_id == doc_id:
                return posting
            if posting.doc_id > doc_id:
                break
        return None

    def contains(self, doc_id: int) -> bool:
        """Checks if a doc_id exists in this posting list."""
        return self.get(doc_id) is not None

    def document_frequency(self) -> int:
        """Returns Document Frequency (DF): number of unique documents containing the term."""
        return len(self._postings)

    def collection_frequency(self) -> int:
        """Returns Collection Frequency (CF): total occurrences of the term across all documents."""
        return sum(posting.term_frequency for posting in self._postings)

    def to_list(self) -> List[Posting]:
        """Returns a shallow copy of the underlying postings list."""
        return list(self._postings)

    def __len__(self) -> int:
        return self.document_frequency()

    def __iter__(self) -> Iterator[Posting]:
        return iter(self._postings)

    def __getitem__(self, index: int) -> Posting:
        return self._postings[index]

    def __repr__(self) -> str:
        return f"<PostingList DF={self.document_frequency()} CF={self.collection_frequency()} postings={self._postings[:3]}>"
