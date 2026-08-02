import React, { useState, useEffect } from 'react';
import { AccountDetailResponse, SignalItem, OutboundSequence } from '../types';
import { fetchAccountDetail, triggerSignalCapture, generateOutbound } from '../services/api';
import { X, ExternalLink, Zap, Shield, Copy, Check, RefreshCw, Send, Sparkles } from 'lucide-react';

interface AccountDetailModalProps {
  accountId: string | null;
  onClose: () => void;
}

export const AccountDetailModal: React.FC<AccountDetailModalProps> = ({
  accountId,
  onClose
}) => {
  const [data, setData] = useState<AccountDetailResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [ingesting, setIngesting] = useState(false);
  const [outboundLoading, setOutboundLoading] = useState(false);
  const [copiedLi, setCopiedLi] = useState(false);
  const [copiedEmail, setCopiedEmail] = useState(false);
  const [customKeyword, setCustomKeyword] = useState('');

  useEffect(() => {
    if (accountId) {
      loadDetail();
    }
  }, [accountId]);

  const loadDetail = async () => {
    if (!accountId) return;
    setLoading(true);
    try {
      const res = await fetchAccountDetail(accountId);
      setData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleIngestLiveSignal = async () => {
    if (!accountId) return;
    setIngesting(true);
    try {
      await triggerSignalCapture(accountId, customKeyword || 'returns logistics');
      await loadDetail();
      setCustomKeyword('');
    } catch (err) {
      console.error(err);
    } finally {
      setIngesting(false);
    }
  };

  const handleGenerateOutbound = async () => {
    if (!accountId) return;
    setOutboundLoading(true);
    try {
      const seq = await generateOutbound(accountId);
      if (data) {
        setData({ ...data, outbound_sequence: seq });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setOutboundLoading(false);
    }
  };

  const copyToClipboard = (text: string, type: 'li' | 'email') => {
    navigator.clipboard.writeText(text);
    if (type === 'li') {
      setCopiedLi(true);
      setTimeout(() => setCopiedLi(false), 2000);
    } else {
      setCopiedEmail(true);
      setTimeout(() => setCopiedEmail(false), 2000);
    }
  };

  if (!accountId) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content fade-in" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 20, borderBottom: '1px solid var(--border-glass)', paddingBottom: 16 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <h2 style={{ fontSize: '1.6rem', fontWeight: 800, color: 'white' }}>
                {data?.account.brand_name || 'Loading...'}
              </h2>
              {data?.score && (
                <span className={`badge ${data.score.intent_tier === 'High Intent' ? 'badge-high' : 'badge-moderate'}`}>
                  {data.score.intent_tier} ({data.score.overall_intent_score}/100)
                </span>
              )}
            </div>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
              {data?.account.vertical} • {data?.account.estimated_gmv} GMV • {data?.account.location}
            </p>
          </div>
          <button onClick={onClose} style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
            <X size={24} />
          </button>
        </div>

        {loading ? (
          <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>
            Loading intent signals and Python scoring engine...
          </div>
        ) : data ? (
          <div>
            {/* Sales Defense Box */}
            {data.score && (
              <div style={{ background: 'rgba(99, 102, 241, 0.08)', border: '1px solid var(--primary-glow)', borderRadius: 'var(--radius-sm)', padding: 18, marginBottom: 24 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--primary-light)', fontWeight: 700, fontSize: '0.85rem', marginBottom: 6, flexWrap: 'wrap' }}>
                  <Shield size={16} /> EXPLAINABLE SCORE
                  <span className="badge badge-high" style={{ marginLeft: 4 }}>
                    Intent {data.score.overall_intent_score} · Confidence {data.score.confidence_pct ?? 0}%
                  </span>
                </div>
                {data.score.ai_summary && (
                  <p style={{ fontSize: '0.92rem', color: '#f3f4f6', lineHeight: 1.55, marginBottom: 10 }}>
                    <strong style={{ color: 'var(--accent-cyan)' }}>AI Summary: </strong>
                    {data.score.ai_summary}
                  </p>
                )}
                {data.score.score_reasons && data.score.score_reasons.length > 0 && (
                  <ul style={{ margin: '0 0 10px 18px', color: '#e5e7eb', fontSize: '0.85rem', lineHeight: 1.6 }}>
                    {data.score.score_reasons.map((r, i) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                )}
                <p style={{ fontSize: '0.85rem', color: '#e5e7eb', lineHeight: 1.5, marginBottom: 8 }}>
                  {data.score.explainable_rationale}
                </p>
                {data.score.sources && data.score.sources.length > 0 && (
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6 }}>
                    <strong>Sources: </strong>{data.score.sources.join(' · ')}
                  </div>
                )}
                {data.score.missing_data && data.score.missing_data.length > 0 && (
                  <div style={{ fontSize: '0.78rem', color: '#fbbf24', marginBottom: 6 }}>
                    <strong>Missing: </strong>{data.score.missing_data.join(' · ')}
                  </div>
                )}
                <div style={{ fontSize: '0.82rem', color: 'var(--accent-cyan)', fontStyle: 'italic' }}>
                  "{data.score.sales_leader_defense}"
                </div>
              </div>
            )}

            {/* Category Scores Grid */}
            <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'white', marginBottom: 12 }}>
              Layer 3: Intent Score Category Breakdown
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: 10, marginBottom: 24 }}>
              {data.score && Object.entries(data.score.category_scores).map(([cat, info]) => (
                <div key={cat} style={{ background: '#090d16', border: '1px solid var(--border-glass)', padding: 12, borderRadius: 'var(--radius-sm)' }}>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>{cat} ({intToPct(info.weight)})</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'white', marginTop: 4 }}>
                    {info.score} <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>pts</span>
                  </div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--accent-cyan)', marginTop: 4 }}>
                    {info.signal_count} signal(s)
                  </div>
                </div>
              ))}
            </div>

            {/* Ingest Live Signal Bar */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 24, background: '#090d16', padding: 12, borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-glass)' }}>
              <input
                type="text"
                placeholder="Search/Ingest live public signal (e.g. 'returns manager hiring')"
                value={customKeyword}
                onChange={(e) => setCustomKeyword(e.target.value)}
                style={{ flex: 1, background: 'transparent', border: 'none', color: 'white', outline: 'none', fontSize: '0.85rem' }}
              />
              <button 
                className="btn btn-secondary" 
                onClick={handleIngestLiveSignal}
                disabled={ingesting}
                style={{ padding: '6px 14px', fontSize: '0.78rem' }}
              >
                <RefreshCw size={14} className={ingesting ? 'spin' : ''} />
                {ingesting ? 'Ingesting...' : 'Ingest Signal'}
              </button>
            </div>

            {/* Captured Signals Timeline */}
            <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'white', marginBottom: 12 }}>
              Layer 2: Captured Public Signals ({data.signals.length})
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 28 }}>
              {data.signals.map(sig => (
                <div key={sig.id} style={{ background: '#090d16', border: '1px solid var(--border-glass)', padding: 14, borderRadius: 'var(--radius-sm)' }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <span className="badge badge-category">{sig.category}</span>
                      <strong style={{ fontSize: '0.9rem', color: 'white' }}>{sig.title}</strong>
                    </div>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>{sig.detected_at}</span>
                  </div>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: 8 }}>
                    {sig.description}
                  </p>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.75rem' }}>
                    <a href={sig.source_url} target="_blank" rel="noreferrer" style={{ color: 'var(--accent-cyan)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 4 }}>
                      Citation: {sig.source_name} <ExternalLink size={11} />
                    </a>
                    <span style={{ color: 'var(--accent-emerald)', fontWeight: 600 }}>
                      Confidence: {Math.round(sig.confidence_score * 100)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>

            {/* Outbound Campaign Section */}
            <div style={{ borderTop: '1px solid var(--border-glass)', paddingTop: 20 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
                <div>
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'white', display: 'flex', alignItems: 'center', gap: 8 }}>
                    <Sparkles size={18} className="text-primary" /> Layer 4: Outbound Sequence Activation
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    LLM task: personalized LinkedIn + Email (falls back to heuristic templates)
                  </p>
                </div>
                <button className="btn btn-primary" onClick={handleGenerateOutbound} disabled={outboundLoading}>
                  <Send size={15} /> {outboundLoading ? 'Generating with AI...' : (data.outbound_sequence ? 'Regenerate Sequence' : 'Generate Sequence (AI)')}
                </button>
              </div>

              {!data.outbound_sequence && !outboundLoading && (
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: 12 }}>
                  Click Generate to create LinkedIn + email using the configured AI model (or heuristic fallback).
                </p>
              )}

              {data.outbound_sequence && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                  {/* LinkedIn Box */}
                  <div className="code-box">
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8, color: 'var(--primary-light)', fontWeight: 700 }}>
                      <span>LINKEDIN MESSAGE (Target: {data.outbound_sequence.target_role})</span>
                      <button onClick={() => copyToClipboard(data.outbound_sequence!.linkedin_message, 'li')} style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
                        {copiedLi ? <Check size={16} color="#10b981" /> : <Copy size={16} />}
                      </button>
                    </div>
                    {data.outbound_sequence.linkedin_message}
                  </div>

                  {/* Email Box */}
                  <div className="code-box">
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8, color: 'var(--accent-cyan)', fontWeight: 700 }}>
                      <span>FOLLOW-UP EMAIL: {data.outbound_sequence.follow_up_email.subject}</span>
                      <button onClick={() => copyToClipboard(`${data.outbound_sequence!.follow_up_email.subject}\n\n${data.outbound_sequence!.follow_up_email.body}`, 'email')} style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
                        {copiedEmail ? <Check size={16} color="#10b981" /> : <Copy size={16} />}
                      </button>
                    </div>
                    {data.outbound_sequence.follow_up_email.body}
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};

function intToPct(val: number): string {
  return `${Math.round(val * 100)}%`;
}
