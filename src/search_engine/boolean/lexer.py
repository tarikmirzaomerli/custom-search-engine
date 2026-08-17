from enum import Enum, auto
import re
from typing import List, NamedTuple


class TokenType(Enum):
    TERM = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    LPAREN = auto()
    RPAREN = auto()
    EOF = auto()


class BooleanToken(NamedTuple):
    type: TokenType
    value: str
    position: int


class BooleanLexer:
    """
    Lexical analyzer for Boolean search queries.
    
    Converts raw query text into a sequence of BooleanToken objects:
    TERM, AND, OR, NOT, LPAREN, RPAREN, EOF.
    """

    OPERATORS = {
        "AND": TokenType.AND,
        "OR": TokenType.OR,
        "NOT": TokenType.NOT,
    }

    def tokenize(self, raw_query: str) -> List[BooleanToken]:
        if not raw_query or not isinstance(raw_query, str) or not raw_query.strip():
            return [BooleanToken(TokenType.EOF, "", 0)]

        tokens: List[BooleanToken] = []
        # Pattern matching parentheses or non-whitespace, non-parentheses word tokens
        pattern = re.compile(r"\(|\)|[^\s()]+", re.UNICODE)

        pos = 0
        for match in pattern.finditer(raw_query):
            val = match.group()

            if val == "(":
                tokens.append(BooleanToken(TokenType.LPAREN, "(", pos))
            elif val == ")":
                tokens.append(BooleanToken(TokenType.RPAREN, ")", pos))
            else:
                val_upper = val.upper()
                if val_upper in self.OPERATORS:
                    tokens.append(BooleanToken(self.OPERATORS[val_upper], val, pos))
                else:
                    tokens.append(BooleanToken(TokenType.TERM, val, pos))

            pos += 1

        tokens.append(BooleanToken(TokenType.EOF, "", pos))
        return tokens
