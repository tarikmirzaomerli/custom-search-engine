import React from 'react';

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
    <div className="landing-topics">
      <span className="topics-label">Suggested searches:</span>
      <div className="topics-list">
        {exampleQueries.map((query, idx) => (
          <button
            key={idx}
            type="button"
            className="btn-topic-chip"
            onClick={() => onSelectQuery(query)}
          >
            {query}
          </button>
        ))}
      </div>
    </div>
  );
};
