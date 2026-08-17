import React from 'react';
import { SearchX } from 'lucide-react';

interface NoResultsStateProps {
  query: string;
}

export const NoResultsState: React.FC<NoResultsStateProps> = ({ query }) => {
  return (
    <div className="no-results-card">
      <SearchX size={36} className="text-muted" />
      <h3 className="no-results-title">No results found for "{query}"</h3>
      <p className="no-results-suggestion">
        Try checking your spelling, using different keywords, or switching to another ranking model (e.g. BM25 + Metadata Boost).
      </p>
    </div>
  );
};
