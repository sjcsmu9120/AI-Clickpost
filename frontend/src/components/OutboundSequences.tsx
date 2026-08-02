import React, { useState } from 'react';
import { Account, IntentScore, OutboundSequence } from '../types';
import { generateOutbound } from '../services/api';
import { Send, Copy, Check, Sparkles, Building2, User, Mail, Linkedin } from 'lucide-react';

interface OutboundSequencesProps {
  accounts: Account[];
  scores: IntentScore[];
}

export const OutboundSequences: React.FC<OutboundSequencesProps> = ({ accounts, scores }) => {
  const [selectedAccId, setSelectedAccId] = useState<string>(accounts[0]?.id || 'acc_1');
  const [sequence, setSequence] = useState<OutboundSequence | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [copiedLi, setCopiedLi] = useState<boolean>(false);
  const [copiedEmail, setCopiedEmail] = useState<boolean>(false);

  // Top 5 High-scored accounts
  const scoreMap = new Map<string, IntentScore>();
  scores.forEach(s => scoreMap.set(s.account_id, s));
  
  const sortedAccounts = [...accounts].sort((a, b) => {
    const sA = scoreMap.get(a.id)?.overall_intent_score || 0;
    const sB = scoreMap.get(b.id)?.overall_intent_score || 0;
    return sB - sA;
  });

  const top5 = sortedAccounts.slice(0, 5);

  const handleGenerate = async (accId: string) => {
    setSelectedAccId(accId);
    setLoading(true);
    try {
      const res = await generateOutbound(accId);
      setSequence(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const copyText = (text: string, isLi: boolean) => {
    navigator.clipboard.writeText(text);
    if (isLi) {
      setCopiedLi(true);
      setTimeout(() => setCopiedLi(false), 2000);
    } else {
      setCopiedEmail(true);
      setTimeout(() => setCopiedEmail(false), 2000);
    }
  };

  const currentAcc = accounts.find(a => a.id === selectedAccId);
  const currentScore = scoreMap.get(selectedAccId);

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: 24 }} className="fade-in">
      {/* Sidebar - Top 5 Accounts */}
      <div className="glass-card" style={{ padding: 20 }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 800, color: 'white', marginBottom: 6, display: 'flex', alignItems: 'center', gap: 6 }}>
          <Sparkles size={18} className="text-primary" /> Top 5 High-Intent Accounts
        </h3>
        <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: 18 }}>
          Select an account to activate personalized LinkedIn + Email sequences.
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {top5.map((acc, idx) => {
            const sc = scoreMap.get(acc.id);
            const isSelected = acc.id === selectedAccId;

            return (
              <div
                key={acc.id}
                onClick={() => handleGenerate(acc.id)}
                style={{
                  padding: 14,
                  borderRadius: 'var(--radius-sm)',
                  background: isSelected ? 'rgba(99, 102, 241, 0.15)' : '#090d16',
                  border: isSelected ? '1px solid var(--primary)' : '1px solid var(--border-glass)',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 }}>
                  <span style={{ fontWeight: 700, fontSize: '0.92rem', color: isSelected ? 'white' : '#e5e7eb' }}>
                    #{idx + 1} {acc.brand_name}
                  </span>
                  <span className="badge badge-high" style={{ padding: '2px 8px', fontSize: '0.68rem' }}>
                    {sc?.overall_intent_score || 0}/100
                  </span>
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  {acc.vertical} • {acc.estimated_gmv}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Main Studio Display */}
      <div className="glass-card" style={{ padding: 28 }}>
        {currentAcc && (
          <div style={{ marginBottom: 20, borderBottom: '1px solid var(--border-glass)', paddingBottom: 16 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div>
                <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'white' }}>
                  {currentAcc.brand_name} Outbound Campaign Studio
                </h2>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
                  Anchor Intent Signal: <strong>"{sequence?.primary_signal_referenced || 'Captured Logistics & Hiring Pain'}"</strong>
                </div>
              </div>
              <button 
                className="btn btn-primary" 
                onClick={() => handleGenerate(currentAcc.id)}
                disabled={loading}
              >
                <Send size={15} /> {loading ? 'Generating...' : 'Generate New Variation'}
              </button>
            </div>
          </div>
        )}

        {loading ? (
          <div style={{ padding: 60, textAlign: 'center', color: 'var(--text-muted)' }}>
            AI Model is crafting signal-grounded sequence for {currentAcc?.brand_name}...
          </div>
        ) : sequence ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
            {/* LinkedIn Card */}
            <div>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#38bdf8', fontWeight: 700, fontSize: '0.9rem' }}>
                  <Linkedin size={18} /> STEP 1: LINKEDIN MESSAGE (Target: {sequence.target_role})
                </div>
                <button 
                  className="btn btn-secondary" 
                  onClick={() => copyText(sequence.linkedin_message, true)}
                  style={{ padding: '6px 12px', fontSize: '0.78rem' }}
                >
                  {copiedLi ? <Check size={14} color="#10b981" /> : <Copy size={14} />}
                  {copiedLi ? 'Copied!' : 'Copy Copy'}
                </button>
              </div>
              <div className="code-box">
                {sequence.linkedin_message}
              </div>
            </div>

            {/* Follow-up Email Card */}
            <div>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--accent-emerald)', fontWeight: 700, fontSize: '0.9rem' }}>
                  <Mail size={18} /> STEP 2: FOLLOW-UP EMAIL SEQUENCE
                </div>
                <button 
                  className="btn btn-secondary" 
                  onClick={() => copyText(`Subject: ${sequence.follow_up_email.subject}\n\n${sequence.follow_up_email.body}`, false)}
                  style={{ padding: '6px 12px', fontSize: '0.78rem' }}
                >
                  {copiedEmail ? <Check size={14} color="#10b981" /> : <Copy size={14} />}
                  {copiedEmail ? 'Copied!' : 'Copy Full Email'}
                </button>
              </div>

              <div className="code-box" style={{ marginBottom: 10 }}>
                <strong style={{ color: 'var(--accent-amber)' }}>Subject:</strong> {sequence.follow_up_email.subject}
              </div>

              <div className="code-box">
                {sequence.follow_up_email.body}
              </div>
            </div>
          </div>
        ) : (
          <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>
            Select an account on the left to generate the outbound campaign.
          </div>
        )}
      </div>
    </div>
  );
};
