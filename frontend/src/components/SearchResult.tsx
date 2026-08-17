import React from 'react';
import type { SearchResult as SearchResultType } from '../types/search';
import { highlightQueryTerms } from '../utils/highlight';
import { FileText, Tag, Award } from 'lucide-react';

interface SearchResultItemProps {
  result: SearchResultType;
  query: string;
}

export const SearchResultItem: React.FC<SearchResultItemProps> = ({ result, query }) => {
  const formattedRank = result.rank < 10 ? `0${result.rank}` : `${result.rank}`;

  return (
    <article className="result-card">
      <div className="result-card-header">
        <div className="rank-badge">#{formattedRank}</div>
        <div className="result-title-group">
          <h2 className="result-title">
            <FileText size={18} className="result-icon" />
            {highlightQueryTerms(result.title, query)}
          </h2>
        </div>
        <div className="result-score-badge" title="Raw relevance score from Search Engine ranker">
          <Award size={13} />
          <span>Score: {result.score.toFixed(4)}</span>
        </div>
      </div>

      <div className="result-meta">
        <span className="category-tag">
          <Tag size={12} />
          {result.category}
        </span>
        <span className="doc-id-tag">Doc #{result.doc_id}</span>
      </div>

      <p className="result-snippet">{highlightQueryTerms(result.snippet, query)}</p>
    </article>
  );
};

interface SearchResultsProps {
  results: SearchResultType[];
  query: string;
}

export const SearchResults: React.FC<SearchResultsProps> = ({ results, query }) => {
  return (
    <div className="results-list" role="feed" aria-label="Search results list">
      {results.map((res) => (
        <SearchResultItem key={res.doc_id} result={res} query={query} />
      ))}
    </div>
  );
};
