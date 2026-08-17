import React from 'react';
import { RotateCw } from 'lucide-react';

interface ErrorStateProps {
  message: string;
  onRetry: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ message, onRetry }) => {
  return (
    <div className="error-alert-box" role="alert">
      <div className="error-alert-header">
        <h3 className="error-alert-title">Search Service Unavailable</h3>
      </div>
      <p className="error-alert-body">{message}</p>
      <button type="button" className="btn-retry-action" onClick={onRetry}>
        <RotateCw size={14} />
        <span>Retry connection</span>
      </button>
    </div>
  );
};
