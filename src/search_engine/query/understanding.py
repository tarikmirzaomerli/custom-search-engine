from dataclasses import dataclass, field
from enum import Enum
import re
from typing import List, Optional, Set


class QueryType(str, Enum):
    EXACT_TERM = "exact_term"
    CONCEPTUAL = "conceptual"
    QUESTION = "question"
    COMPARISON = "comparison"
    DEFINITION = "definition"
    BROAD = "broad"
    UNKNOWN = "unknown"


@dataclass
class QueryAnalysis:
    """
    Structured representation of query understanding analysis.
    """
    original_query: str
    normalized_query: str
    tokens: List[str]
    detected_terms: List[str]
    query_type: str
    is_weak_query: bool = False
    feedback_message: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "original_query": self.original_query,
            "normalized_query": self.normalized_query,
            "tokens": self.tokens,
            "detected_terms": self.detected_terms,
            "query_type": self.query_type,
            "is_weak_query": self.is_weak_query,
            "feedback_message": self.feedback_message,
        }


class QueryAnalyzer:
    """
    Deterministic CPU-based Query Understanding analyzer for technical Computer Science queries.
    Identifies query intent, key technical terms, and flags empty or overly broad queries.
    """

    KNOWN_EXACT_TERMS: Set[str] = {
        "dijkstra", "quicksort", "mergesort", "heapsort", "b-tree", "avl",
        "lru", "fifo", "hashmap", "hashtable", "trie", "regex", "automata",
        "paxos", "raft", "semaphore", "mutex", "deadlock", "paging", "cache",
        "compiler", "interpreter", "linker", "loader", "posix", "socket",
        "http", "tcp", "udp", "ip", "dns", "b-plus-tree", "red-black-tree",
        "kahn", "prim", "kruskal", "bellman-ford", "floyd-warshall"
    }

    VERY_BROAD_TERMS: Set[str] = {
        "tree", "computer", "algorithm", "memory", "system", "data", "code",
        "program", "network", "logic", "structure", "file", "process", "thread",
        "graph", "sort", "search", "storage", "hardware", "software", "database"
    }

    QUESTION_STARTERS = (
        "what", "how", "why", "where", "when", "which", "can", "is", "does", "do", "explain"
    )

    COMPARISON_KEYWORDS = (
        " vs ", " versus ", " difference ", " compared to ", " compare ", " or "
    )

    DEFINITION_KEYWORDS = (
        "definition", "define", "meaning of", "is defined as", "what is", "what are"
    )

    def analyze(self, query: str) -> QueryAnalysis:
        raw_query = query if query is not None else ""
        clean_q = raw_query.strip()
        lower_q = clean_q.lower()

        # Tokenize basic words
        tokens = re.findall(r"\b[a-zA-Z0-9_\-']+\b", lower_q)

        if not clean_q or len(clean_q) <= 1:
            return QueryAnalysis(
                original_query=raw_query,
                normalized_query=lower_q,
                tokens=tokens,
                detected_terms=[],
                query_type=QueryType.UNKNOWN.value,
                is_weak_query=True,
                feedback_message="Your query is very short or empty. Please enter a technical term.",
            )

        # 1. Broad / Weak query check
        if lower_q in self.VERY_BROAD_TERMS or (len(tokens) == 1 and lower_q in self.VERY_BROAD_TERMS):
            return QueryAnalysis(
                original_query=raw_query,
                normalized_query=lower_q,
                tokens=tokens,
                detected_terms=[lower_q],
                query_type=QueryType.BROAD.value,
                is_weak_query=True,
                feedback_message=f"Your query '{clean_q}' is very broad. Consider adding technical details (e.g., '{clean_q} traversal', 'binary {clean_q}').",
            )

        # 2. Definition check
        if any(kw in lower_q for kw in self.DEFINITION_KEYWORDS):
            q_type = QueryType.DEFINITION.value
        # 3. Question check
        elif lower_q.startswith(self.QUESTION_STARTERS):
            q_type = QueryType.QUESTION.value
        # 4. Comparison check
        elif any(kw in lower_q for kw in self.COMPARISON_KEYWORDS):
            q_type = QueryType.COMPARISON.value
        # 5. Exact term check
        elif lower_q in self.KNOWN_EXACT_TERMS or (len(tokens) == 1 and not lower_q.startswith(self.QUESTION_STARTERS)):
            q_type = QueryType.EXACT_TERM.value
        # 6. Conceptual check
        elif len(tokens) >= 2:
            q_type = QueryType.CONCEPTUAL.value
        else:
            q_type = QueryType.UNKNOWN.value

        # Filter meaningful terms
        detected = [t for t in tokens if len(t) > 1 and t not in {"what", "is", "a", "an", "the", "how", "why", "to", "in", "of", "and", "or"}]

        return QueryAnalysis(
            original_query=raw_query,
            normalized_query=lower_q,
            tokens=tokens,
            detected_terms=detected,
            query_type=q_type,
            is_weak_query=False,
            feedback_message=None,
        )
