import React, { useState } from 'react';
import './SearchInput.css';

function SearchInput({ onSearch, loading }) {
  const [question, setQuestion] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (question.trim() && !loading) {
      onSearch(question.trim());
    }
  };

  return (
    <div className="search-input-container">
      <form onSubmit={handleSubmit} className="search-form">
        <input
          type="text"
          className="search-input"
          placeholder="Ask a question about your API documentation... (e.g., How do I create an invoice?)"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={loading}
        />
        <button
          type="submit"
          className="search-button"
          disabled={!question.trim() || loading}
        >
          {loading ? 'Searching...' : 'Ask'}
        </button>
      </form>
    </div>
  );
}

export default SearchInput;
