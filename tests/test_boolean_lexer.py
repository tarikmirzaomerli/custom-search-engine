import pytest
from search_engine.boolean.lexer import BooleanLexer, TokenType


def test_lexer_simple_terms_and_operators():
    lexer = BooleanLexer()
    tokens = lexer.tokenize("binary AND search")
    types = [t.type for t in tokens]
    values = [t.value for t in tokens]

    assert types == [TokenType.TERM, TokenType.AND, TokenType.TERM, TokenType.EOF]
    assert values == ["binary", "AND", "search", ""]


def test_lexer_case_insensitive_operators():
    lexer = BooleanLexer()
    tokens = lexer.tokenize("binary and search Or algorithm Not tree")
    types = [t.type for t in tokens]
    
    expected = [
        TokenType.TERM, TokenType.AND, TokenType.TERM,
        TokenType.OR, TokenType.TERM, TokenType.NOT, TokenType.TERM, TokenType.EOF
    ]
    assert types == expected


def test_lexer_parentheses():
    lexer = BooleanLexer()
    tokens = lexer.tokenize("(binary OR search) AND algorithm")
    types = [t.type for t in tokens]

    expected = [
        TokenType.LPAREN, TokenType.TERM, TokenType.OR, TokenType.TERM,
        TokenType.RPAREN, TokenType.AND, TokenType.TERM, TokenType.EOF
    ]
    assert types == expected
