import pytest
from search_engine.models.token import Token
from search_engine.pipeline.tokenizer import RegexTokenizer, WhitespaceTokenizer


def test_token_model_creation_and_validation():
    t = Token(text="search", position=0, start_offset=0, end_offset=6)
    assert t.text == "search"
    assert t.position == 0
    assert t.start_offset == 0
    assert t.end_offset == 6

    with pytest.raises(ValueError):
        Token(text="test", position=-1, start_offset=0, end_offset=4)

    with pytest.raises(ValueError):
        Token(text="test", position=0, start_offset=5, end_offset=3)


def test_empty_and_whitespace_input():
    tokenizer = RegexTokenizer()
    assert tokenizer.tokenize("") == []
    assert tokenizer.tokenize("   ") == []
    assert tokenizer.tokenize("\n\t\r   \n") == []


def test_whitespace_vs_regex_tokenizer():
    raw_text = "Binary search, in O(log N)!"
    
    ws_tokenizer = WhitespaceTokenizer()
    ws_tokens = ws_tokenizer.tokenize(raw_text)
    # Whitespace tokenizer leaves commas and exclamation marks attached
    ws_texts = [t.text for t in ws_tokens]
    assert ws_texts == ["Binary", "search,", "in", "O(log", "N)!"]

    regex_tokenizer = RegexTokenizer()
    regex_tokens = regex_tokenizer.tokenize(raw_text)
    # Regex tokenizer cleanly strips punctuation
    regex_texts = [t.text for t in regex_tokens]
    assert regex_texts == ["Binary", "search", "in", "O", "log", "N"]


def test_turkish_unicode_support():
    tokenizer = RegexTokenizer()
    turkish_text = "Çağdaş İşlemci Şifreleme Örnekleri ğöıüşç ĞÖİÜŞÇ"
    tokens = tokenizer.tokenize(turkish_text)
    token_texts = [t.text for t in tokens]
    
    expected = ["Çağdaş", "İşlemci", "Şifreleme", "Örnekleri", "ğöıüşç", "ĞÖİÜŞÇ"]
    assert token_texts == expected


def test_punctuation_stripping():
    tokenizer = RegexTokenizer()
    text = "Hello, world! This is a test: (1) - Foo; [Bar] & 'Baz'."
    tokens = tokenizer.tokenize(text)
    texts = [t.text for t in tokens]
    assert "Hello" in texts
    assert "world" in texts
    assert "," not in texts
    assert "!" not in texts
    assert "(" not in texts
    assert "]" not in texts


def test_token_positions_and_offsets():
    text = "Fast search engine core"
    tokenizer = RegexTokenizer()
    tokens = tokenizer.tokenize(text)

    assert len(tokens) == 4
    for i, token in enumerate(tokens):
        assert token.position == i
        # Verify that slicing raw text using offsets extracts exact token text
        assert text[token.start_offset : token.end_offset] == token.text

    assert tokens[0].text == "Fast"
    assert tokens[0].start_offset == 0
    assert tokens[0].end_offset == 4

    assert tokens[1].text == "search"
    assert tokens[1].start_offset == 5
    assert tokens[1].end_offset == 11


def test_multiple_spaces_newlines_tabs():
    text = "Algorithm   \n\n\t  Data    Structure  "
    tokenizer = RegexTokenizer()
    tokens = tokenizer.tokenize(text)
    texts = [t.text for t in tokens]
    assert texts == ["Algorithm", "Data", "Structure"]
    assert [t.position for t in tokens] == [0, 1, 2]
