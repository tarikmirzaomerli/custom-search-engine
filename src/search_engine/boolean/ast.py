from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


class ASTNode(ABC):
    """Abstract Base Class for all Abstract Syntax Tree (AST) nodes."""

    @abstractmethod
    def __repr__(self) -> str:
        pass


@dataclass
class TermNode(ASTNode):
    """Represents a leaf node containing a single search term."""
    term: str

    def __repr__(self) -> str:
        return f"TermNode('{self.term}')"


@dataclass
class PhraseNode(ASTNode):
    """Represents a phrase search node containing raw phrase text and normalized terms."""
    raw_phrase: str
    terms: List[str]

    def __repr__(self) -> str:
        return f"PhraseNode('{self.raw_phrase}', terms={self.terms})"


@dataclass
class AndNode(ASTNode):
    """Represents a binary AND intersection node (left AND right)."""
    left: ASTNode
    right: ASTNode

    def __repr__(self) -> str:
        return f"AndNode({self.left}, {self.right})"


@dataclass
class OrNode(ASTNode):
    """Represents a binary OR union node (left OR right)."""
    left: ASTNode
    right: ASTNode

    def __repr__(self) -> str:
        return f"OrNode({self.left}, {self.right})"


@dataclass
class NotNode(ASTNode):
    """Represents a unary NOT negation node (NOT child)."""
    child: ASTNode

    def __repr__(self) -> str:
        return f"NotNode({self.child})"
