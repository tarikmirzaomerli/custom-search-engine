import React from 'react';
import { EmptyState } from './components/EmptyState';
import { ErrorState } from './components/ErrorState';
import { Header } from './components/Header';
import { LoadingState } from './components/LoadingState';
import { NoResultsState } from './components/NoResultsState';
import { RankerSelector } from './components/RankerSelector';
import { SearchBar } from './components/SearchBar';
import { SearchResults } from './components/SearchResult';
import { SearchStats } from './components/SearchStats';
import { useSearch } from './hooks/useSearch';
import './styles/global.css';

export const App: React.FC = () => {
  const {
    query,
    setQuery,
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
  } = useSearch();

  const handleSelectExample = (q: string) => {
    setQuery(q);
    executeSearch(q, ranker, topK);
  };

  return (
    <div className="app-container">
      <Header healthStatus={healthStatus} />

      <main>
        <SearchBar
          query={query}
          setQuery={setQuery}
          onSearch={(q) => executeSearch(q, ranker, topK)}
          loading={loading}
          history={history}
          clearHistory={clearHistory}
        />

        <RankerSelector
          ranker={ranker}
          setRanker={setRanker}
          topK={topK}
          setTopK={setTopK}
          disabled={loading}
        />

        {loading && <LoadingState />}

        {!loading && error && <ErrorState message={error} onRetry={retrySearch} />}

        {!loading && !error && searchResponse && searchResponse.results.length > 0 && (
          <>
            <SearchStats
              totalResults={searchResponse.total_results}
              tookMs={searchResponse.took_ms}
              ranker={searchResponse.ranker}
            />
            <SearchResults results={searchResponse.results} query={searchResponse.query} />
          </>
        )}

        {!loading && !error && hasSearched && searchResponse && searchResponse.results.length === 0 && (
          <NoResultsState query={query} />
        )}

        {!loading && !error && !hasSearched && (
          <EmptyState onSelectQuery={handleSelectExample} />
        )}
      </main>
    </div>
  );
};

export default App;
