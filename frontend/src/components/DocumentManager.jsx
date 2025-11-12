import React, { useState } from 'react';
import { Upload, Trash2, FileText, X, AlertCircle } from 'lucide-react';
import './DocumentManager.css';

function DocumentManager({ documents, onUpload, onDelete, onClose }) {
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);

  const handleFileUpload = async (e) => {
    e.preventDefault();
    setUploadError(null);
    setUploadSuccess(false);

    const formData = new FormData(e.target);
    const file = formData.get('file');

    if (!file || file.size === 0) {
      setUploadError('Please select a file');
      return;
    }

    setUploading(true);

    try {
      await onUpload(formData);
      setUploadSuccess(true);
      e.target.reset();

      setTimeout(() => setUploadSuccess(false), 3000);
    } catch (err) {
      setUploadError(err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (docId) => {
    if (window.confirm('Are you sure you want to delete this document? This will affect retrieval behavior.')) {
      try {
        await onDelete(docId);
      } catch (err) {
        alert(err.message);
      }
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
  };

  return (
    <div className="document-manager">
      <div className="panel-header">
        <h2>Document Management</h2>
        <button className="close-button" onClick={onClose}>
          <X size={20} />
        </button>
      </div>

      {/* Upload Form */}
      <div className="upload-section">
        <h3>Upload New Documentation</h3>
        <form onSubmit={handleFileUpload} className="upload-form">
          <div className="form-group">
            <label htmlFor="title">Title</label>
            <input
              type="text"
              id="title"
              name="title"
              placeholder="e.g., Invoice API Documentation"
              required
              disabled={uploading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="doc_type">Document Type</label>
            <select
              id="doc_type"
              name="doc_type"
              required
              disabled={uploading}
            >
              <option value="openapi">OpenAPI Specification (YAML/JSON)</option>
              <option value="markdown">Markdown Documentation</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="file">File</label>
            <input
              type="file"
              id="file"
              name="file"
              accept=".yaml,.yml,.json,.md,.markdown"
              required
              disabled={uploading}
            />
          </div>

          {uploadError && (
            <div className="alert alert-error">
              <AlertCircle size={16} />
              {uploadError}
            </div>
          )}

          {uploadSuccess && (
            <div className="alert alert-success">
              Document uploaded successfully!
            </div>
          )}

          <button type="submit" className="btn btn-primary" disabled={uploading}>
            <Upload size={16} />
            {uploading ? 'Uploading...' : 'Upload Document'}
          </button>
        </form>
      </div>

      {/* Documents List */}
      <div className="documents-section">
        <h3>Uploaded Documents ({documents.length})</h3>

        {documents.length === 0 ? (
          <div className="empty-state">
            <FileText size={48} />
            <p>No documents uploaded yet</p>
            <small>Upload API documentation to get started</small>
          </div>
        ) : (
          <div className="documents-list">
            {documents.map((doc) => (
              <div key={doc.id} className="document-item">
                <div className="document-icon">
                  <FileText size={24} />
                </div>
                <div className="document-info">
                  <div className="document-title">{doc.title}</div>
                  <div className="document-meta">
                    <span className="document-type">{doc.doc_type.toUpperCase()}</span>
                    <span className="document-date">{formatDate(doc.created_at)}</span>
                  </div>
                </div>
                <button
                  className="delete-button"
                  onClick={() => handleDelete(doc.id)}
                  title="Delete document"
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default DocumentManager;
