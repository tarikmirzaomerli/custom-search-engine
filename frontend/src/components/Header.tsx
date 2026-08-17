import React from 'react';
import { Database, Activity } from 'lucide-react';

interface HeaderProps {
  healthStatus: 'online' | 'offline' | 'checking';
}

export const Header: React.FC<HeaderProps> = ({ healthStatus }) => {
  return (
    <header className="app-header">
      <div className="header-container">
        <div className="header-brand">
          <div className="logo-icon">
            <Database size={24} className="icon-purple" />
          </div>
          <div>
            <h1 className="header-title">CUSTOM SEARCH ENGINE</h1>
            <p className="header-subtitle">Search through 39 computer science documents</p>
          </div>
        </div>

        <div className={`health-indicator status-${healthStatus}`} aria-live="polite">
          <Activity size={14} />
          <span className="dot" />
          <span className="health-text">
            {healthStatus === 'online' && 'Search API Online'}
            {healthStatus === 'offline' && 'Search API Offline'}
            {healthStatus === 'checking' && 'Checking API...'}
          </span>
        </div>
      </div>
    </header>
  );
};
