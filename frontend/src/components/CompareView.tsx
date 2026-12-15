import React from 'react';
import { ArrowDown, ArrowUp, Columns2, Clock, Layers, Minus } from 'lucide-react';
import { RANKER_OPTIONS, type CompareResponse, type CompareResultItem, type Ranker } from '../types/search';
import { highlightQueryTerms } from '../utils/highlight';

interface CompareViewProps {
  compareResponse: CompareResponse | null;
  loading: boolean;
  error: string | null;
  leftRanker: Ranker;
  rightRanker: Ranker;
  onChangeLeftRanker: (r: Ranker) => void;
  onChangeRightRanker: (r: Ranker) => void;
  onSelectDocument: (docId: number) => void;
}

const renderDeltaBadge = (item: CompareResultItem) => {
  if (item.rank_delta === undefined || item.rank_delta === null) {
    return (
      <span className="delta-badge delta-new" title="Not in baseline top-K">
        NEW
      </span>
    );
  }
  if (item.rank_delta > 0) {
    return (
      <span className="delta-badge delta-up" title={`Promoted by ${item.rank_delta} ranks`}>
        <ArrowUp size={11} /> +{item.rank_delta}
      </span>
    );
  }
  if (item.rank_delta < 0) {
    return (
      <span className="delta-badge delta-down" title={`Demoted by ${Math.abs(item.rank_delta)} ranks`}>
        <ArrowDown size={11} /> {item.rank_delta}
      </span>
    );
  }
  return (
    <span className="delta-badge delta-same" title="Same rank in both models">
      <Minus size={11} /> 0
    </span>
  );
};

export const CompareView: React.FC<CompareViewProps> = ({
  compareResponse,
  loading,
  error,
  leftRanker,
  rightRanker,
  onChangeLeftRanker,
  onChangeRightRanker,
  onSelectDocument,
}) => {
  return (
    <section className="compare-lab-container" aria-label="Side-by-side ranker comparison">
      {/* Dual Ranker Picker Controls */}
      <div className="compare-controls-bar">
        <div className="compare-picker-group">
          <label htmlFor="compare-left-select">Baseline (Left):</label>
          <select
            id="compare-left-select"
            className="option-select"
            value={leftRanker}
            onChange={(e) => onChangeLeftRanker(e.target.value as Ranker)}
            disabled={loading}
          >
            {RANKER_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        <span className="compare-vs-pill">
          <Columns2 size={14} /> VS
        </span>

        <div className="compare-picker-group">
          <label htmlFor="compare-right-select">Candidate (Right):</label>
          <select
            id="compare-right-select"
            className="option-select"
            value={rightRanker}
            onChange={(e) => onChangeRightRanker(e.target.value as Ranker)}
            disabled={loading}
          >
            {RANKER_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <div className="modal-error-banner" role="alert">
          {error}
        </div>
      )}

      {loading && <p className="compare-loading-text">Comparing ranking strategies...</p>}

      {!loading && !error && compareResponse && (
        <>
          {/* Summary Metrics Strip */}
          <div className="compare-summary-strip" data-testid="compare-summary-strip">
            <span className="compare-metric-pill">
              <Layers size={13} /> Jaccard@{compareResponse.top_k}:{' '}
              <strong>{(compareResponse.jaccard_at_k * 100).toFixed(1)}%</strong>
            </span>
            <span className="compare-metric-pill">
              Shared Docs: <strong>{compareResponse.overlap_count}</strong>
            </span>
            <span className="compare-metric-pill">
              <Clock size={13} /> {compareResponse.left.ranker}:{' '}
              <strong>{compareResponse.left.took_ms.toFixed(2)} ms</strong>
            </span>
            <span className="compare-metric-pill">
              <Clock size={13} /> {compareResponse.right.ranker}:{' '}
              <strong>{compareResponse.right.took_ms.toFixed(2)} ms</strong>
            </span>
          </div>

          {/* Two-Column Split Results */}
          <div className="compare-columns-grid">
            {/* Left Baseline Column */}
            <div className="compare-column" data-testid="compare-left-column">
              <div className="compare-col-header">
                <h3>{compareResponse.left.ranker}</h3>
                <span>{compareResponse.left.total_results} results</span>
              </div>
              {compareResponse.left.results.length === 0 ? (
                <p className="compare-empty-col">No matches for this ranker.</p>
              ) : (
                <div className="compare-card-list">
                  {compareResponse.left.results.map((item) => (
                    <article key={item.doc_id} className="compare-result-card">
                      <div className="compare-card-top">
                        <span className="compare-rank-badge">#{item.rank}</span>
                        <span className="entry-category">{item.category}</span>
                        <span className="compare-score-text">{item.score.toFixed(4)}</span>
                      </div>
                      <h4 className="compare-card-title">
                        <a
                          href={`#doc-${item.doc_id}`}
                          onClick={(e) => {
                            e.preventDefault();
                            onSelectDocument(item.doc_id);
                          }}
                        >
                          {highlightQueryTerms(item.title, compareResponse.query)}
                        </a>
                      </h4>
                      <p className="compare-card-snippet">
                        {highlightQueryTerms(item.snippet, compareResponse.query)}
                      </p>
                    </article>
                  ))}
                </div>
              )}
            </div>

            {/* Right Candidate Column */}
            <div className="compare-column" data-testid="compare-right-column">
              <div className="compare-col-header">
                <h3>{compareResponse.right.ranker}</h3>
                <span>{compareResponse.right.total_results} results</span>
              </div>
              {compareResponse.right.results.length === 0 ? (
                <p className="compare-empty-col">No matches for this ranker.</p>
              ) : (
                <div className="compare-card-list">
                  {compareResponse.right.results.map((item) => (
                    <article key={item.doc_id} className="compare-result-card">
                      <div className="compare-card-top">
                        <span className="compare-rank-badge">#{item.rank}</span>
                        {renderDeltaBadge(item)}
                        <span className="entry-category">{item.category}</span>
                        <span className="compare-score-text">{item.score.toFixed(4)}</span>
                      </div>
                      <h4 className="compare-card-title">
                        <a
                          href={`#doc-${item.doc_id}`}
                          onClick={(e) => {
                            e.preventDefault();
                            onSelectDocument(item.doc_id);
                          }}
                        >
                          {highlightQueryTerms(item.title, compareResponse.query)}
                        </a>
                      </h4>
                      <p className="compare-card-snippet">
                        {highlightQueryTerms(item.snippet, compareResponse.query)}
                      </p>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </section>
  );
};
