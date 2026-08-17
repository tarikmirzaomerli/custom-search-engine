import React from 'react';
import { AlertCircle } from 'lucide-react';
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
  } = useSearch();

  const handleSelectExample = (q: string) => {
    setQuery(q);
    executeSearch(q, ranker, topK);
  };

  const isSearchResultsView = hasSearched || loading || error || (searchResponse && searchResponse.results.length > 0);
  const feedbackMsg = searchResponse?.query_analysis?.feedback_message;

  return (
    <div className="tarik-app">
      {!isSearchResultsView ? (
        // Homepage Layout
        <>
          <Header healthStatus={healthStatus} onGoHome={clearSearch} />
          <main className="main-content-area">
            <div className="homepage-landing">
              <div className="landing-brand">
                <h1 className="landing-title">Tarık Search</h1>
                <p className="landing-subtitle">Search through 301 computer science technical documents</p>
              </div>

              <div className="landing-search-wrapper">
                <SearchBar
                  query={query}
                  setQuery={setQuery}
                  onSearch={(q) => executeSearch(q, ranker, topK)}
                  onClear={clearSearch}
                  loading={loading}
                  history={history}
                  clearHistory={clearHistory}
                />
              </div>

              <RankerSelector
                ranker={ranker}
                setRanker={setRanker}
                topK={topK}
                setTopK={setTopK}
                disabled={loading}
              />

              <EmptyState onSelectQuery={handleSelectExample} />
            </div>
          </main>
        </>
      ) : (
        // Search Results Layout
        <>
          <Header healthStatus={healthStatus} onGoHome={clearSearch} isCompact>
            <SearchBar
              query={query}
              setQuery={setQuery}
              onSearch={(q) => executeSearch(q, ranker, topK)}
              onClear={clearSearch}
              loading={loading}
              history={history}
              clearHistory={clearHistory}
              isCompact
            />
          </Header>

          <main className="main-content-area">
            <div className="results-page-container">
              <RankerSelector
                ranker={ranker}
                setRanker={setRanker}
                topK={topK}
                setTopK={setTopK}
                disabled={loading}
              />

              {feedbackMsg && (
                <div className="query-feedback-banner" role="alert">
                  <AlertCircle size={16} className="icon-feedback" />
                  <span>{feedbackMsg}</span>
                </div>
              )}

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
            </div>
          </main>
        </>
      )}
    </div>
  );
};

export default App;
