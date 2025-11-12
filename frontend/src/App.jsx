import React, { useState, useEffect } from 'react';
import axios from 'axios';
import SearchInput from './components/SearchInput';
import ResultsArea from './components/ResultsArea';
import HistoryPanel from './components/HistoryPanel';
import DocumentManager from './components/DocumentManager';
import StatsBar from './components/StatsBar';
import './App.css';

const API_BASE = '/api';

function App() {
  const [currentResult, setCurrentResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showHistory, setShowHistory] = useState(false);
  const [showDocs, setShowDocs] = useState(false);

  useEffect(() => {
    loadHistory();
    loadDocuments();
    loadStats();
  }, []);

  const loadHistory = async () => {
    try {
      const response = await axios.get(`${API_BASE}/history`);
      setHistory(response.data);
    } catch (err) {
      console.error('Failed to load history:', err);
    }
  };

  const loadDocuments = async () => {
    try {
      const response = await axios.get(`${API_BASE}/documents`);
      setDocuments(response.data);
    } catch (err) {
      console.error('Failed to load documents:', err);
    }
  };

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API_BASE}/stats`);
      setStats(response.data);
    } catch (err) {
      console.error('Failed to load stats:', err);
    }
  };

  const handleSearch = async (question) => {
    setLoading(true);
    setError(null);
    setCurrentResult(null);

    try {
      const response = await axios.post(`${API_BASE}/query`, { question });
      setCurrentResult(response.data);

      // Reload history and stats
      await loadHistory();
      await loadStats();
    } catch (err) {
      console.error('Search error:', err);
      setError(err.response?.data?.detail || 'Failed to process your question. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleHistorySelect = async (queryId) => {
    try {
      const response = await axios.get(`${API_BASE}/history/${queryId}`);
      const query = response.data;

      setCurrentResult({
        question: query.question,
        answer: query.answer,
        citations: query.citations,
        snippets: query.snippets.map(s => ({ language: s.language, code: s.code }))
      });

      setShowHistory(false);
    } catch (err) {
      console.error('Failed to load query:', err);
      setError('Failed to load query from history');
    }
  };

  const handleDocumentUpload = async (formData) => {
    try {
      await axios.post(`${API_BASE}/documents`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      await loadDocuments();
      await loadStats();
      return true;
    } catch (err) {
      console.error('Upload error:', err);
      throw new Error(err.response?.data?.detail || 'Failed to upload document');
    }
  };

  const handleDocumentDelete = async (docId) => {
    try {
      await axios.delete(`${API_BASE}/documents/${docId}`);
      await loadDocuments();
      await loadStats();
      return true;
    } catch (err) {
      console.error('Delete error:', err);
      throw new Error(err.response?.data?.detail || 'Failed to delete document');
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>API Documentation Q&A System</h1>
        <div className="header-actions">
          <button
            className={`btn ${showDocs ? 'btn-active' : ''}`}
            onClick={() => {
              setShowDocs(!showDocs);
              setShowHistory(false);
            }}
          >
            Documents ({documents.length})
          </button>
          <button
            className={`btn ${showHistory ? 'btn-active' : ''}`}
            onClick={() => {
              setShowHistory(!showHistory);
              setShowDocs(false);
            }}
          >
            History ({history.length})
          </button>
        </div>
      </header>

      {stats && <StatsBar stats={stats} />}

      <main className="app-main">
        {showDocs && (
          <DocumentManager
            documents={documents}
            onUpload={handleDocumentUpload}
            onDelete={handleDocumentDelete}
            onClose={() => setShowDocs(false)}
          />
        )}

        {showHistory && (
          <HistoryPanel
            history={history}
            onSelect={handleHistorySelect}
            onClose={() => setShowHistory(false)}
          />
        )}

        {!showDocs && !showHistory && (
          <div className="main-content">
            <SearchInput onSearch={handleSearch} loading={loading} />

            {error && (
              <div className="error-message">
                <p>{error}</p>
              </div>
            )}

            {loading && (
              <div className="loading-message">
                <div className="spinner"></div>
                <p>Processing your question...</p>
              </div>
            )}

            {currentResult && !loading && (
              <ResultsArea result={currentResult} />
            )}

            {!currentResult && !loading && !error && (
              <div className="welcome-message">
                <h2>Welcome to the API Documentation Q&A System</h2>
                <p>Ask questions about your API documentation and get instant answers with code examples.</p>
                <div className="feature-list">
                  <div className="feature">
                    <span className="icon">📚</span>
                    <h3>Smart Search</h3>
                    <p>AI-powered semantic search finds relevant information</p>
                  </div>
                  <div className="feature">
                    <span className="icon">💡</span>
                    <h3>Grounded Answers</h3>
                    <p>Answers include citations to specific documentation sections</p>
                  </div>
                  <div className="feature">
                    <span className="icon">💻</span>
                    <h3>Code Snippets</h3>
                    <p>Get code examples in multiple programming languages</p>
                  </div>
                </div>
                {documents.length === 0 && (
                  <div className="info-box">
                    <p>👆 Click "Documents" to upload your API documentation first</p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
