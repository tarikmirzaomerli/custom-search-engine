import React, { useCallback, useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import { AddDocumentModal } from './components/AddDocumentModal';
import { CompareView } from './components/CompareView';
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
import { compareRankers, fetchDocumentById, fetchDocumentStats } from './api/searchApi';
import { useSearch } from './hooks/useSearch';
import type {
  CompareResponse,
  CreateDocumentResponse,
  DocumentDetailResponse,
  Ranker,
} from './types/search';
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

  // Side-by-side Compare Lab states
  const [isCompareMode, setIsCompareMode] = useState<boolean>(false);
  const [leftRanker, setLeftRanker] = useState<Ranker>('bm25');
  const [rightRanker, setRightRanker] = useState<Ranker>('quality_adaptive_ranker');
  const [compareResponse, setCompareResponse] = useState<CompareResponse | null>(null);
  const [compareLoading, setCompareLoading] = useState<boolean>(false);
  const [compareError, setCompareError] = useState<string | null>(null);

  const runComparison = useCallback(
    async (q: string, left: Ranker, right: Ranker, k: number) => {
      const clean = q.trim();
      if (!clean) return;
      setCompareLoading(true);
      setCompareError(null);
      try {
        const res = await compareRankers(clean, left, right, k);
        setCompareResponse(res);
      } catch (err) {
        setCompareError(err instanceof Error ? err.message : 'Comparison failed.');
      } finally {
        setCompareLoading(false);
      }
    },
    []
  );

  const handleToggleCompareMode = () => {
    setIsCompareMode((prev) => {
      const next = !prev;
      const activeQ = (searchResponse?.query || query).trim();
      if (next && activeQ) {
        runComparison(activeQ, leftRanker, rightRanker, topK);
      }
      return next;
    });
  };

  const handleRunQuery = (q?: string) => {
    const targetQuery = q ?? query;
    if (isCompareMode) {
      runComparison(targetQuery, leftRanker, rightRanker, topK);
    }
    executeSearch(targetQuery, ranker, topK);
  };

  const handleChangeLeftRanker = (newLeft: Ranker) => {
    setLeftRanker(newLeft);
    const activeQ = (compareResponse?.query || searchResponse?.query || query).trim();
    if (activeQ) runComparison(activeQ, newLeft, rightRanker, topK);
  };

  const handleChangeRightRanker = (newRight: Ranker) => {
    setRightRanker(newRight);
    const activeQ = (compareResponse?.query || searchResponse?.query || query).trim();
    if (activeQ) runComparison(activeQ, leftRanker, newRight, topK);
  };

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
    handleRunQuery(q);
  };

  const isSearchResultsView =
    hasSearched ||
    loading ||
    error ||
    (searchResponse && searchResponse.results.length > 0) ||
    (isCompareMode && (compareLoading || compareResponse !== null));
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
            isCompareMode={isCompareMode}
            onToggleCompareMode={handleToggleCompareMode}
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
                  onSearch={handleRunQuery}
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
            isCompareMode={isCompareMode}
            onToggleCompareMode={handleToggleCompareMode}
            isCompact
          >
            <SearchBar
              query={query}
              setQuery={setQuery}
              onSearch={handleRunQuery}
              onClear={() => {
                setCompareResponse(null);
                setCompareError(null);
                clearSearch();
              }}
              loading={loading || compareLoading}
              history={history}
              clearHistory={clearHistory}
              isCompact
            />
          </Header>

          <main className="main-content-area">
            <div className={`results-page-container ${isCompareMode ? 'compare-wide' : ''}`}>
              {isCompareMode ? (
                <CompareView
                  compareResponse={compareResponse}
                  loading={compareLoading}
                  error={compareError}
                  leftRanker={leftRanker}
                  rightRanker={rightRanker}
                  onChangeLeftRanker={handleChangeLeftRanker}
                  onChangeRightRanker={handleChangeRightRanker}
                  onSelectDocument={handleOpenDocument}
                />
              ) : (
                <>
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
                </>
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
