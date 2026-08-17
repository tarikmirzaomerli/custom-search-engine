import pytest
from search_engine.index.inverted_index import InvertedIndex


def test_inverted_index_empty():
    idx = InvertedIndex()
    assert idx.vocabulary_size() == 0
    assert idx.document_count() == 0
    assert idx.terms() == []


def test_add_and_query_terms():
    idx = InvertedIndex()
    idx.add_term("binary", doc_id=1, position=0)
    idx.add_term("search", doc_id=1, position=1)
    idx.add_term("search", doc_id=1, position=5)
    idx.add_term("search", doc_id=2, position=0)

    assert idx.vocabulary_size() == 2
    assert idx.document_count() == 2

    # "binary": DF=1, CF=1
    assert idx.document_frequency("binary") == 1
    assert idx.collection_frequency("binary") == 1

    # "search": DF=2, CF=3 (2 in doc 1, 1 in doc 2)
    assert idx.document_frequency("search") == 2
    assert idx.collection_frequency("search") == 3


def test_unknown_term_query():
    idx = InvertedIndex()
    idx.add_term("algorithm", doc_id=1, position=0)

    postings = idx.get_postings("unknownterm")
    assert len(postings) == 0
    assert idx.document_frequency("unknownterm") == 0
    assert idx.collection_frequency("unknownterm") == 0
    assert idx.contains("unknownterm") is False


def test_duplicate_document_registration_error():
    idx = InvertedIndex()
    idx.register_document(1)
    assert idx.document_count() == 1

    # Attempting to register doc_id=1 again triggers ValueError (DuplicateDocumentError)
    with pytest.raises(ValueError, match="DuplicateDocumentError"):
        idx.register_document(1)
