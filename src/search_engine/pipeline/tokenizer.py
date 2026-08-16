from abc import ABC, abstractmethod
import re
from typing import List

from search_engine.models.token import Token


class BaseTokenizer(ABC):
    """
    Abstract Base Class for all Tokenizer implementations in the Search Engine.
    """

    @abstractmethod
    def tokenize(self, text: str) -> List[Token]:
        """
        Splits input raw text into a list of Token objects.
        
        Args:
            text (str): Raw text content to tokenize.
            
        Returns:
            List[Token]: List of Token objects containing text, position, and offsets.
        """
        pass


class WhitespaceTokenizer(BaseTokenizer):
    r"""
    Simple Tokenizer that splits text strictly based on contiguous whitespace sequences (\s+).
    Leaves punctuation attached to adjacent words.
    Useful for baseline benchmarking and comparing with RegexTokenizer.
    """

    def __init__(self) -> None:
        # Regex matching any non-whitespace sequence
        self._pattern = re.compile(r"\S+", re.UNICODE)

    def tokenize(self, text: str) -> List[Token]:
        if not text or not isinstance(text, str):
            return []

        tokens: List[Token] = []
        position = 0

        for match in self._pattern.finditer(text):
            token_text = match.group()
            start_offset = match.start()
            end_offset = match.end()

            tokens.append(
                Token(
                    text=token_text,
                    position=position,
                    start_offset=start_offset,
                    end_offset=end_offset,
                )
            )
            position += 1

        return tokens


class RegexTokenizer(BaseTokenizer):
    r"""
    Production-grade Information Retrieval Tokenizer using regular expressions.
    Strips punctuation marks and extracts contiguous alphanumeric word terms,
    fully supporting Unicode characters (including Turkish letters ç, ğ, ı, ö, ş, ü).
    
    Default Regex Pattern: r'[^\W_]+'
    - Matches sequences of Unicode word characters excluding underscores if desired,
      or r'\b\w+\b' for standard word boundary matching.
    """

    DEFAULT_PATTERN = r"[^\W_]+"

    def __init__(self, pattern: str = DEFAULT_PATTERN) -> None:
        self.pattern_str = pattern
        self._pattern = re.compile(pattern, re.UNICODE)

    def tokenize(self, text: str) -> List[Token]:
        if not text or not isinstance(text, str):
            return []

        tokens: List[Token] = []
        position = 0

        for match in self._pattern.finditer(text):
            token_text = match.group()
            start_offset = match.start()
            end_offset = match.end()

            tokens.append(
                Token(
                    text=token_text,
                    position=position,
                    start_offset=start_offset,
                    end_offset=end_offset,
                )
            )
            position += 1

        return tokens
