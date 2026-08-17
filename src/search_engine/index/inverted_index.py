from typing import Dict, List, Optional, Set

from search_engine.index.posting_list import PostingList
from search_engine.models.posting import Posting


class InvertedIndex:
    """
    Inverted Index data structure mapping normalized terms to PostingList objects.
    
    Structure:
      dict[str, PostingList]
        "algorithm" -> PostingList([Posting(doc_id=1, tf=3), Posting(doc_id=5, tf=1)])
        "search"    -> PostingList([Posting(doc_id=1, tf=2), Posting(doc_id=12, tf=4)])
    """

    # Shared immutable empty PostingList returned when querying unknown terms
    _EMPTY_POSTING_LIST = PostingList()

    def __init__(self) -> None:
        self._dictionary: Dict[str, PostingList] = {}
        self._document_count: int = 0
        self._indexed_doc_ids: Set[int] = set()
        self._doc_lengths: Dict[int, int] = {}

    def register_document(self, doc_id: int) -> None:
        """
        Registers a document ID into the index.
        Increments document_count if doc_id is new.
        Raises ValueError if doc_id was already indexed.
        """
        if not isinstance(doc_id, int) or doc_id <= 0:
            raise ValueError(f"doc_id must be a positive integer (> 0), got: {self.doc_id}")

        if doc_id in self._indexed_doc_ids:
            raise ValueError(
                f"DuplicateDocumentError: Document with doc_id={doc_id} has already been indexed."
            )

        self._indexed_doc_ids.add(doc_id)
        self._document_count += 1
        self._doc_lengths[doc_id] = 0

    def set_doc_length(self, doc_id: int, length: int) -> None:
        """Sets total normalized token length for a document."""
        if doc_id not in self._indexed_doc_ids:
            self.register_document(doc_id)
        self._doc_lengths[doc_id] = max(0, length)

    def doc_length(self, doc_id: int) -> int:
        """Returns normalized token length for a document (defaults to 0)."""
        return self._doc_lengths.get(doc_id, 0)

    def avg_doc_length(self) -> float:
        """Returns average normalized document length across indexed documents (defaults to 0.0)."""
        if self._document_count == 0:
            return 0.0
        return float(self.total_token_count()) / float(self._document_count)

    def add_term(self, term: str, doc_id: int, position: int) -> None:
        """
        Adds a term occurrence to the Inverted Index.
        Creates a new PostingList if term is encountered for the first time.
        """
        if not term or not isinstance(term, str):
            return

        if doc_id not in self._indexed_doc_ids:
            self.register_document(doc_id)

        if term not in self._dictionary:
            self._dictionary[term] = PostingList()

        self._dictionary[term].add(doc_id, position)

    def get_postings(self, term: str) -> PostingList:
        """
        Retrieves the PostingList for a given term.
        Returns an empty PostingList if term is not present in the vocabulary.
        """
        return self._dictionary.get(term, self._EMPTY_POSTING_LIST)

    def contains(self, term: str) -> bool:
        """Checks if a term exists in the vocabulary."""
        return term in self._dictionary

    def document_frequency(self, term: str) -> int:
        """Returns Document Frequency (DF) of a term."""
        posting_list = self.get_postings(term)
        return posting_list.document_frequency()

    def collection_frequency(self, term: str) -> int:
        """Returns Collection Frequency (CF) of a term."""
        posting_list = self.get_postings(term)
        return posting_list.collection_frequency()

    def vocabulary_size(self) -> int:
        """Returns total number of unique terms in the vocabulary."""
        return len(self._dictionary)

    def document_count(self) -> int:
        """Returns total number of registered documents in the index."""
        return self._document_count

    def indexed_doc_ids(self) -> Set[int]:
        """Returns set of all indexed document IDs."""
        return set(self._indexed_doc_ids)

    def total_posting_count(self) -> int:
        """Returns sum of DF across all terms (total posting entries in index)."""
        return sum(pl.document_frequency() for pl in self._dictionary.values())

    def total_token_count(self) -> int:
        """Returns sum of CF across all terms (total indexed tokens in corpus)."""
        return sum(pl.collection_frequency() for pl in self._dictionary.values())

    def terms(self) -> List[str]:
        """Returns list of all terms in vocabulary."""
        return sorted(list(self._dictionary.keys()))

    def __len__(self) -> int:
        return self.vocabulary_size()

    def __contains__(self, term: str) -> bool:
        return self.contains(term)

    def __repr__(self) -> str:
        return (
            f"<InvertedIndex Docs={self.document_count()} Vocab={self.vocabulary_size()} "
            f"Postings={self.total_posting_count()} Tokens={self.total_token_count()} AvgDL={self.avg_doc_length():.1f}>"
        )
