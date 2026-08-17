from collections import OrderedDict
import copy
import hashlib
from typing import Any, Dict, List, Optional, Tuple

from search_engine.models.search_result import SearchResult


class SearchResultCache:
    """
    In-Memory LRU Cache for full Search Engine query results.
    Bypasses candidate retrieval, embedding calculation, and ranking on cache HIT.
    
    Automatic Invalidation: Uses document corpus fingerprint (hash of document IDs + count).
    Immutable Output: Returns deep copies of SearchResult objects to avoid caller side-effects.
    """

    def __init__(self, max_size: int = 256, enabled: bool = True) -> None:
        self.max_size: int = max_size
        self.enabled: bool = enabled
        self._cache: OrderedDict[Tuple[str, str, int, int, str], Dict[str, Any]] = OrderedDict()
        self._hits: int = 0
        self._misses: int = 0

    @staticmethod
    def compute_corpus_fingerprint(doc_store: Any) -> str:
        """
        Computes a deterministic MD5 hash fingerprint of the current document store state.
        """
        if doc_store is None or len(doc_store) == 0:
            return "empty_corpus"
        
        # Sort doc_ids for deterministic fingerprinting
        all_ids = sorted([doc.doc_id for doc in doc_store.get_all()])
        payload = f"{len(all_ids)}:{','.join(str(i) for i in all_ids[:50])}:{all_ids[-1] if all_ids else 0}"
        return hashlib.md5(payload.encode("utf-8")).hexdigest()

    def make_key(
        self,
        normalized_query: str,
        ranker_name: str,
        top_k: int,
        candidate_k: int,
        corpus_fingerprint: str,
        boost_enabled: bool = False,
    ) -> Tuple[str, str, int, int, str, bool]:
        q_clean = normalized_query.strip().lower() if normalized_query else ""
        r_clean = ranker_name.strip().lower() if ranker_name else "baseline"
        return (q_clean, r_clean, top_k, candidate_k, corpus_fingerprint, boost_enabled)

    def get(
        self,
        normalized_query: str,
        ranker_name: str,
        top_k: int,
        candidate_k: int,
        corpus_fingerprint: str,
        boost_enabled: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """
        Returns deepcopy of cached result dictionary if present and cache is enabled.
        """
        if not self.enabled:
            return None

        key = self.make_key(normalized_query, ranker_name, top_k, candidate_k, corpus_fingerprint, boost_enabled)
        if key in self._cache:
            self._hits += 1
            self._cache.move_to_end(key)
            cached_data = self._cache[key]
            # Deepcopy search results to prevent caller side-effects
            return {
                "results": [copy.deepcopy(r) for r in cached_data["results"]],
                "explanation": copy.deepcopy(cached_data.get("explanation")),
                "query_analysis": copy.deepcopy(cached_data.get("query_analysis")),
                "suggestions": copy.deepcopy(cached_data.get("suggestions", [])),
                "cache_hit": True,
            }

        self._misses += 1
        return None

    def put(
        self,
        normalized_query: str,
        ranker_name: str,
        top_k: int,
        candidate_k: int,
        corpus_fingerprint: str,
        results: List[SearchResult],
        explanation: Any = None,
        query_analysis: Any = None,
        suggestions: Optional[List[str]] = None,
        boost_enabled: bool = False,
    ) -> None:
        """
        Stores search execution output in cache.
        """
        if not self.enabled or not normalized_query:
            return

        key = self.make_key(normalized_query, ranker_name, top_k, candidate_k, corpus_fingerprint, boost_enabled)
        if key in self._cache:
            self._cache.move_to_end(key)

        self._cache[key] = {
            "results": [copy.deepcopy(r) for r in results],
            "explanation": copy.deepcopy(explanation),
            "query_analysis": copy.deepcopy(query_analysis),
            "suggestions": copy.deepcopy(suggestions if suggestions else []),
        }

        if len(self._cache) > self.max_size:
            self._cache.popitem(last=False)

    def invalidate_stale(self, current_fingerprint: str) -> int:
        """
        Removes all entries that do not match the current corpus fingerprint.
        """
        invalid_keys = [k for k in self._cache.keys() if k[4] != current_fingerprint]
        for k in invalid_keys:
            del self._cache[k]
        return len(invalid_keys)

    def clear(self) -> None:
        """Flushes all entries from cache and resets statistics."""
        self._cache.clear()

    def reset_stats(self) -> None:
        """Resets hit and miss counters."""
        self._hits = 0
        self._misses = 0

    def get_stats(self) -> Dict[str, float]:
        """Returns cache statistics."""
        total = self._hits + self._misses
        hit_rate = (self._hits / float(total)) if total > 0 else 0.0
        miss_rate = (self._misses / float(total)) if total > 0 else 0.0
        return {
            "enabled": self.enabled,
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "total_requests": total,
            "hit_rate": round(hit_rate, 4),
            "miss_rate": round(miss_rate, 4),
        }
