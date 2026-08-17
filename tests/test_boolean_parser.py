import pytest

from search_engine.boolean.ast import AndNode, NotNode, OrNode, TermNode
from search_engine.boolean.parser import BooleanParser, BooleanSyntaxError


def test_parse_simple_and():
    parser = BooleanParser()
    ast = parser.parse("binary AND search")
    assert ast == AndNode(TermNode("binary"), TermNode("search"))


def test_parse_simple_or():
    parser = BooleanParser()
    ast = parser.parse("binary OR search")
    assert ast == OrNode(TermNode("binary"), TermNode("search"))


def test_parse_simple_not():
    parser = BooleanParser()
    ast = parser.parse("NOT tree")
    assert ast == NotNode(TermNode("tree"))


def test_operator_precedence_and_over_or():
    # "binary OR search AND algorithm" -> binary OR (search AND algorithm)
    parser = BooleanParser()
    ast = parser.parse("binary OR search AND algorithm")
    expected = OrNode(
        left=TermNode("binary"),
        right=AndNode(TermNode("search"), TermNode("algorithm"))
    )
    assert ast == expected


def test_operator_precedence_not_over_and():
    # "NOT binary AND search" -> (NOT binary) AND search
    parser = BooleanParser()
    ast = parser.parse("NOT binary AND search")
    expected = AndNode(
        left=NotNode(TermNode("binary")),
        right=TermNode("search")
    )
    assert ast == expected


def test_parentheses_overrides_precedence():
    # "(binary OR search) AND algorithm" -> AND(OR(binary, search), algorithm)
    parser = BooleanParser()
    ast = parser.parse("(binary OR search) AND algorithm")
    expected = AndNode(
        left=OrNode(TermNode("binary"), TermNode("search")),
        right=TermNode("algorithm")
    )
    assert ast == expected


def test_syntax_errors():
    parser = BooleanParser()

    with pytest.raises(BooleanSyntaxError):
        parser.parse("binary AND")

    with pytest.raises(BooleanSyntaxError):
        parser.parse("AND binary")

    with pytest.raises(BooleanSyntaxError):
        parser.parse("binary OR OR search")

    with pytest.raises(BooleanSyntaxError):
        parser.parse("binary AND (search")

    with pytest.raises(BooleanSyntaxError):
        parser.parse("binary AND )")

    with pytest.raises(BooleanSyntaxError):
        parser.parse("()")
