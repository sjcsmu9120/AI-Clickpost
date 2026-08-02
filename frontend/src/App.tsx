import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { StatsOverview } from './components/StatsOverview';
import { AccountList } from './components/AccountList';
import { AccountDetailModal } from './components/AccountDetailModal';
import { OutboundSequences } from './components/OutboundSequences';
import { MemoViewer } from './components/MemoViewer';
import { TaxonomyGuide } from './components/TaxonomyGuide';
import { ExportPanel } from './components/ExportPanel';

import { Account, IntentScore, SystemOverviewStats } from './types';
import { fetchAccounts, fetchScores, fetchStats } from './services/api';

export function App() {
  const [activeTab, setActiveTab] = useState<string>('dashboard');
  const [stats, setStats] = useState<SystemOverviewStats | null>(null);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [scores, setScores] = useState<IntentScore[]>([]);
  const [selectedAccountId, setSelectedAccountId] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    setLoading(true);
    setLoadError(null);

    const [statsRes, accountsRes, scoresRes] = await Promise.allSettled([
      fetchStats(),
      fetchAccounts(),
      fetchScores(),
    ]);

    if (statsRes.status === 'fulfilled') setStats(statsRes.value);
    if (accountsRes.status === 'fulfilled') setAccounts(accountsRes.value);
    if (scoresRes.status === 'fulfilled') setScores(scoresRes.value);

    const failures: string[] = [];
    if (statsRes.status === 'rejected') failures.push('stats');
    if (accountsRes.status === 'rejected') failures.push('accounts');
    if (scoresRes.status === 'rejected') failures.push('scores');

    if (failures.length === 3) {
      setLoadError(
        'Backend se connect nahi ho paya. Ensure FastAPI is running on port 8090, then Retry.'
      );
    } else if (failures.length > 0) {
      setLoadError(`Partial load — failed: ${failures.join(', ')}. Dashboard still shows available data.`);
    }

    setLoading(false);
  };

  const hasDashboardData = accounts.length > 0 || scores.length > 0;

  return (
    <div className="app-container">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
      />

      <StatsOverview stats={stats} />

      <main style={{ marginTop: 24 }}>
        {loading ? (
          <div style={{ padding: 60, textAlign: 'center', color: 'var(--text-muted)' }}>
            Loading ClickPost Intent Activation Platform...
            <div style={{ marginTop: 10, fontSize: '0.82rem' }}>
              Scoring is pure Python (no LLM) — this should finish in seconds.
            </div>
          </div>
        ) : loadError && !hasDashboardData ? (
          <div className="glass-card" style={{ padding: 40, textAlign: 'center' }}>
            <h3 style={{ color: 'white', marginBottom: 10 }}>Dashboard could not load</h3>
            <p style={{ color: 'var(--text-muted)', marginBottom: 20 }}>{loadError}</p>
            <button className="btn btn-primary" onClick={loadInitialData}>
              Retry
            </button>
          </div>
        ) : (
          <>
            {loadError && (
              <div
                style={{
                  marginBottom: 16,
                  padding: '12px 16px',
                  borderRadius: 8,
                  border: '1px solid rgba(245, 158, 11, 0.4)',
                  background: 'rgba(245, 158, 11, 0.08)',
                  color: '#fbbf24',
                  fontSize: '0.85rem',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: 12,
                }}
              >
                <span>{loadError}</span>
                <button className="btn btn-outline" style={{ padding: '4px 12px', fontSize: '0.78rem' }} onClick={loadInitialData}>
                  Retry
                </button>
              </div>
            )}

            {activeTab === 'dashboard' && (
              <AccountList
                accounts={accounts}
                scores={scores}
                onSelectAccount={(id) => setSelectedAccountId(id)}
              />
            )}

            {activeTab === 'outbound' && (
              <OutboundSequences
                accounts={accounts}
                scores={scores}
              />
            )}

            {activeTab === 'taxonomy' && (
              <TaxonomyGuide />
            )}

            {activeTab === 'export' && (
              <ExportPanel />
            )}

            {activeTab === 'memo' && (
              <MemoViewer />
            )}
          </>
        )}
      </main>

      <AccountDetailModal
        accountId={selectedAccountId}
        onClose={() => setSelectedAccountId(null)}
      />
    </div>
  );
}

export default App;
