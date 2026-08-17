import pytest
from search_engine.models.query import Query
from search_engine.query.processor import QueryProcessor


def test_query_model_deduplication():
    q = Query(raw_text="binary search binary", terms=["binary", "search", "binary"])
    assert q.raw_text == "binary search binary"
    assert q.terms == ["binary", "search", "binary"]
    # Deduplicated unique terms preserving first occurrence order
    assert q.unique_terms == ["binary", "search"]


def test_query_processor_basic():
    processor = QueryProcessor()
    q = processor.process("Binary SEARCH Algorithm!")
    assert q.raw_text == "Binary SEARCH Algorithm!"
    assert q.terms == ["binary", "search", "algorithm"]
    assert q.is_empty is False


def test_query_processor_empty_and_whitespace():
    processor = QueryProcessor()
    assert processor.process("").is_empty is True
    assert processor.process("   \n\t ").is_empty is True


def test_query_processor_turkish_character():
    processor = QueryProcessor()
    q = processor.process("İŞLETİM MİMARİSİ ÇALIŞMASI")
    assert q.terms == ["işletim", "mimarisi", "çalışması"]
