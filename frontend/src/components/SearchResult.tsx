import React, { useState } from 'react';
import type { SearchResult as SearchResultType } from '../types/search';
import { highlightQueryTerms } from '../utils/highlight';
import { ChevronDown, ChevronUp, HelpCircle, CheckCircle2 } from 'lucide-react';

interface SearchResultItemProps {
  result: SearchResultType;
  query: string;
  onSelectDocument?: (docId: number) => void;
}

export const SearchResultItem: React.FC<SearchResultItemProps> = ({
  result,
  query,
  onSelectDocument,
}) => {
  const [showExplanation, setShowExplanation] = useState(false);
  const exp = result.explanation;

  return (
    <article className="search-result-entry">
      <div className="entry-header">
        <h2 className="entry-title">
          <a
            href={`#doc-${result.doc_id}`}
            onClick={(e) => {
              e.preventDefault();
              onSelectDocument?.(result.doc_id);
            }}
          >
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

        {exp && (
          <button
            type="button"
            className="btn-toggle-explanation"
            onClick={() => setShowExplanation(!showExplanation)}
            aria-expanded={showExplanation}
            aria-label="Why this result?"
          >
            <HelpCircle size={14} className="icon-help" />
            <span>Why this result?</span>
            {showExplanation ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
        )}
      </div>

      {showExplanation && exp && (
        <div className="explanation-accordion-panel" role="region" aria-label="Match Explanation">
          <div className="explanation-reason-text">
            <strong>Match Reason:</strong> {exp.reason || 'Relevant search match'}
          </div>

          <div className="explanation-badges">
            {exp.semantic_similarity !== undefined && exp.semantic_similarity !== null && exp.semantic_similarity >= 0.4 && (
              <span className="exp-badge badge-semantic">
                <CheckCircle2 size={12} /> Semantic Match ({(exp.semantic_similarity * 100).toFixed(1)}%)
              </span>
            )}
            {exp.title_match && (
              <span className="exp-badge badge-title">
                <CheckCircle2 size={12} /> Title Match
              </span>
            )}
            {exp.phrase_match && (
              <span className="exp-badge badge-phrase">
                <CheckCircle2 size={12} /> Phrase Match
              </span>
            )}
            {exp.matched_terms && exp.matched_terms.length > 0 && (
              <span className="exp-badge badge-terms">
                Terms: {exp.matched_terms.slice(0, 4).join(', ')}
              </span>
            )}
          </div>

          <div className="explanation-scores-grid">
            {exp.semantic_similarity !== undefined && exp.semantic_similarity !== null && (
              <div className="score-metric">
                <span className="metric-label">Semantic Sim:</span>
                <span className="metric-val">{exp.semantic_similarity.toFixed(4)}</span>
              </div>
            )}
            {exp.bm25_score !== undefined && exp.bm25_score !== null && (
              <div className="score-metric">
                <span className="metric-label">BM25 Score:</span>
                <span className="metric-val">{exp.bm25_score.toFixed(4)}</span>
              </div>
            )}
            {exp.tfidf_score !== undefined && exp.tfidf_score !== null && (
              <div className="score-metric">
                <span className="metric-label">TF-IDF Score:</span>
                <span className="metric-val">{exp.tfidf_score.toFixed(4)}</span>
              </div>
            )}
          </div>
        </div>
      )}
    </article>
  );
};

interface SearchResultsProps {
  results: SearchResultType[];
  query: string;
  onSelectDocument?: (docId: number) => void;
}

export const SearchResults: React.FC<SearchResultsProps> = ({
  results,
  query,
  onSelectDocument,
}) => {
  return (
    <div className="search-results-list" role="feed" aria-label="Search results list">
      {results.map((res) => (
        <SearchResultItem
          key={res.doc_id}
          result={res}
          query={query}
          onSelectDocument={onSelectDocument}
        />
      ))}
    </div>
  );
};
