import React from 'react';
import { FileText, MessageSquare, Code } from 'lucide-react';
import './StatsBar.css';

function StatsBar({ stats }) {
  return (
    <div className="stats-bar">
      <div className="stat-item">
        <FileText size={20} />
        <div className="stat-content">
          <div className="stat-value">{stats.documents}</div>
          <div className="stat-label">Document{stats.documents !== 1 ? 's' : ''}</div>
        </div>
      </div>

      <div className="stat-item">
        <MessageSquare size={20} />
        <div className="stat-content">
          <div className="stat-value">{stats.queries}</div>
          <div className="stat-label">Quer{stats.queries !== 1 ? 'ies' : 'y'}</div>
        </div>
      </div>

      <div className="stat-item">
        <Code size={20} />
        <div className="stat-content">
          <div className="stat-value">{stats.snippets}</div>
          <div className="stat-label">Snippet{stats.snippets !== 1 ? 's' : ''}</div>
        </div>
      </div>
    </div>
  );
}

export default StatsBar;
