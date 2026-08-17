from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from search_engine.query.understanding import QueryAnalysis, QueryType


@dataclass
class ExpansionResult:
    """
    Result of controlled query expansion.
    """
    original_query: str
    expanded_terms: List[str] = field(default_factory=list)
    expansion_applied: bool = False
    explanation: Optional[str] = None


class QueryExpander:
    """
    Controlled, deterministic CS Query Expander.
    Maps high-level conceptual queries to closely related canonical Computer Science technical terms.
    Guarantees maximum 2 expansion terms to prevent keyword OR explosions.
    """

    CONCEPT_MAPPINGS: Dict[str, List[str]] = {
        "ordered collection search": ["binary search", "search tree"],
        "virtual memory": ["paging", "page fault"],
        "graph traversal": ["bfs", "dfs"],
        "shortest path": ["dijkstra", "bellman ford"],
        "deadlock": ["bankers algorithm", "resource allocation"],
        "garbage collection": ["mark sweep", "reference counting"],
        "concurrency": ["multithreading", "semaphore"],
        "cache eviction": ["lru", "fifo"],
        "balanced tree": ["avl", "red black tree"],
        "sorting algorithm": ["quicksort", "mergesort"],
        "network protocol": ["tcp", "ip"],
    }

    def expand(self, analysis: QueryAnalysis) -> ExpansionResult:
        """
        Determines whether controlled expansion should be applied to the analyzed query.
        """
        if analysis.is_weak_query or analysis.query_type == QueryType.EXACT_TERM.value:
            return ExpansionResult(
                original_query=analysis.original_query,
                expanded_terms=[],
                expansion_applied=False,
                explanation=None,
            )

        lower_q = analysis.normalized_query

        for concept, expansions in self.CONCEPT_MAPPINGS.items():
            if concept in lower_q or all(term in lower_q for term in concept.split()):
                return ExpansionResult(
                    original_query=analysis.original_query,
                    expanded_terms=expansions,
                    expansion_applied=True,
                    explanation=f"Expanded concept '{concept}' with related technical terms: {', '.join(expansions)}.",
                )

        return ExpansionResult(
            original_query=analysis.original_query,
            expanded_terms=[],
            expansion_applied=False,
            explanation=None,
        )
