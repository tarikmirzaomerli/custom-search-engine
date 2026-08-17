import React from 'react';

interface NoResultsStateProps {
  query: string;
}

export const NoResultsState: React.FC<NoResultsStateProps> = ({ query }) => {
  return (
    <div className="no-results-box">
      <p className="no-results-title">
        No results found for <strong>"{query}"</strong>
      </p>
      <div className="no-results-tips">
        <p>Suggestions:</p>
        <ul>
          <li>Make sure all words are spelled correctly.</li>
          <li>Try using different keywords or broader terms.</li>
          <li>Try switching the ranking model (e.g. to BM25 + Metadata Boost).</li>
        </ul>
      </div>
    </div>
  );
};
