from pathlib import Path
import pytest

from search_engine.models.token import Token
from search_engine.pipeline.normalizer import (
    LowercaseStep,
    NormalizerPipeline,
    StopwordFilterStep,
    StopwordProvider,
    turkish_lowercase,
)
from search_engine.pipeline.tokenizer import RegexTokenizer


def test_turkish_lowercase_function():
    # Test specific Turkish capital letters mapping
    assert turkish_lowercase("İSTANBUL") == "istanbul"
    assert turkish_lowercase("ISTIRAP") == "ıstırap"
    assert turkish_lowercase("ÇALIŞKAN") == "çalışkan"
    assert turkish_lowercase("ĞÖKYÜZÜ") == "ğökyüzü"
    assert turkish_lowercase("ŞİFRELEME") == "şifreleme"
    assert turkish_lowercase("ÖRNİK") == "örnik"
    assert turkish_lowercase("ÜNİVERSİTE") == "üniversite"
    assert turkish_lowercase("PYTHON 3.12") == "python 3.12"


def test_lowercase_step():
    tokens = [
        Token(text="Binary", position=0, start_offset=0, end_offset=6),
        Token(text="SEARCH", position=1, start_offset=7, end_offset=13),
        Token(text="İşlemci", position=2, start_offset=14, end_offset=21),
    ]

    step = LowercaseStep(turkish_aware=True)
    norm_tokens = step.process(tokens)

    assert [t.text for t in norm_tokens] == ["binary", "search", "işlemci"]
    # Check that positions and offsets are strictly preserved
    for orig, norm in zip(tokens, norm_tokens):
        assert norm.position == orig.position
        assert norm.start_offset == orig.start_offset
        assert norm.end_offset == orig.end_offset


def test_stopword_provider_and_filter():
    stopwords_dir = Path(__file__).parent.parent / "data" / "stopwords"
    stopwords = StopwordProvider.get_default_stopwords(base_dir=stopwords_dir)

    assert "the" in stopwords
    assert "and" in stopwords
    assert "ve" in stopwords
    assert "bir" in stopwords

    filter_step = StopwordFilterStep(stopwords=stopwords)

    tokenizer = RegexTokenizer()
    text = "The binary search algorithm is fast and efficient"
    raw_tokens = tokenizer.tokenize(text)
    # Convert tokens to lowercase first for matching
    lower_tokens = LowercaseStep().process(raw_tokens)

    filtered_tokens = filter_step.process(lower_tokens)
    filtered_texts = [t.text for t in filtered_tokens]

    assert "the" not in filtered_texts
    assert "is" not in filtered_texts
    assert "and" not in filtered_texts
    assert "binary" in filtered_texts
    assert "search" in filtered_texts
    assert "algorithm" in filtered_texts

    # Verify positions and offsets of remaining tokens
    for token in filtered_tokens:
        # Offsets sliced from original text must match lowercased token text
        assert text[token.start_offset : token.end_offset].lower() == token.text


def test_normalizer_pipeline_chaining():
    stopwords = {"is", "a", "the", "ve", "bir"}
    pipeline = NormalizerPipeline([
        LowercaseStep(turkish_aware=True),
        StopwordFilterStep(stopwords=stopwords),
    ])

    tokenizer = RegexTokenizer()
    text = "İSTANBUL is a big city ve bir metropol"
    raw_tokens = tokenizer.tokenize(text)

    normalized_tokens = pipeline.process(raw_tokens)
    normalized_texts = [t.text for t in normalized_tokens]

    assert normalized_texts == ["istanbul", "big", "city", "metropol"]


def test_same_pipeline_for_document_and_query():
    pipeline = NormalizerPipeline.create_default_pipeline()
    tokenizer = RegexTokenizer()

    doc_text = "The Quick Sort Algorithm uses Divide and Conquer."
    query_text = "quick SORT algorithm"

    doc_tokens = pipeline.process(tokenizer.tokenize(doc_text))
    query_tokens = pipeline.process(tokenizer.tokenize(query_text))

    doc_terms = {t.text for t in doc_tokens}
    query_terms = [t.text for t in query_tokens]

    # All query terms must be present in doc_terms
    for q_term in query_terms:
        assert q_term in doc_terms


def test_disabled_normalization_steps():
    stopwords = {"the", "is"}
    step_lower = LowercaseStep(enabled=False)
    step_stop = StopwordFilterStep(stopwords=stopwords, enabled=False)

    pipeline = NormalizerPipeline([step_lower, step_stop])

    tokenizer = RegexTokenizer()
    raw_tokens = tokenizer.tokenize("The Search")
    processed = pipeline.process(raw_tokens)

    # Since all steps are disabled, tokens remain unchanged
    assert [t.text for t in processed] == ["The", "Search"]
