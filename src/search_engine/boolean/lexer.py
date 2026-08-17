from enum import Enum, auto
import re
from typing import List, NamedTuple


class TokenType(Enum):
    TERM = auto()
    PHRASE = auto()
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
    Lexical analyzer for Boolean & Phrase search queries.
    
    Converts raw query text into a sequence of BooleanToken objects:
    TERM, PHRASE, AND, OR, NOT, LPAREN, RPAREN, EOF.
    """

    OPERATORS = {
        "AND": TokenType.AND,
        "OR": TokenType.OR,
        "NOT": TokenType.NOT,
    }

    def tokenize(self, raw_query: str) -> List[BooleanToken]:
        if not raw_query or not isinstance(raw_query, str) or not raw_query.strip():
            return [BooleanToken(TokenType.EOF, "", 0)]

        # Check for unclosed double quotes first
        quote_count = raw_query.count('"')
        if quote_count % 2 != 0:
            from search_engine.boolean.parser import BooleanSyntaxError
            raise BooleanSyntaxError("Unclosed double quote in phrase query.")

        tokens: List[BooleanToken] = []
        length = len(raw_query)
        i = 0
        token_pos = 0

        while i < length:
            ch = raw_query[i]

            # Skip whitespace
            if ch.isspace():
                i += 1
                continue

            # Handle Phrase double quotes
            if ch == '"':
                start_idx = i + 1
                end_idx = raw_query.find('"', start_idx)
                if end_idx == -1:
                    from search_engine.boolean.parser import BooleanSyntaxError
                    raise BooleanSyntaxError("Unclosed double quote in phrase query.")
                
                phrase_content = raw_query[start_idx:end_idx]
                tokens.append(BooleanToken(TokenType.PHRASE, phrase_content, token_pos))
                token_pos += 1
                i = end_idx + 1
                continue

            # Handle Parentheses
            if ch == '(':
                tokens.append(BooleanToken(TokenType.LPAREN, "(", token_pos))
                token_pos += 1
                i += 1
                continue
            elif ch == ')':
                tokens.append(BooleanToken(TokenType.RPAREN, ")", token_pos))
                token_pos += 1
                i += 1
                continue

            # Handle word tokens / operators
            start = i
            while i < length and not raw_query[i].isspace() and raw_query[i] not in '()"':
                i += 1
            
            val = raw_query[start:i]
            val_upper = val.upper()
            if val_upper in self.OPERATORS:
                tokens.append(BooleanToken(self.OPERATORS[val_upper], val, token_pos))
            else:
                tokens.append(BooleanToken(TokenType.TERM, val, token_pos))
            token_pos += 1

        tokens.append(BooleanToken(TokenType.EOF, "", token_pos))
        return tokens
