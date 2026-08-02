import React, { useState } from 'react';
import { Download, Play, Trophy, Loader2, CheckCircle2, FileSpreadsheet } from 'lucide-react';
import { downloadExportCsv, runPipeline, fetchRanking, RankedCompany } from '../services/api';

export const ExportPanel: React.FC = () => {
  const [ranking, setRanking] = useState<RankedCompany[]>([]);
  const [loadingRank, setLoadingRank] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [runningPipeline, setRunningPipeline] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadTop5 = async () => {
    setLoadingRank(true);
    setError(null);
    try {
      const data = await fetchRanking(5);
      setRanking(data.ranking);
      setStatusMsg(`Top-${data.returned} ranking loaded.`);
    } catch (e: any) {
      setError(e.message || 'Failed to load ranking');
    } finally {
      setLoadingRank(false);
    }
  };

  const handleExport = async () => {
    setExporting(true);
    setError(null);
    try {
      await downloadExportCsv(true);
      setStatusMsg('Master CSV downloaded. Full pack also written under backend/app/data/exports/ (signals, scores, rank, top5, memo).');
    } catch (e: any) {
      setError(e.message || 'Export failed');
    } finally {
      setExporting(false);
    }
  };

  const handlePipeline = async () => {
    setRunningPipeline(true);
    setError(null);
    setStatusMsg(null);
    try {
      const result = await runPipeline(false, true, 5);
      setRanking(result.modules.ranking || []);
      setStatusMsg(
        `Pipeline complete — ${result.modules.brand_dataset} brands. ` +
        `Deliverables: Signals · Scores · Rank · Top5 Outreach · Memo · ${result.modules.export.csv_filename}`
      );
      // Auto-download CSV after pipeline
      await downloadExportCsv(true);
    } catch (e: any) {
      setError(e.message || 'Pipeline failed');
    } finally {
      setRunningPipeline(false);
    }
  };

  React.useEffect(() => {
    loadTop5();
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      <div className="glass-card" style={{ padding: 28 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 16 }}>
          <div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'white', display: 'flex', alignItems: 'center', gap: 10 }}>
              <FileSpreadsheet size={22} color="#06b6d4" />
              Final Deliverables & Pipeline
            </h2>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 6, maxWidth: 640 }}>
              Generates the full assignment pack: (1) Signals Report · (2) Intent Scores · (3) Ranked List ·
              (4) Top-5 Outreach (LinkedIn + Email) · (5) Memo — plus master CSV.
            </p>
          </div>

          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <button className="btn btn-secondary" onClick={loadTop5} disabled={loadingRank}>
              {loadingRank ? <Loader2 size={16} className="spin" /> : <Trophy size={16} />}
              Refresh Top-5
            </button>
            <button className="btn btn-secondary" onClick={handleExport} disabled={exporting}>
              {exporting ? <Loader2 size={16} className="spin" /> : <Download size={16} />}
              Download CSV
            </button>
            <button className="btn btn-primary" onClick={handlePipeline} disabled={runningPipeline}>
              {runningPipeline ? <Loader2 size={16} className="spin" /> : <Play size={16} />}
              Run Full Pipeline
            </button>
          </div>
        </div>

        {statusMsg && (
          <div style={{
            marginTop: 18, padding: '12px 16px', borderRadius: 10,
            background: 'rgba(16, 185, 129, 0.12)', border: '1px solid rgba(16, 185, 129, 0.35)',
            color: '#34d399', fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: 8
          }}>
            <CheckCircle2 size={16} /> {statusMsg}
          </div>
        )}
        {error && (
          <div style={{
            marginTop: 18, padding: '12px 16px', borderRadius: 10,
            background: 'rgba(239, 68, 68, 0.12)', border: '1px solid rgba(239, 68, 68, 0.35)',
            color: '#f87171', fontSize: '0.88rem'
          }}>
            {error}
          </div>
        )}
      </div>

      <div className="glass-card" style={{ padding: 28 }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'white', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
          <Trophy size={18} color="#fbbf24" /> Top-5 Ranked Companies
        </h3>

        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-glass)', color: 'var(--text-muted)', textAlign: 'left' }}>
                <th style={{ padding: '10px 12px' }}>Rank</th>
                <th style={{ padding: '10px 12px' }}>Brand</th>
                <th style={{ padding: '10px 12px' }}>Vertical</th>
                <th style={{ padding: '10px 12px' }}>GMV</th>
                <th style={{ padding: '10px 12px' }}>Score</th>
                <th style={{ padding: '10px 12px' }}>Tier</th>
                <th style={{ padding: '10px 12px' }}>Signals</th>
              </tr>
            </thead>
            <tbody>
              {ranking.length === 0 ? (
                <tr>
                  <td colSpan={7} style={{ padding: 24, textAlign: 'center', color: 'var(--text-muted)' }}>
                    {loadingRank ? 'Loading ranking...' : 'No ranking data yet. Click Refresh Top-5.'}
                  </td>
                </tr>
              ) : (
                ranking.map((r) => (
                  <tr key={r.account_id} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                    <td style={{ padding: '12px', color: '#fbbf24', fontWeight: 800 }}>#{r.rank}</td>
                    <td style={{ padding: '12px', color: 'white', fontWeight: 600 }}>{r.brand_name}</td>
                    <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{r.vertical}</td>
                    <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{r.estimated_gmv}</td>
                    <td style={{ padding: '12px', color: '#34d399', fontWeight: 700 }}>{r.intent_score}</td>
                    <td style={{ padding: '12px' }}>
                      <span className={`badge ${
                        r.intent_tier === 'High Intent' ? 'badge-high' :
                        r.intent_tier === 'Moderate Intent' ? 'badge-moderate' : 'badge-low'
                      }`}>
                        {r.intent_tier}
                      </span>
                    </td>
                    <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{r.signal_count}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
