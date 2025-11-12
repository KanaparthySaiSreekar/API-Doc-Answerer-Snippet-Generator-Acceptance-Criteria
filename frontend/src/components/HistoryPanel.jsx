import React from 'react';
import { Clock, X } from 'lucide-react';
import './HistoryPanel.css';

function HistoryPanel({ history, onSelect, onClose }) {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;

    return date.toLocaleDateString();
  };

  return (
    <div className="history-panel">
      <div className="panel-header">
        <h2>Query History</h2>
        <button className="close-button" onClick={onClose}>
          <X size={20} />
        </button>
      </div>

      {history.length === 0 ? (
        <div className="empty-state">
          <Clock size={48} />
          <p>No queries yet</p>
          <small>Your search history will appear here</small>
        </div>
      ) : (
        <div className="history-list">
          {history.map((item) => (
            <div
              key={item.id}
              className="history-item"
              onClick={() => onSelect(item.id)}
            >
              <div className="history-question">{item.question}</div>
              <div className="history-meta">
                <span className="history-time">
                  <Clock size={14} />
                  {formatDate(item.created_at)}
                </span>
                {item.snippets && item.snippets.length > 0 && (
                  <span className="history-snippets">
                    {item.snippets.length} snippet{item.snippets.length > 1 ? 's' : ''}
                  </span>
                )}
                {item.citations && item.citations.length > 0 && (
                  <span className="history-citations">
                    {item.citations.length} citation{item.citations.length > 1 ? 's' : ''}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default HistoryPanel;
