import React from 'react';

export const LoadingState: React.FC = () => {
  return (
    <div className="loading-container" aria-live="polite" aria-label="Searching">
      <div className="skeleton-card">
        <div className="skeleton-line skeleton-title" />
        <div className="skeleton-line skeleton-meta" />
        <div className="skeleton-line skeleton-body" />
        <div className="skeleton-line skeleton-body short" />
      </div>
      <div className="skeleton-card">
        <div className="skeleton-line skeleton-title" />
        <div className="skeleton-line skeleton-meta" />
        <div className="skeleton-line skeleton-body" />
      </div>
    </div>
  );
};
