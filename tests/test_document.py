import pytest
from search_engine.models.document import Document


def test_document_creation_valid():
    doc = Document(
        doc_id=1,
        title="Binary Search",
        content="Binary search runs in O(log N) time complexity.",
        metadata={"category": "Algorithms", "tags": ["search"]}
    )
    assert doc.doc_id == 1
    assert doc.title == "Binary Search"
    assert doc.content == "Binary search runs in O(log N) time complexity."
    assert doc.metadata["category"] == "Algorithms"
    assert doc.character_count == 47
    assert doc.raw_word_count == 8


def test_document_invalid_doc_id():
    with pytest.raises(ValueError):
        Document(doc_id=-5, title="Test", content="Content")

    with pytest.raises(ValueError):
        Document(doc_id="abc", title="Test", content="Content")  # type: ignore


def test_document_serialization():
    doc = Document(
        doc_id=42,
        title="Hash Map",
        content="Provides O(1) average lookup.",
        metadata={"difficulty": "Medium"}
    )
    doc_dict = doc.to_dict()
    assert doc_dict == {
        "doc_id": 42,
        "title": "Hash Map",
        "content": "Provides O(1) average lookup.",
        "metadata": {"difficulty": "Medium"}
    }

    reconstructed = Document.from_dict(doc_dict)
    assert reconstructed.doc_id == doc.doc_id
    assert reconstructed.title == doc.title
    assert reconstructed.content == doc.content
    assert reconstructed.metadata == doc.metadata


def test_document_from_dict_missing_keys():
    with pytest.raises(KeyError):
        Document.from_dict({"doc_id": 1, "title": "Missing content"})


def test_document_repr():
    doc = Document(doc_id=10, title="Trie", content="A trie is a prefix tree.")
    rep = repr(doc)
    assert "doc_id=10" in rep
    assert "Trie" in rep
