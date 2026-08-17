import pytest
from search_engine.models.document import Document
from search_engine.search.suggestions import SuggestionEngine
from search_engine.storage.document_store import DocumentStore


def test_suggestion_engine_empty_prefix():
    engine = SuggestionEngine()
    assert engine.suggest("") == []
    assert engine.suggest("   ") == []


def test_suggestion_engine_prefix_matches():
    doc_store = DocumentStore()
    doc_store.add(Document(doc_id=1, title="Virtual Memory Paging", content="Content"))
    doc_store.add(Document(doc_id=2, title="Virtual Machine Overview", content="Content"))
    doc_store.add(Document(doc_id=3, title="Binary Search", content="Content"))

    engine = SuggestionEngine(doc_store)
    suggestions = engine.suggest("virtual")

    assert len(suggestions) <= 5
    assert any("Virtual Memory" in s for s in suggestions)
    assert any("Virtual Machine" in s for s in suggestions)


def test_suggestion_engine_max_limit():
    engine = SuggestionEngine()
    suggestions = engine.suggest("a", max_results=3)
    assert len(suggestions) <= 3
