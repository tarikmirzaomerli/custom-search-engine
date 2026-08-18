import { useCallback, useEffect, useRef, useState } from 'react';
import { fetchHealth, search } from '../api/searchApi';
import type { Ranker, SearchResponse } from '../types/search';

const HISTORY_KEY = 'tarik_search_history';
const MAX_HISTORY = 5;

export function useSearch() {
  const [query, setQuery] = useState<string>('');
  const [ranker, setRankerState] = useState<Ranker>('semantic');
  const [topK, setTopKState] = useState<number>(10);
  const [searchResponse, setSearchResponse] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [healthStatus, setHealthStatus] = useState<'online' | 'offline' | 'checking'>('checking');
  const [history, setHistory] = useState<string[]>([]);
  const [hasSearched, setHasSearched] = useState<boolean>(false);
  const initialLoadRef = useRef<boolean>(false);

  // Load search history from localStorage
  useEffect(() => {
    try {
      const saved = localStorage.getItem(HISTORY_KEY);
      if (saved) {
        setHistory(JSON.parse(saved));
      }
    } catch {
      // Ignore storage error
    }
  }, []);

  // Save query to history
  const saveToHistory = useCallback((q: string) => {
    const clean = q.trim();
    if (!clean) return;
    setHistory((prev) => {
      const filtered = prev.filter((item) => item.toLowerCase() !== clean.toLowerCase());
      const updated = [clean, ...filtered].slice(0, MAX_HISTORY);
      try {
        localStorage.setItem(HISTORY_KEY, JSON.stringify(updated));
      } catch {
        // Ignore storage error
      }
      return updated;
    });
  }, []);

  const clearHistory = useCallback(() => {
    setHistory([]);
    try {
      localStorage.removeItem(HISTORY_KEY);
    } catch {
      // Ignore storage error
    }
  }, []);

  // Health check on mount
  const checkHealth = useCallback(async () => {
    try {
      const res = await fetchHealth();
      if (res.status === 'ok') {
        setHealthStatus('online');
      } else {
        setHealthStatus('offline');
      }
    } catch {
      setHealthStatus('offline');
    }
  }, []);

  useEffect(() => {
    checkHealth();
  }, [checkHealth]);

  // Sync URL query state
  const syncUrlState = (q: string, r: Ranker, k: number) => {
    if (typeof window === 'undefined') return;
    const params = new URLSearchParams(window.location.search);
    if (q.trim()) {
      params.set('q', q.trim());
    } else {
      params.delete('q');
    }
    params.set('ranker', r);
    params.set('top_k', k.toString());
    const newSearch = params.toString();
    const newUrl = newSearch ? `${window.location.pathname}?${newSearch}` : window.location.pathname;
    window.history.pushState({ path: newUrl }, '', newUrl);
  };

  // Central clear search function
  const clearSearch = useCallback(() => {
    setQuery('');
    setSearchResponse(null);
    setHasSearched(false);
    setError(null);
    setLoading(false);

    if (typeof window !== 'undefined') {
      const params = new URLSearchParams(window.location.search);
      params.delete('q');
      const newSearch = params.toString();
      const newUrl = newSearch ? `${window.location.pathname}?${newSearch}` : window.location.pathname;
      window.history.pushState({ path: newUrl }, '', newUrl);
    }
  }, []);

  // Main execute search function
  const executeSearch = useCallback(
    async (searchQuery?: string, selectedRanker?: Ranker, selectedTopK?: number) => {
      const targetQuery = searchQuery !== undefined ? searchQuery : query;
      const targetRanker = selectedRanker !== undefined ? selectedRanker : ranker;
      const targetTopK = selectedTopK !== undefined ? selectedTopK : topK;

      const cleanQuery = targetQuery.trim();
      if (!cleanQuery) {
        clearSearch();
        return;
      }

      setLoading(true);
      setError(null);
      setHasSearched(true);
      setQuery(cleanQuery);
      if (selectedRanker) setRankerState(selectedRanker);
      if (selectedTopK) setTopKState(selectedTopK);

      syncUrlState(cleanQuery, targetRanker, targetTopK);
      saveToHistory(cleanQuery);

      try {
        const res = await search(cleanQuery, targetRanker, targetTopK);
        setSearchResponse(res);
        setHealthStatus('online');
      } catch (err: unknown) {
        setSearchResponse(null);
        if (err && typeof err === 'object' && 'message' in err) {
          setError(String((err as Error).message));
        } else {
          setError('An unexpected error occurred during search.');
        }
      } finally {
        setLoading(false);
      }
    },
    [query, ranker, topK, saveToHistory, clearSearch]
  );

  const setRanker = (newRanker: Ranker) => {
    setRankerState(newRanker);
    if (query.trim()) {
      executeSearch(query, newRanker, topK);
    }
  };

  const setTopK = (newTopK: number) => {
    setTopKState(newTopK);
    if (query.trim()) {
      executeSearch(query, ranker, newTopK);
    }
  };

  const retrySearch = () => {
    if (query.trim()) {
      executeSearch(query, ranker, topK);
    } else {
      checkHealth();
    }
  };

  // Parse URL on initial load ONCE
  useEffect(() => {
    if (initialLoadRef.current) return;
    initialLoadRef.current = true;

    if (typeof window === 'undefined') return;
    const urlParams = new URLSearchParams(window.location.search);
    const initialQ = urlParams.get('q');
    const initialRanker = urlParams.get('ranker') as Ranker | null;
    const initialTopK = urlParams.get('top_k');

    if (initialQ && initialQ.trim()) {
      const validRankers: Ranker[] = [
        'semantic',
        'quality_adaptive_ranker',
        'semantic_hybrid',
        'semantic_hybrid_v2',
        'adaptive_semantic_hybrid',
        'phase20_ranker',
        'hybrid',
        'bm25+boost',
        'bm25',
        'tfidf',
        'baseline',
      ];
      const r = initialRanker && validRankers.includes(initialRanker) ? initialRanker : 'semantic';
      const k = initialTopK ? parseInt(initialTopK, 10) : 10;
      const validK = [5, 10, 20].includes(k) ? k : 10;

      setQuery(initialQ);
      setRankerState(r);
      setTopKState(validK);
      executeSearch(initialQ, r, validK);
    }
  }, [executeSearch]);

  return {
    query,
    setQuery,
    clearSearch,
    ranker,
    setRanker,
    topK,
    setTopK,
    searchResponse,
    loading,
    error,
    healthStatus,
    history,
    clearHistory,
    hasSearched,
    executeSearch,
    retrySearch,
  };
}
