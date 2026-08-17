import React from 'react';
import { RANKER_OPTIONS } from '../types/search';
import type { Ranker } from '../types/search';
import { SlidersHorizontal } from 'lucide-react';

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
    <div className="ranker-controls-card">
      <div className="controls-header">
        <SlidersHorizontal size={16} className="icon-purple" />
        <span className="controls-title">Ranking Model & Parameters</span>
      </div>

      <div className="controls-body">
        <div className="ranker-tabs" role="tablist" aria-label="Ranking Strategies">
          {RANKER_OPTIONS.map((opt) => {
            const isActive = ranker === opt.value;
            return (
              <button
                key={opt.value}
                type="button"
                role="tab"
                aria-selected={isActive}
                aria-pressed={isActive}
                className={`tab-ranker ${isActive ? 'active' : ''}`}
                onClick={() => !disabled && setRanker(opt.value)}
                disabled={disabled}
                title={opt.description}
              >
                <span className="tab-label">{opt.label}</span>
                {isActive && <span className="active-badge">Active</span>}
              </button>
            );
          })}
        </div>

        <div className="topk-control">
          <label htmlFor="topk-select" className="topk-label">
            Results:
          </label>
          <select
            id="topk-select"
            className="topk-select"
            value={topK}
            onChange={(e) => !disabled && setTopK(Number(e.target.value))}
            disabled={disabled}
            aria-label="Select result limit"
          >
            <option value={5}>5 items</option>
            <option value={10}>10 items</option>
            <option value={20}>20 items</option>
          </select>
        </div>
      </div>
    </div>
  );
};
