import React, { useState } from 'react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { Copy, Check, ExternalLink } from 'lucide-react';
import './ResultsArea.css';

function ResultsArea({ result }) {
  const [activeTab, setActiveTab] = useState(0);
  const [copiedIndex, setCopiedIndex] = useState(null);

  const handleCopy = (code, index) => {
    navigator.clipboard.writeText(code);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const getLanguageLabel = (lang) => {
    const labels = {
      'curl': 'cURL',
      'python': 'Python',
      'javascript': 'JavaScript',
      'typescript': 'TypeScript',
      'java': 'Java',
      'go': 'Go',
      'ruby': 'Ruby',
      'php': 'PHP'
    };
    return labels[lang.toLowerCase()] || lang;
  };

  return (
    <div className="results-area">
      {/* Answer Section */}
      <section className="answer-section">
        <h2 className="section-title">Answer</h2>
        <div className="answer-content">
          <h3 className="question">{result.question}</h3>
          <p className="answer">{result.answer}</p>
        </div>
      </section>

      {/* Citations Section */}
      {result.citations && result.citations.length > 0 && (
        <section className="citations-section">
          <h2 className="section-title">
            Citations ({result.citations.length})
          </h2>
          <div className="citations-list">
            {result.citations.map((citation, index) => (
              <div key={index} className="citation-item">
                <div className="citation-header">
                  <span className="citation-number">{index + 1}</span>
                  <span className="citation-source">{citation.source}</span>
                  {citation.doc_id && (
                    <ExternalLink className="citation-link-icon" size={14} />
                  )}
                </div>
                <p className="citation-content">{citation.content}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Code Snippets Section */}
      {result.snippets && result.snippets.length > 0 && (
        <section className="snippets-section">
          <h2 className="section-title">Code Examples</h2>
          <div className="code-tabs">
            <div className="tab-buttons">
              {result.snippets.map((snippet, index) => (
                <button
                  key={index}
                  className={`tab-button ${activeTab === index ? 'active' : ''}`}
                  onClick={() => setActiveTab(index)}
                >
                  {getLanguageLabel(snippet.language)}
                </button>
              ))}
            </div>

            <div className="tab-content">
              {result.snippets.map((snippet, index) => (
                <div
                  key={index}
                  className={`tab-panel ${activeTab === index ? 'active' : ''}`}
                >
                  <div className="code-header">
                    <span className="code-language">
                      {getLanguageLabel(snippet.language)}
                    </span>
                    <button
                      className="copy-button"
                      onClick={() => handleCopy(snippet.code, index)}
                    >
                      {copiedIndex === index ? (
                        <>
                          <Check size={16} />
                          Copied!
                        </>
                      ) : (
                        <>
                          <Copy size={16} />
                          Copy
                        </>
                      )}
                    </button>
                  </div>
                  <div className="code-container">
                    <SyntaxHighlighter
                      language={snippet.language}
                      style={vscDarkPlus}
                      customStyle={{
                        margin: 0,
                        borderRadius: '0 0 8px 8px',
                        fontSize: '0.875rem'
                      }}
                    >
                      {snippet.code}
                    </SyntaxHighlighter>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}
    </div>
  );
}

export default ResultsArea;
