from dataclasses import dataclass, field
from typing import List


@dataclass
class Posting:
    """
    Represents an entry for a specific term in a specific document.
    
    Attributes:
        doc_id (int): Unique integer identifier of the document (> 0).
        term_frequency (int): Number of occurrences of the term in this document (>= 1).
        positions (List[int]): Sorted list of 0-based word positions where the term occurs.
                               The length of positions MUST equal term_frequency.
    """
    doc_id: int
    term_frequency: int
    positions: List[int] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validates fields to ensure strict data integrity."""
        if not isinstance(self.doc_id, int) or self.doc_id <= 0:
            raise ValueError(f"doc_id must be a positive integer (> 0), got: {self.doc_id}")

        if not isinstance(self.term_frequency, int) or self.term_frequency < 1:
            raise ValueError(f"term_frequency must be a positive integer (>= 1), got: {self.term_frequency}")

        if not isinstance(self.positions, list):
            raise TypeError("positions must be a list of integers")

        # Verify consistency between term_frequency and positions length
        if len(self.positions) != self.term_frequency:
            raise ValueError(
                f"Inconsistent term_frequency ({self.term_frequency}) and positions length ({len(self.positions)})."
            )

        # Verify that positions are non-negative and strictly in non-decreasing/ascending order
        prev_pos = -1
        for pos in self.positions:
            if not isinstance(pos, int) or pos < 0:
                raise ValueError(f"Positions must be non-negative integers, got: {pos}")
            if pos < prev_pos:
                raise ValueError(f"Positions must be in ascending order. Found {pos} after {prev_pos}")
            prev_pos = pos

    def add_position(self, pos: int) -> None:
        """
        Adds a new occurrence position to this posting and increments term_frequency.
        Maintains ascending order of positions.
        """
        if not isinstance(pos, int) or pos < 0:
            raise ValueError(f"Position must be a non-negative integer, got: {pos}")

        if self.positions and pos < self.positions[-1]:
            raise ValueError(f"New position ({pos}) cannot be less than last position ({self.positions[-1]})")

        self.positions.append(pos)
        self.term_frequency += 1

    def __repr__(self) -> str:
        pos_str = str(self.positions[:3])[:-1] + (", ...]" if len(self.positions) > 3 else "]")
        return f"<Posting doc_id={self.doc_id} tf={self.term_frequency} positions={pos_str}>"
