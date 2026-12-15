import React from 'react';
import { Columns2, PlusCircle } from 'lucide-react';

interface HeaderProps {
  healthStatus: 'online' | 'offline' | 'checking';
  onGoHome?: () => void;
  onOpenAddDocument?: () => void;
  isCompareMode?: boolean;
  onToggleCompareMode?: () => void;
  isCompact?: boolean;
  children?: React.ReactNode;
}

export const Header: React.FC<HeaderProps> = ({
  healthStatus,
  onGoHome,
  onOpenAddDocument,
  isCompareMode = false,
  onToggleCompareMode,
  isCompact = false,
  children,
}) => {
  return (
    <header className={`tarik-header ${isCompact ? 'compact' : ''}`}>
      <div className="header-inner">
        <div className="header-brand-group">
          <button type="button" className="logo-btn" onClick={onGoHome} title="Go to Tarık Search Homepage">
            <span className="brand-name">Tarık Search</span>
          </button>
        </div>

        {children && <div className="header-search-slot">{children}</div>}

        <div className="header-right-actions">
          {onToggleCompareMode && (
            <button
              type="button"
              className={`btn-compare-toggle ${isCompareMode ? 'active' : ''}`}
              onClick={onToggleCompareMode}
              aria-pressed={isCompareMode}
              aria-label="Compare rankers"
            >
              <Columns2 size={15} />
              <span>Compare Rankers</span>
            </button>
          )}

          {onOpenAddDocument && (
            <button
              type="button"
              className="btn-add-document"
              onClick={onOpenAddDocument}
              aria-label="Add document"
            >
              <PlusCircle size={15} />
              <span>Add Document</span>
            </button>
          )}

          <div className={`health-status-dot status-${healthStatus}`} title={`Search API Status: ${healthStatus}`}>
            <span className="dot" />
            <span className="status-text">
              {healthStatus === 'online' && 'API Online'}
              {healthStatus === 'offline' && 'API Offline'}
              {healthStatus === 'checking' && 'Checking...'}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
};
