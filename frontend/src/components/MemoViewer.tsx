import React, { useEffect, useState } from 'react';
import { fetchMemo } from '../services/api';
import { FileText, Download } from 'lucide-react';

export const MemoViewer: React.FC = () => {
  const [content, setContent] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    fetchMemo()
      .then(res => setContent(res.content))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleDownload = () => {
    const element = document.createElement("a");
    const file = new Blob([content], { type: 'text/markdown' });
    element.href = URL.createObjectURL(file);
    element.download = "CLICKPOST_INTENT_MEMO.md";
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  return (
    <div className="glass-card fade-in" style={{ padding: 32, maxWidth: 1000, margin: '0 auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24, borderBottom: '1px solid var(--border-glass)', paddingBottom: 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <FileText size={24} className="text-primary" />
          <div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'white' }}>
              ClickPost Strategic Memo (1-2 Pages)
            </h2>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Signal Taxonomy, Scoring Methodology, Tradeoffs & Compliance Roadmap
            </div>
          </div>
        </div>

        <button className="btn btn-secondary" onClick={handleDownload}>
          <Download size={15} /> Download Markdown (.md)
        </button>
      </div>

      {loading ? (
        <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>Loading strategy memo...</div>
      ) : (
        <div className="code-box" style={{ background: '#090d16', padding: 24, fontSize: '0.9rem', lineHeight: 1.7 }}>
          {content}
        </div>
      )}
    </div>
  );
};
