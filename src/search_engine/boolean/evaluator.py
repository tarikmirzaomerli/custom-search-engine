from typing import List, Set

from search_engine.boolean.ast import AndNode, ASTNode, NotNode, OrNode, PhraseNode, TermNode
from search_engine.index.intersection import (
    difference_posting_lists,
    intersect_positional_multi,
    union_posting_lists_sorted,
)
from search_engine.index.inverted_index import InvertedIndex


def _intersect_sorted_doc_ids(left: List[int], right: List[int]) -> List[int]:
    """Two-pointer intersection algorithm on two sorted doc_id lists."""
    result: List[int] = []
    i = 0
    j = 0
    n = len(left)
    m = len(right)
    while i < n and j < m:
        if left[i] == right[j]:
            result.append(left[i])
            i += 1
            j += 1
        elif left[i] < right[j]:
            i += 1
        else:
            j += 1
    return result


class BooleanQueryEvaluator:
    """
    Evaluates a Boolean & Phrase AST against an InvertedIndex using set and positional operations:
      - TermNode   -> Retrieves sorted doc_ids from InvertedIndex
      - PhraseNode -> Executes positional intersection across phrase terms
      - AndNode    -> Intersects left and right doc_ids: O(N + M)
      - OrNode     -> Unions left and right doc_ids: O(N + M)
      - NotNode    -> Complements child doc_ids against total collection doc_ids: O(N + M)
    """

    def __init__(self, index: InvertedIndex) -> None:
        self.index: InvertedIndex = index

    def evaluate(self, node: ASTNode) -> List[int]:
        """
        Evaluates an AST node and returns a sorted list of matching doc_ids.
        Returns empty list [] if node is None.
        """
        if node is None:
            return []

        if isinstance(node, TermNode):
            return self._evaluate_term(node)
        elif isinstance(node, PhraseNode):
            return self._evaluate_phrase(node)
        elif isinstance(node, AndNode):
            return self._evaluate_and(node)
        elif isinstance(node, OrNode):
            return self._evaluate_or(node)
        elif isinstance(node, NotNode):
            return self._evaluate_not(node)
        else:
            raise TypeError(f"Unsupported AST node type: {type(node)}")

    def _evaluate_term(self, node: TermNode) -> List[int]:
        term = node.term
        if not self.index.contains(term):
            return []
        posting_list = self.index.get_postings(term)
        return [p.doc_id for p in posting_list]

    def _evaluate_phrase(self, node: PhraseNode) -> List[int]:
        if not node.terms:
            return []

        posting_lists = []
        for term in node.terms:
            if not self.index.contains(term):
                return []
            posting_lists.append(self.index.get_postings(term))

        return intersect_positional_multi(posting_lists)

    def _evaluate_and(self, node: AndNode) -> List[int]:
        left_docs = self.evaluate(node.left)
        if not left_docs:
            return []
        right_docs = self.evaluate(node.right)
        return _intersect_sorted_doc_ids(left_docs, right_docs)

    def _evaluate_or(self, node: OrNode) -> List[int]:
        left_docs = self.evaluate(node.left)
        right_docs = self.evaluate(node.right)
        return union_posting_lists_sorted(left_docs, right_docs)

    def _evaluate_not(self, node: NotNode) -> List[int]:
        child_docs = self.evaluate(node.child)
        all_doc_ids = self.index.indexed_doc_ids()
        return difference_posting_lists(all_doc_ids, child_docs)
