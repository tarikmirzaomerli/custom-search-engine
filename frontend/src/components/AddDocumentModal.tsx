import React, { useEffect, useState } from 'react';
import { X, PlusCircle, CheckCircle2 } from 'lucide-react';
import { createDocument } from '../api/searchApi';
import type { CreateDocumentResponse } from '../types/search';

interface AddDocumentModalProps {
  isOpen: boolean;
  onClose: () => void;
  onDocumentIndexed: (res: CreateDocumentResponse) => void;
  onSearchNewDocument: (query: string) => void;
}

const DEFAULT_CATEGORIES = [
  'Algorithms',
  'Data Structures',
  'Systems',
  'Networking',
  'Machine Learning',
  'Custom',
];

export const AddDocumentModal: React.FC<AddDocumentModalProps> = ({
  isOpen,
  onClose,
  onDocumentIndexed,
  onSearchNewDocument,
}) => {
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState('Custom');
  const [content, setContent] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [createdDoc, setCreatedDoc] = useState<CreateDocumentResponse | null>(null);

  useEffect(() => {
    if (!isOpen) return;
    const handleEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleEsc);
    return () => window.removeEventListener('keydown', handleEsc);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const handleClose = () => {
    setError(null);
    setCreatedDoc(null);
    onClose();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanTitle = title.trim();
    const cleanContent = content.trim();

    if (cleanTitle.length < 2) {
      setError('Title must be at least 2 characters.');
      return;
    }
    if (cleanContent.length < 10) {
      setError('Content must be at least 10 characters.');
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      const response = await createDocument({
        title: cleanTitle,
        content: cleanContent,
        category,
      });
      setCreatedDoc(response);
      onDocumentIndexed(response);
      setTitle('');
      setContent('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to index document.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div
      className="modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-label="Add Document to Index"
      onClick={(e) => {
        if (e.target === e.currentTarget) handleClose();
      }}
    >
      <div className="modal-card add-document-modal">
        <div className="modal-header">
          <div className="modal-title-row">
            <PlusCircle size={18} className="modal-icon" />
            <h2 className="modal-title">Add Document to Live Index</h2>
          </div>
          <button type="button" className="modal-close-btn" onClick={handleClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>

        <div className="modal-body">
          {createdDoc ? (
            <div className="doc-created-success" role="status">
              <CheckCircle2 size={28} className="success-icon" />
              <h3>{createdDoc.message}</h3>
              <p>
                <strong>{createdDoc.title}</strong> ({createdDoc.category} · {createdDoc.word_count} words) is now
                indexed in BM25 and Semantic vector space.
              </p>
              <div className="modal-actions-row">
                <button
                  type="button"
                  className="btn-primary"
                  onClick={() => {
                    const q = createdDoc.title;
                    handleClose();
                    onSearchNewDocument(q);
                  }}
                >
                  Search this document
                </button>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setCreatedDoc(null)}
                >
                  Add another
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="add-doc-form">
              {error && (
                <div className="modal-error-banner" role="alert">
                  {error}
                </div>
              )}

              <div className="form-field">
                <label htmlFor="doc-title-input">Title</label>
                <input
                  id="doc-title-input"
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Raft Consensus Algorithm"
                  maxLength={200}
                  disabled={submitting}
                />
              </div>

              <div className="form-field">
                <label htmlFor="doc-category-select">Category</label>
                <select
                  id="doc-category-select"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  disabled={submitting}
                >
                  {DEFAULT_CATEGORIES.map((cat) => (
                    <option key={cat} value={cat}>
                      {cat}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label htmlFor="doc-content-input">Content</label>
                <textarea
                  id="doc-content-input"
                  rows={6}
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  placeholder="Paste technical notes or article text to index immediately..."
                  maxLength={20000}
                  disabled={submitting}
                />
              </div>

              <div className="modal-actions-row">
                <button type="button" className="btn-secondary" onClick={handleClose} disabled={submitting}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={submitting}>
                  {submitting ? 'Indexing...' : 'Index Document'}
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};
