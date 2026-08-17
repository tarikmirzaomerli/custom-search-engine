import React from 'react';

export const LoadingState: React.FC = () => {
  return (
    <div className="loading-results-skeleton" aria-live="polite" aria-label="Searching">
      <div className="skeleton-item">
        <div className="sk-line sk-title" />
        <div className="sk-line sk-meta" />
        <div className="sk-line sk-body" />
      </div>
      <div className="skeleton-item">
        <div className="sk-line sk-title" />
        <div className="sk-line sk-meta" />
        <div className="sk-line sk-body" />
      </div>
      <div className="skeleton-item">
        <div className="sk-line sk-title" />
        <div className="sk-line sk-meta" />
        <div className="sk-line sk-body" />
      </div>
    </div>
  );
};
