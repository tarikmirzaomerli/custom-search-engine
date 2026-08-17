from typing import List, Optional

from search_engine.boolean.ast import AndNode, ASTNode, NotNode, OrNode, PhraseNode, TermNode
from search_engine.boolean.lexer import BooleanLexer, BooleanToken, TokenType
from search_engine.query.processor import QueryProcessor


class BooleanSyntaxError(ValueError):
    """Custom exception raised when a Boolean query has invalid syntax."""
    pass


class BooleanParser:
    """
    Recursive Descent Parser for Boolean & Phrase search queries.
    
    Grammar:
      expression       := or_expression
      or_expression    := and_expression ("OR" and_expression)*
      and_expression   := unary_expression (("AND" | implicit_and) unary_expression)*
      unary_expression := "NOT" unary_expression | primary
      primary          := TERM | PHRASE | "(" expression ")"
      
    Precedence: NOT > AND > OR
    """

    def __init__(self, query_processor: Optional[QueryProcessor] = None) -> None:
        self.lexer = BooleanLexer()
        self.query_processor: QueryProcessor = (
            query_processor if query_processor is not None else QueryProcessor()
        )
        self._tokens: List[BooleanToken] = []
        self._pos: int = 0

    def parse(self, raw_query: str) -> Optional[ASTNode]:
        """
        Parses a raw query string into an AST (Abstract Syntax Tree).
        
        Raises BooleanSyntaxError if syntax is invalid.
        Returns None for empty/whitespace queries.
        """
        if not raw_query or not isinstance(raw_query, str) or not raw_query.strip():
            return None

        self._tokens = self.lexer.tokenize(raw_query)
        self._pos = 0

        if self._current_token().type == TokenType.EOF:
            return None

        ast = self._parse_expression()

        # After parsing expression, we must be at EOF. If tokens remain, it's a syntax error.
        if self._current_token().type != TokenType.EOF:
            raise BooleanSyntaxError(
                f"Unexpected token '{self._current_token().value}' at position {self._current_token().position}."
            )

        return ast

    def _current_token(self) -> BooleanToken:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return BooleanToken(TokenType.EOF, "", self._pos)

    def _consume(self, expected_type: TokenType) -> BooleanToken:
        token = self._current_token()
        if token.type != expected_type:
            raise BooleanSyntaxError(
                f"Expected token type '{expected_type.name}', got '{token.type.name}' ('{token.value}') at position {token.position}."
            )
        self._pos += 1
        return token

    def _parse_expression(self) -> ASTNode:
        return self._parse_or_expression()

    def _parse_or_expression(self) -> ASTNode:
        left = self._parse_and_expression()

        while self._current_token().type == TokenType.OR:
            self._consume(TokenType.OR)
            right = self._parse_and_expression()
            left = OrNode(left=left, right=right)

        return left

    def _parse_and_expression(self) -> ASTNode:
        left = self._parse_unary_expression()

        while self._current_token().type in (
            TokenType.AND, TokenType.NOT, TokenType.TERM, TokenType.PHRASE, TokenType.LPAREN
        ):
            if self._current_token().type == TokenType.AND:
                self._consume(TokenType.AND)
            right = self._parse_unary_expression()
            left = AndNode(left=left, right=right)

        return left

    def _parse_unary_expression(self) -> ASTNode:
        if self._current_token().type == TokenType.NOT:
            self._consume(TokenType.NOT)
            child = self._parse_unary_expression()
            return NotNode(child=child)
        return self._parse_primary()

    def _parse_primary(self) -> ASTNode:
        token = self._current_token()

        if token.type == TokenType.TERM:
            self._consume(TokenType.TERM)
            q = self.query_processor.process(token.value)
            norm_term = q.terms[0] if q.terms else token.value.lower()
            return TermNode(term=norm_term)

        elif token.type == TokenType.PHRASE:
            self._consume(TokenType.PHRASE)
            raw_phrase = token.value
            q = self.query_processor.process(raw_phrase)
            norm_terms = q.terms
            return PhraseNode(raw_phrase=raw_phrase, terms=norm_terms)

        elif token.type == TokenType.LPAREN:
            self._consume(TokenType.LPAREN)
            
            # Empty parentheses check: ()
            if self._current_token().type == TokenType.RPAREN:
                raise BooleanSyntaxError(f"Empty parentheses '()' found at position {token.position}.")

            expr = self._parse_expression()
            
            if self._current_token().type != TokenType.RPAREN:
                raise BooleanSyntaxError(f"Unmatched '(' at position {token.position}. Missing closing ')'.")
            self._consume(TokenType.RPAREN)
            
            return expr

        elif token.type in (TokenType.AND, TokenType.OR):
            raise BooleanSyntaxError(
                f"Unexpected operator '{token.value}' at position {token.position}."
            )
        elif token.type == TokenType.RPAREN:
            raise BooleanSyntaxError(
                f"Unexpected right parenthesis ')' at position {token.position}."
            )
        else:
            raise BooleanSyntaxError(
                f"Unexpected token '{token.value}' at position {token.position}."
            )
