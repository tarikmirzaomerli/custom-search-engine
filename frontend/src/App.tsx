import React, { useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import { AddDocumentModal } from './components/AddDocumentModal';
import { DocumentModal } from './components/DocumentModal';
import { EmptyState } from './components/EmptyState';
import { ErrorState } from './components/ErrorState';
import { Header } from './components/Header';
import { LoadingState } from './components/LoadingState';
import { NoResultsState } from './components/NoResultsState';
import { RankerSelector } from './components/RankerSelector';
import { SearchBar } from './components/SearchBar';
import { SearchResults } from './components/SearchResult';
import { SearchStats } from './components/SearchStats';
import { fetchDocumentById, fetchDocumentStats } from './api/searchApi';
import { useSearch } from './hooks/useSearch';
import type { CreateDocumentResponse, DocumentDetailResponse } from './types/search';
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

  // Live corpus count & modal states
  const [totalDocuments, setTotalDocuments] = useState<number>(301);
  const [isAddModalOpen, setIsAddModalOpen] = useState<boolean>(false);
  const [isDocModalOpen, setIsDocModalOpen] = useState<boolean>(false);
  const [docLoading, setDocLoading] = useState<boolean>(false);
  const [docError, setDocError] = useState<string | null>(null);
  const [activeDocument, setActiveDocument] = useState<DocumentDetailResponse | null>(null);

  useEffect(() => {
    let active = true;
    fetchDocumentStats()
      ?.then((stats) => {
        if (active && typeof stats?.total_documents === 'number') {
          setTotalDocuments(stats.total_documents);
        }
      })
      .catch(() => {
        // Keep fallback 301 count if backend stats endpoint unavailable
      });
    return () => {
      active = false;
    };
  }, []);

  const handleOpenDocument = async (docId: number) => {
    setIsDocModalOpen(true);
    setDocLoading(true);
    setDocError(null);
    setActiveDocument(null);

    try {
      const detail = await fetchDocumentById(docId);
      setActiveDocument(detail);
    } catch (err) {
      setDocError(err instanceof Error ? err.message : `Failed to load document #${docId}.`);
    } finally {
      setDocLoading(false);
    }
  };

  const handleDocumentIndexed = (res: CreateDocumentResponse) => {
    setTotalDocuments(res.total_documents);
  };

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
          <Header
            healthStatus={healthStatus}
            onGoHome={clearSearch}
            onOpenAddDocument={() => setIsAddModalOpen(true)}
          />
          <main className="main-content-area">
            <div className="homepage-landing">
              <div className="landing-brand">
                <h1 className="landing-title">Tarık Search</h1>
                <p className="landing-subtitle">
                  Search through {totalDocuments} computer science technical documents
                </p>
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
          <Header
            healthStatus={healthStatus}
            onGoHome={clearSearch}
            onOpenAddDocument={() => setIsAddModalOpen(true)}
            isCompact
          >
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
                  <SearchResults
                    results={searchResponse.results}
                    query={searchResponse.query}
                    onSelectDocument={handleOpenDocument}
                  />
                </>
              )}

              {!loading && !error && hasSearched && searchResponse && searchResponse.results.length === 0 && (
                <NoResultsState query={query} />
              )}
            </div>
          </main>
        </>
      )}

      <DocumentModal
        isOpen={isDocModalOpen}
        loading={docLoading}
        error={docError}
        document={activeDocument}
        query={searchResponse?.query || query}
        onClose={() => setIsDocModalOpen(false)}
      />

      <AddDocumentModal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        onDocumentIndexed={handleDocumentIndexed}
        onSearchNewDocument={handleSelectExample}
      />
    </div>
  );
};

export default App;
