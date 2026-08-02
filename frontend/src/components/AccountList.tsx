import React, { useState } from 'react';
import { Account, IntentScore } from '../types';
import { Search, ExternalLink, ArrowRight, Filter, Shield } from 'lucide-react';

interface AccountListProps {
  accounts: Account[];
  scores: IntentScore[];
  onSelectAccount: (accountId: string) => void;
}

export const AccountList: React.FC<AccountListProps> = ({
  accounts,
  scores,
  onSelectAccount
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [tierFilter, setTierFilter] = useState<string>('ALL');

  const scoreMap = new Map<string, IntentScore>();
  scores.forEach(s => scoreMap.set(s.account_id, s));

  const filteredAccounts = accounts.filter(acc => {
    const matchesSearch = acc.brand_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          acc.vertical.toLowerCase().includes(searchTerm.toLowerCase());
    
    if (!matchesSearch) return false;

    const scoreObj = scoreMap.get(acc.id);
    if (tierFilter === 'HIGH') return scoreObj?.intent_tier === 'High Intent';
    if (tierFilter === 'MODERATE') return scoreObj?.intent_tier === 'Moderate Intent';
    if (tierFilter === 'LOW') return scoreObj?.intent_tier === 'Low Intent';
    return true;
  }).sort((a, b) => {
    const sA = scoreMap.get(a.id)?.overall_intent_score || 0;
    const sB = scoreMap.get(b.id)?.overall_intent_score || 0;
    return sB - sA;
  });

  return (
    <div className="glass-card" style={{ padding: 28 }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24, flexWrap: 'wrap', gap: 16 }}>
        <div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'white' }}>Target D2C Accounts & Intent Matrix</h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
            Sample dataset of 25 D2C brands evaluating ClickPost's $5M–$100M GMV Ideal Customer Profile.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          {/* Search Box */}
          <div style={{ position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: 12, top: 12, color: 'var(--text-muted)' }} />
            <input
              type="text"
              placeholder="Search brand or vertical..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{
                background: '#090d16',
                border: '1px solid var(--border-glass)',
                borderRadius: 'var(--radius-sm)',
                padding: '10px 14px 10px 36px',
                color: 'white',
                fontSize: '0.88rem',
                outline: 'none',
                width: 240
              }}
            />
          </div>

          {/* Filter Pills */}
          <div style={{ display: 'flex', gap: 6, background: '#090d16', padding: 4, borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-glass)' }}>
            {['ALL', 'HIGH', 'MODERATE', 'LOW'].map(t => (
              <button
                key={t}
                onClick={() => setTierFilter(t)}
                style={{
                  background: tierFilter === t ? 'var(--primary)' : 'transparent',
                  color: tierFilter === t ? 'white' : 'var(--text-muted)',
                  border: 'none',
                  padding: '6px 12px',
                  borderRadius: 'var(--radius-sm)',
                  fontSize: '0.75rem',
                  fontWeight: 700,
                  cursor: 'pointer'
                }}
              >
                {t}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Account Table */}
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-glass)', color: 'var(--text-muted)', fontSize: '0.78rem', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
              <th style={{ padding: '12px 16px' }}>Rank & Brand</th>
              <th style={{ padding: '12px 16px' }}>Vertical</th>
              <th style={{ padding: '12px 16px' }}>GMV Scale</th>
              <th style={{ padding: '12px 16px' }}>Intent Score</th>
              <th style={{ padding: '12px 16px' }}>Confidence</th>
              <th style={{ padding: '12px 16px' }}>Tier</th>
              <th style={{ padding: '12px 16px' }}>Action</th>
            </tr>
          </thead>
          <tbody>
            {filteredAccounts.map((acc, index) => {
              const scoreObj = scoreMap.get(acc.id);
              const scoreVal = scoreObj ? scoreObj.overall_intent_score : 0;
              const confVal = scoreObj?.confidence_pct ?? 0;
              const tier = scoreObj ? scoreObj.intent_tier : 'Low Intent';

              let badgeClass = 'badge-low';
              if (tier === 'High Intent') badgeClass = 'badge-high';
              if (tier === 'Moderate Intent') badgeClass = 'badge-moderate';

              return (
                <tr 
                  key={acc.id}
                  style={{ borderBottom: '1px solid rgba(255,255,255,0.04)', transition: 'background 0.2s' }}
                  className="fade-in"
                >
                  <td style={{ padding: '16px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                      <span style={{ color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', fontSize: '0.85rem', width: 24 }}>
                        #{index + 1}
                      </span>
                      <div>
                        <div style={{ fontWeight: 700, fontSize: '0.98rem', color: 'white' }}>{acc.brand_name}</div>
                        <a 
                          href={`https://${acc.domain}`} 
                          target="_blank" 
                          rel="noreferrer"
                          style={{ fontSize: '0.78rem', color: 'var(--accent-cyan)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 3 }}
                        >
                          {acc.domain} <ExternalLink size={11} />
                        </a>
                      </div>
                    </div>
                  </td>

                  <td style={{ padding: '16px', fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    {acc.vertical}
                  </td>

                  <td style={{ padding: '16px' }}>
                    <span style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid var(--border-glass)', padding: '4px 10px', borderRadius: 'var(--radius-sm)', fontSize: '0.78rem', color: '#e5e7eb', fontFamily: 'var(--font-mono)' }}>
                      {acc.estimated_gmv}
                    </span>
                  </td>

                  <td style={{ padding: '16px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <div style={{ fontSize: '1.1rem', fontWeight: 800, color: scoreVal >= 75 ? '#34d399' : scoreVal >= 50 ? '#fbbf24' : '#9ca3af', width: 45 }}>
                        {scoreVal}
                      </div>
                      <div style={{ flex: 1, maxWidth: 100, height: 6, background: '#1f2937', borderRadius: 10, overflow: 'hidden' }}>
                        <div 
                          style={{ 
                            width: `${scoreVal}%`, 
                            height: '100%', 
                            background: scoreVal >= 75 ? 'linear-gradient(90deg, #10b981, #34d399)' : scoreVal >= 50 ? 'linear-gradient(90deg, #f59e0b, #fbbf24)' : '#6b7280'
                          }} 
                        />
                      </div>
                    </div>
                  </td>

                  <td style={{ padding: '16px', fontFamily: 'var(--font-mono)', fontSize: '0.9rem', color: confVal >= 70 ? '#34d399' : '#9ca3af' }}>
                    {confVal}%
                  </td>

                  <td style={{ padding: '16px' }}>
                    <span className={`badge ${badgeClass}`}>
                      {tier}
                    </span>
                  </td>

                  <td style={{ padding: '16px' }}>
                    <button 
                      className="btn btn-outline" 
                      onClick={() => onSelectAccount(acc.id)}
                      style={{ padding: '6px 14px', fontSize: '0.8rem' }}
                    >
                      Analyze Signals <ArrowRight size={14} />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
