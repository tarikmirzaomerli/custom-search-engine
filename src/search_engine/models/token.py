from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    """
    Represents an extracted token term from a document or query string.
    
    Attributes:
        text (str): The extracted raw string term (e.g., "algorithm").
        position (int): The 0-based word sequence index of the token within the document.
                        Crucial for Phase 6 & Phase 9 Positional Inverted Index & Phrase Search.
        start_offset (int): The character start index in the original document content.
                            Crucial for Phase 14 UI snippet term highlighting.
        end_offset (int): The character end index in the original document content.
    """
    text: str
    position: int
    start_offset: int
    end_offset: int

    def __post_init__(self) -> None:
        """Validation of Token attributes."""
        if not isinstance(self.text, str):
            raise ValueError(f"Token text must be a string, got: {type(self.text)}")
        if not isinstance(self.position, int) or self.position < 0:
            raise ValueError(f"Token position must be a non-negative integer, got: {self.position}")
        if not isinstance(self.start_offset, int) or self.start_offset < 0:
            raise ValueError(f"Token start_offset must be a non-negative integer, got: {self.start_offset}")
        if not isinstance(self.end_offset, int) or self.end_offset < self.start_offset:
            raise ValueError(f"Token end_offset must be >= start_offset, got: {self.end_offset}")

    def __repr__(self) -> str:
        return f"<Token '{self.text}' pos={self.position} span=[{self.start_offset}:{self.end_offset}]>"
