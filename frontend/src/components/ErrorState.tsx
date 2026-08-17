import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface ErrorStateProps {
  message: string;
  onRetry: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ message, onRetry }) => {
  return (
    <div className="error-card" role="alert">
      <AlertTriangle size={32} className="text-red" />
      <div className="error-content">
        <h3 className="error-title">Search Service Unavailable</h3>
        <p className="error-message">{message}</p>
        <button type="button" className="btn-retry" onClick={onRetry}>
          <RefreshCw size={14} />
          <span>Retry Connection</span>
        </button>
      </div>
    </div>
  );
};
