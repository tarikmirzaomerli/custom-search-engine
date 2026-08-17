import React from 'react';
import { RANKER_OPTIONS } from '../types/search';
import type { Ranker } from '../types/search';

interface SearchStatsProps {
  totalResults: number;
  tookMs: number;
  ranker: Ranker;
}

export const SearchStats: React.FC<SearchStatsProps> = ({ totalResults, tookMs, ranker }) => {
  const activeOpt = RANKER_OPTIONS.find((o) => o.value === ranker);
  const rankerLabel = activeOpt ? activeOpt.label : ranker;

  return (
    <div className="search-stats-line">
      <span>
        About {totalResults} {totalResults === 1 ? 'result' : 'results'} ({tookMs.toFixed(2)} ms)
      </span>
      <span className="stats-dot">•</span>
      <span className="stats-model">{rankerLabel}</span>
    </div>
  );
};
