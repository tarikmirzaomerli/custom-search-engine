from typing import List, Optional, Set

from search_engine.pipeline.tokenizer import RegexTokenizer


class SnippetGenerator:
    """
    Generates text snippets from raw document content.
    
    Uses character offsets (start_offset, end_offset) from tokenization
    to pinpoint the first matching query term and extract a surrounding window.
    """

    def __init__(self, window_size: int = 120) -> None:
        self.window_size = window_size
        self._tokenizer = RegexTokenizer()

    def generate(self, content: str, matched_terms: List[str]) -> str:
        """
        Generates a snippet string from content based on matched_terms.
        
        If content is empty or no terms match, returns initial portion of content.
        """
        if not content or not content.strip():
            return ""

        if not matched_terms:
            snippet = content[: self.window_size].strip()
            return f"{snippet}..." if len(content) > self.window_size else snippet

        matched_set: Set[str] = {t.lower() for t in matched_terms}

        # Tokenize content to get character offsets
        raw_tokens = self._tokenizer.tokenize(content)

        # Find first token matching any of the matched_terms
        anchor_start = -1
        anchor_end = -1
        for token in raw_tokens:
            if token.text.lower() in matched_set:
                anchor_start = token.start_offset
                anchor_end = token.end_offset
                break

        if anchor_start == -1:
            # Fallback if offsets not found via tokenizer
            snippet = content[: self.window_size].strip()
            return f"{snippet}..." if len(content) > self.window_size else snippet

        # Compute window bounds centered around anchor term
        half_window = self.window_size // 2
        start_idx = max(0, anchor_start - half_window)
        end_idx = min(len(content), anchor_end + half_window)

        # Adjust start_idx to word boundary if possible
        if start_idx > 0:
            space_pos = content.rfind(" ", max(0, start_idx - 15), start_idx + 5)
            if space_pos != -1:
                start_idx = space_pos + 1

        # Adjust end_idx to word boundary if possible
        if end_idx < len(content):
            space_pos = content.find(" ", end_idx - 5, min(len(content), end_idx + 15))
            if space_pos != -1:
                end_idx = space_pos

        snippet_text = content[start_idx:end_idx].replace("\n", " ").strip()

        prefix = "..." if start_idx > 0 else ""
        suffix = "..." if end_idx < len(content) else ""

        return f"{prefix}{snippet_text}{suffix}"
