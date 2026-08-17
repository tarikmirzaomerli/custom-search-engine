import React from 'react';
import type { SearchResult as SearchResultType } from '../types/search';
import { highlightQueryTerms } from '../utils/highlight';

interface SearchResultItemProps {
  result: SearchResultType;
  query: string;
}

export const SearchResultItem: React.FC<SearchResultItemProps> = ({ result, query }) => {
  return (
    <article className="search-result-entry">
      <div className="entry-header">
        <h2 className="entry-title">
          <a href={`#doc-${result.doc_id}`} onClick={(e) => e.preventDefault()}>
            {highlightQueryTerms(result.title, query)}
          </a>
        </h2>
        <div className="entry-meta">
          <span className="entry-category">{result.category}</span>
          <span className="entry-dot">•</span>
          <span className="entry-doc-id">Document #{result.doc_id}</span>
        </div>
      </div>

      <p className="entry-snippet">{highlightQueryTerms(result.snippet, query)}</p>

      <div className="entry-footer">
        <span className="entry-score" title="Raw relevance score from Search Engine">
          Score: {result.score.toFixed(4)}
        </span>
      </div>
    </article>
  );
};

interface SearchResultsProps {
  results: SearchResultType[];
  query: string;
}

export const SearchResults: React.FC<SearchResultsProps> = ({ results, query }) => {
  return (
    <div className="search-results-list" role="feed" aria-label="Search results list">
      {results.map((res) => (
        <SearchResultItem key={res.doc_id} result={res} query={query} />
      ))}
    </div>
  );
};
