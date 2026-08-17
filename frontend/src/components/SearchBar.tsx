import React, { useState, useRef, useEffect } from 'react';
import { Search, X, Clock } from 'lucide-react';

interface SearchBarProps {
  query: string;
  setQuery: (q: string) => void;
  onSearch: (q?: string) => void;
  onClear: () => void;
  loading: boolean;
  history: string[];
  clearHistory: () => void;
  isCompact?: boolean;
}

export const SearchBar: React.FC<SearchBarProps> = ({
  query,
  setQuery,
  onSearch,
  onClear,
  loading,
  history,
  clearHistory,
  isCompact = false,
}) => {
  const [showHistory, setShowHistory] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !loading) {
      setShowHistory(false);
      onSearch(query);
    }
  };

  const handleClearClick = () => {
    setShowHistory(false);
    onClear();
  };

  const handleSelectHistoryItem = (item: string) => {
    setQuery(item);
    setShowHistory(false);
    onSearch(item);
  };

  // Close history dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setShowHistory(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className={`search-box-container ${isCompact ? 'compact' : ''}`} ref={containerRef}>
      <form onSubmit={handleSubmit} className="search-box-form" role="search">
        <div className="search-input-field">
          <Search size={18} className="icon-search-left" />
          <input
            type="text"
            className="main-search-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onFocus={() => setShowHistory(true)}
            placeholder="Search algorithms, data structures, databases..."
            aria-label="Search query"
            disabled={loading}
            autoComplete="off"
          />
          {query && (
            <button
              type="button"
              className="btn-clear-x"
              onClick={handleClearClick}
              aria-label="Clear search"
              title="Clear search"
            >
              <X size={18} />
            </button>
          )}
        </div>
        <button
          type="submit"
          className="btn-submit-search"
          disabled={loading || !query.trim()}
          aria-label="Submit search"
        >
          {loading ? <span className="spinner-sm" /> : 'Search'}
        </button>
      </form>

      {showHistory && history.length > 0 && (
        <div className="history-dropdown" role="menu">
          <div className="history-dropdown-header">
            <span>Recent searches</span>
            <button
              type="button"
              className="btn-clear-history-text"
              onClick={clearHistory}
              aria-label="Clear search history"
            >
              Clear
            </button>
          </div>
          <ul className="history-list">
            {history.map((item, idx) => (
              <li key={idx}>
                <button
                  type="button"
                  className="history-item-btn"
                  onClick={() => handleSelectHistoryItem(item)}
                >
                  <Clock size={14} className="icon-history" />
                  <span>{item}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};
