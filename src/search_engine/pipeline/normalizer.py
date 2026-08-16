from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterable, List, Optional, Set, Union

from search_engine.models.token import Token


def turkish_lowercase(text: str) -> str:
    """
    Performs locale-aware Turkish lowercasing.
    Specifically maps:
      'İ' -> 'i', 'I' -> 'ı', 'Ç' -> 'ç', 'Ğ' -> 'ğ', 'Ö' -> 'ö', 'Ş' -> 'ş', 'Ü' -> 'ü'
    Standard Python str.lower() converts 'I' to 'i' (English behavior).
    """
    if not text:
        return ""
    
    # Custom mapping dictionary for Turkish capital letters
    tr_map = {
        ord("İ"): "i",
        ord("I"): "ı",
        ord("Ç"): "ç",
        ord("Ğ"): "ğ",
        ord("Ö"): "ö",
        ord("Ş"): "ş",
        ord("Ü"): "ü",
    }
    
    # Translate Turkish specific characters first, then apply standard lower for rest
    return text.translate(tr_map).lower()


class BaseNormalizerStep(ABC):
    """
    Abstract Base Class for a single normalization step in the pipeline.
    """

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled

    @abstractmethod
    def process(self, tokens: List[Token]) -> List[Token]:
        """
        Processes a list of tokens and returns the normalized/filtered list.
        """
        pass


class LowercaseStep(BaseNormalizerStep):
    """
    Normalization step that converts token text to lowercase.
    Supports optional Turkish locale-aware lowercasing.
    """

    def __init__(self, turkish_aware: bool = True, enabled: bool = True) -> None:
        super().__init__(enabled=enabled)
        self.turkish_aware = turkish_aware

    def process(self, tokens: List[Token]) -> List[Token]:
        if not self.enabled or not tokens:
            return tokens

        normalized_tokens: List[Token] = []
        for token in tokens:
            if self.turkish_aware:
                lower_text = turkish_lowercase(token.text)
            else:
                lower_text = token.text.lower()

            # Preserve offsets and position, only update text
            normalized_tokens.append(
                Token(
                    text=lower_text,
                    position=token.position,
                    start_offset=token.start_offset,
                    end_offset=token.end_offset,
                )
            )

        return normalized_tokens


class StopwordFilterStep(BaseNormalizerStep):
    """
    Normalization step that filters out stopwords.
    Maintains original token positions and character offsets.
    """

    def __init__(
        self,
        stopwords: Optional[Iterable[str]] = None,
        enabled: bool = True,
    ) -> None:
        super().__init__(enabled=enabled)
        self.stopwords: Set[str] = set()
        if stopwords:
            # Store all stopwords as lowercased strings for case-insensitive matching
            self.stopwords = {turkish_lowercase(s.strip()) for s in stopwords if s.strip()}

    def add_stopwords(self, words: Iterable[str]) -> None:
        """Adds additional words to the stopword set."""
        for w in words:
            if w.strip():
                self.stopwords.add(turkish_lowercase(w.strip()))

    def process(self, tokens: List[Token]) -> List[Token]:
        if not self.enabled or not tokens or not self.stopwords:
            return tokens

        filtered_tokens: List[Token] = []
        for token in tokens:
            # Match lowercased token text against stopword set
            token_lower = turkish_lowercase(token.text)
            if token_lower not in self.stopwords:
                filtered_tokens.append(token)

        return filtered_tokens


class StopwordProvider:
    """
    Utility class to load stopword lists from text files (EN & TR).
    """

    @staticmethod
    def load_from_file(file_path: Union[str, Path]) -> Set[str]:
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"Stopword file not found: {path}")

        stopwords = set()
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    stopwords.add(turkish_lowercase(line))
        return stopwords

    @classmethod
    def get_default_stopwords(cls, base_dir: Optional[Path] = None) -> Set[str]:
        """Loads default English and Turkish stopwords from data/stopwords directory."""
        if base_dir is None:
            # Try to resolve relative to package root
            base_dir = Path(__file__).parent.parent.parent.parent / "data" / "stopwords"

        all_stopwords = set()
        for lang in ["en.txt", "tr.txt"]:
            lang_path = base_dir / lang
            if lang_path.is_file():
                all_stopwords.update(cls.load_from_file(lang_path))
        return all_stopwords


class NormalizerPipeline:
    """
    Orchestrates multiple NormalizerStep components in sequence.
    Can be applied identically to both Document tokens and Query tokens.
    """

    def __init__(self, steps: Optional[List[BaseNormalizerStep]] = None) -> None:
        self.steps: List[BaseNormalizerStep] = steps if steps is not None else []

    def add_step(self, step: BaseNormalizerStep) -> "NormalizerPipeline":
        """Appends a new normalization step to the pipeline."""
        self.steps.append(step)
        return self

    def process(self, tokens: List[Token]) -> List[Token]:
        """
        Executes all enabled steps sequentially on the token stream.
        """
        current_tokens = tokens
        for step in self.steps:
            if step.enabled:
                current_tokens = step.process(current_tokens)
        return current_tokens

    @classmethod
    def create_default_pipeline(
        self,
        turkish_aware: bool = True,
        enable_stopwords: bool = True,
        stopwords_dir: Optional[Path] = None,
    ) -> "NormalizerPipeline":
        """
        Factory method creating a standard default IR NormalizerPipeline:
          1. LowercaseStep (Turkish-aware)
          2. StopwordFilterStep (English & Turkish)
        """
        pipeline = NormalizerPipeline()
        pipeline.add_step(LowercaseStep(turkish_aware=turkish_aware, enabled=True))

        stopwords = StopwordProvider.get_default_stopwords(base_dir=stopwords_dir)
        pipeline.add_step(StopwordFilterStep(stopwords=stopwords, enabled=enable_stopwords))

        return pipeline
