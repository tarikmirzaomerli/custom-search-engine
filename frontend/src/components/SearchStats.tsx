import React from 'react';
import { RANKER_OPTIONS } from '../types/search';
import type { Ranker } from '../types/search';
import { Zap, CheckCircle2 } from 'lucide-react';

interface SearchStatsProps {
  totalResults: number;
  tookMs: number;
  ranker: Ranker;
}

export const SearchStats: React.FC<SearchStatsProps> = ({ totalResults, tookMs, ranker }) => {
  const activeOpt = RANKER_OPTIONS.find((o) => o.value === ranker);
  const rankerLabel = activeOpt ? activeOpt.label : ranker;

  return (
    <div className="search-stats-bar">
      <div className="stats-main">
        <CheckCircle2 size={16} className="text-green" />
        <span className="stats-results">
          <strong>{totalResults}</strong> {totalResults === 1 ? 'result' : 'results'} found
        </span>
        <span className="stats-divider">•</span>
        <div className="stats-latency">
          <Zap size={14} className="text-amber" />
          <span>{tookMs.toFixed(2)} ms</span>
        </div>
      </div>
      <div className="stats-ranker-badge">
        <span>Model: {rankerLabel}</span>
      </div>
    </div>
  );
};
