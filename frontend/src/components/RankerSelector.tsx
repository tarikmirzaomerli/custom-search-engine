import React from 'react';
import type { Ranker } from '../types/search';

interface RankerSelectorProps {
  ranker: Ranker;
  setRanker: (r: Ranker) => void;
  topK: number;
  setTopK: (k: number) => void;
  disabled?: boolean;
}

export const RankerSelector: React.FC<RankerSelectorProps> = ({
  ranker,
  setRanker,
  topK,
  setTopK,
  disabled = false,
}) => {
  return (
    <div className="search-options-toolbar">
      <div className="option-group">
        <label htmlFor="ranker-select" className="option-label">
          Ranking:
        </label>
        <select
          id="ranker-select"
          className="option-select"
          value={ranker}
          onChange={(e) => !disabled && setRanker(e.target.value as Ranker)}
          disabled={disabled}
          aria-label="Select ranking model"
        >
          <option value="quality_adaptive_ranker">Quality Adaptive (Phase 21)</option>
          <option value="semantic_hybrid">Semantic Hybrid (Recommended)</option>
          <option value="semantic">Semantic Search (Vector)</option>
          <option value="hybrid">Lexical Hybrid</option>
          <option value="bm25+boost">BM25 + Metadata Boost</option>
          <option value="bm25">BM25</option>
          <option value="tfidf">TF-IDF</option>
          <option value="baseline">Baseline (TF)</option>
        </select>
      </div>

      <div className="option-group">
        <label htmlFor="topk-select" className="option-label">
          Results:
        </label>
        <select
          id="topk-select"
          className="option-select"
          value={topK}
          onChange={(e) => !disabled && setTopK(Number(e.target.value))}
          disabled={disabled}
          aria-label="Select result limit"
        >
          <option value={5}>5 per page</option>
          <option value={10}>10 per page</option>
          <option value={20}>20 per page</option>
        </select>
      </div>
    </div>
  );
};
