import React, { useState, useRef, useEffect } from 'react';
import { Search, X, Clock, Sparkles } from 'lucide-react';
import { fetchSuggestions } from '../api/searchApi';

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
  const [showDropdown, setShowDropdown] = useState(false);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [selectedIndex, setSelectedIndex] = useState<number>(-1);
  const containerRef = useRef<HTMLDivElement>(null);

  // Debounced suggestions fetch
  useEffect(() => {
    if (!query || query.trim().length < 2) {
      setSuggestions([]);
      setSelectedIndex(-1);
      return;
    }

    const timer = setTimeout(async () => {
      try {
        const res = await fetchSuggestions(query, 5);
        setSuggestions(res.suggestions || []);
      } catch {
        setSuggestions([]);
      }
    }, 150);

    return () => clearTimeout(timer);
  }, [query]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (loading) return;

    if (selectedIndex >= 0 && suggestions[selectedIndex]) {
      const selected = suggestions[selectedIndex];
      setQuery(selected);
      setShowDropdown(false);
      onSearch(selected);
      return;
    }

    if (query.trim()) {
      setShowDropdown(false);
      onSearch(query);
    }
  };

  const handleClearClick = () => {
    setShowDropdown(false);
    setSuggestions([]);
    setSelectedIndex(-1);
    onClear();
  };

  const handleSelectSuggestion = (item: string) => {
    setQuery(item);
    setShowDropdown(false);
    onSearch(item);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (!showDropdown) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        setShowDropdown(true);
      }
      return;
    }

    const totalItems = suggestions.length > 0 ? suggestions.length : history.length;
    if (totalItems === 0) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setSelectedIndex((prev) => (prev + 1 < totalItems ? prev + 1 : 0));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setSelectedIndex((prev) => (prev > 0 ? prev - 1 : totalItems - 1));
    } else if (e.key === 'Escape') {
      setShowDropdown(false);
      setSelectedIndex(-1);
    }
  };

  // Close dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setShowDropdown(false);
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
            onFocus={() => setShowDropdown(true)}
            onKeyDown={handleKeyDown}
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

      {showDropdown && (suggestions.length > 0 || history.length > 0) && (
        <div className="history-dropdown" role="menu">
          {suggestions.length > 0 ? (
            <>
              <div className="history-dropdown-header">
                <span>Suggestions</span>
              </div>
              <ul className="history-list">
                {suggestions.map((item, idx) => (
                  <li key={idx} className={selectedIndex === idx ? 'selected-item' : ''}>
                    <button
                      type="button"
                      className="history-item-btn"
                      onClick={() => handleSelectSuggestion(item)}
                    >
                      <Sparkles size={14} className="icon-history icon-sparkle" />
                      <span>{item}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            history.length > 0 && (
              <>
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
                    <li key={idx} className={selectedIndex === idx ? 'selected-item' : ''}>
                      <button
                        type="button"
                        className="history-item-btn"
                        onClick={() => handleSelectSuggestion(item)}
                      >
                        <Clock size={14} className="icon-history" />
                        <span>{item}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </>
            )
          )}
        </div>
      )}
    </div>
  );
};
