import React from 'react';
import { SystemOverviewStats } from '../types';
import { Building2, TrendingUp, Radio } from 'lucide-react';

interface StatsOverviewProps {
  stats: SystemOverviewStats | null;
}

export const StatsOverview: React.FC<StatsOverviewProps> = ({ stats }) => {
  if (!stats) return null;

  return (
    <div className="stats-grid">
      <div className="glass-card stat-card">
        <div>
          <div className="stat-lbl">Target D2C Brands</div>
          <div className="stat-val">{stats.total_accounts}</div>
        </div>
        <div className="stat-icon-wrapper">
          <Building2 size={24} />
        </div>
      </div>

      <div className="glass-card stat-card">
        <div>
          <div className="stat-lbl">High Intent Accounts (&gt;75)</div>
          <div className="stat-val" style={{ color: '#34d399', WebkitTextFillColor: '#34d399' }}>
            {stats.high_intent_count}
          </div>
        </div>
        <div className="stat-icon-wrapper" style={{ background: 'rgba(16, 185, 129, 0.12)', color: '#34d399' }}>
          <TrendingUp size={24} />
        </div>
      </div>

      <div className="glass-card stat-card">
        <div>
          <div className="stat-lbl">Signals Captured</div>
          <div className="stat-val">{stats.total_signals_captured}</div>
        </div>
        <div className="stat-icon-wrapper" style={{ background: 'rgba(6, 182, 212, 0.12)', color: '#06b6d4' }}>
          <Radio size={24} />
        </div>
      </div>

      <div className="glass-card stat-card">
        <div>
          <div className="stat-lbl">Moderate Intent</div>
          <div className="stat-val" style={{ color: '#fbbf24', WebkitTextFillColor: '#fbbf24' }}>
            {stats.moderate_intent_count}
          </div>
        </div>
        <div className="stat-icon-wrapper" style={{ background: 'rgba(245, 158, 11, 0.12)', color: '#fbbf24' }}>
          <TrendingUp size={24} />
        </div>
      </div>
    </div>
  );
};
