from typing import List, Optional, Set
from search_engine.storage.document_store import DocumentStore


class SuggestionEngine:
    """
    Fast CPU-based local autocomplete suggestion engine over the 301 CS document corpus.
    Extracts canonical document titles, categories, and technical terms.
    """

    def __init__(self, doc_store: Optional[DocumentStore] = None):
        self.doc_store = doc_store
        self._suggestions_pool: Set[str] = set()
        if doc_store:
            self.build_index()

    def build_index(self) -> None:
        """Populates suggestions pool from stored document titles and categories."""
        if not self.doc_store:
            return

        self._suggestions_pool.clear()
        for doc in self.doc_store.get_all():
            if doc.title:
                self._suggestions_pool.add(doc.title)
            if doc.metadata and "category" in doc.metadata:
                cat = str(doc.metadata["category"])
                if cat and cat != "N/A":
                    self._suggestions_pool.add(f"{cat} Concepts")

        # Add common CS search terms
        common_terms = [
            "Virtual Memory Paging", "Virtual Machine Architecture", "Virtual Memory Management",
            "Binary Search Tree", "Binary Search Algorithm", "Quicksort Algorithm",
            "Merge Sort Overview", "Heap Sort Algorithm", "Dijkstra Shortest Path",
            "B-Tree Indexing", "LRU Cache Eviction", "Paxos Consensus", "Raft Consensus Algorithm",
            "Breadth First Search", "Depth First Search", "Graph Traversal Algorithms",
            "Relational Database Indexing", "Operating System Thread Scheduling"
        ]
        self._suggestions_pool.update(common_terms)

    def suggest(self, prefix: str, max_results: int = 5) -> List[str]:
        """
        Returns top matching suggestions for the given prefix or sub-query.
        """
        if not prefix or not prefix.strip():
            return []

        clean_p = prefix.strip().lower()

        # 1. Prefix matches first
        prefix_matches: List[str] = []
        substring_matches: List[str] = []

        for candidate in sorted(self._suggestions_pool):
            cand_lower = candidate.lower()
            if cand_lower.startswith(clean_p):
                prefix_matches.append(candidate)
            elif clean_p in cand_lower:
                substring_matches.append(candidate)

        results = prefix_matches + substring_matches
        # Deduplicate preserving order
        seen = set()
        deduped = []
        for item in results:
            if item.lower() not in seen:
                seen.add(item.lower())
                deduped.append(item)
            if len(deduped) >= max_results:
                break

        return deduped
