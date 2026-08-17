import React from 'react';
import { Search, X, Clock, Trash2 } from 'lucide-react';

interface SearchBarProps {
  query: string;
  setQuery: (q: string) => void;
  onSearch: (q?: string) => void;
  loading: boolean;
  history: string[];
  clearHistory: () => void;
}

export const SearchBar: React.FC<SearchBarProps> = ({
  query,
  setQuery,
  onSearch,
  loading,
  history,
  clearHistory,
}) => {
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !loading) {
      onSearch(query);
    }
  };

  const handleClearInput = () => {
    setQuery('');
  };

  return (
    <div className="search-bar-wrapper">
      <form onSubmit={handleSubmit} className="search-form" role="search">
        <div className="input-container">
          <Search size={20} className="search-input-icon" />
          <input
            type="text"
            className="search-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search algorithms, data structures, OS, databases..."
            aria-label="Search query"
            disabled={loading}
            autoComplete="off"
          />
          {query && !loading && (
            <button
              type="button"
              className="btn-icon-clear"
              onClick={handleClearInput}
              aria-label="Clear search input"
            >
              <X size={18} />
            </button>
          )}
        </div>
        <button
          type="submit"
          className="btn-search"
          disabled={loading || !query.trim()}
          aria-label="Submit search"
        >
          {loading ? (
            <span className="spinner" />
          ) : (
            <>
              <Search size={18} />
              <span>Search</span>
            </>
          )}
        </button>
      </form>

      {history.length > 0 && (
        <div className="history-bar">
          <div className="history-label">
            <Clock size={13} />
            <span>Recent:</span>
          </div>
          <div className="history-chips">
            {history.map((hItem, idx) => (
              <button
                key={idx}
                type="button"
                className="chip-history"
                onClick={() => {
                  setQuery(hItem);
                  onSearch(hItem);
                }}
                disabled={loading}
              >
                {hItem}
              </button>
            ))}
          </div>
          <button
            type="button"
            className="btn-clear-history"
            onClick={clearHistory}
            title="Clear search history"
            aria-label="Clear search history"
          >
            <Trash2 size={13} />
          </button>
        </div>
      )}
    </div>
  );
};
