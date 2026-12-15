import React, { useEffect } from 'react';
import { X, FileText, Hash, Tag } from 'lucide-react';
import type { DocumentDetailResponse } from '../types/search';
import { highlightQueryTerms } from '../utils/highlight';

interface DocumentModalProps {
  isOpen: boolean;
  loading: boolean;
  error: string | null;
  document: DocumentDetailResponse | null;
  query: string;
  onClose: () => void;
}

export const DocumentModal: React.FC<DocumentModalProps> = ({
  isOpen,
  loading,
  error,
  document,
  query,
  onClose,
}) => {
  useEffect(() => {
    if (!isOpen) return;
    const handleEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleEsc);
    return () => window.removeEventListener('keydown', handleEsc);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div
      className="modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-label="Document Reader"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="modal-card document-reader-modal">
        <div className="modal-header">
          <div className="modal-title-row">
            <FileText size={18} className="modal-icon" />
            <h2 className="modal-title">
              {loading
                ? 'Loading document...'
                : document
                ? highlightQueryTerms(document.title, query)
                : 'Document Viewer'}
            </h2>
          </div>
          <button type="button" className="modal-close-btn" onClick={onClose} aria-label="Close document">
            <X size={18} />
          </button>
        </div>

        <div className="modal-body">
          {loading && <p className="modal-status-text">Fetching full document text...</p>}

          {!loading && error && (
            <div className="modal-error-banner" role="alert">
              {error}
            </div>
          )}

          {!loading && !error && document && (
            <>
              <div className="doc-meta-strip">
                <span className="doc-meta-pill">
                  <Hash size={12} /> Document #{document.doc_id}
                </span>
                <span className="doc-meta-pill category">
                  <Tag size={12} /> {document.category}
                </span>
                <span className="doc-meta-pill">{document.word_count} words</span>
              </div>

              <div className="doc-full-content">
                {document.content.split(/\n\s*\n/).map((paragraph, idx) => (
                  <p key={idx}>{highlightQueryTerms(paragraph, query)}</p>
                ))}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
