import React from 'react';
import { Sparkles } from 'lucide-react';

interface EmptyStateProps {
  onSelectQuery: (q: string) => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ onSelectQuery }) => {
  const exampleQueries = [
    'binary search',
    'dijkstra algorithm',
    'virtual memory paging',
    'tcp ip protocol',
    'hash table map',
    'garbage collection',
  ];

  return (
    <div className="empty-state-card">
      <div className="empty-icon-wrapper">
        <Sparkles size={32} className="icon-purple" />
      </div>
      <h3 className="empty-title">Search the Knowledge Base</h3>
      <p className="empty-description">
        Search across 39 computer science technical documents using Baseline, TF-IDF, BM25, and BM25 + Metadata Boost ranking models.
      </p>

      <div className="example-queries-section">
        <span className="example-label">Try an example query:</span>
        <div className="example-chips">
          {exampleQueries.map((query, idx) => (
            <button
              key={idx}
              type="button"
              className="chip-example"
              onClick={() => onSelectQuery(query)}
            >
              {query}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};
