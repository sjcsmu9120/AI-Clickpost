import React from 'react';
import { Zap, ShieldCheck, FileText, LayoutDashboard, Target, Download } from 'lucide-react';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
}) => {
  return (
    <header className="navbar">
      <div className="nav-brand">
        <div className="brand-icon">
          <Zap size={24} />
        </div>
        <div>
          <div className="brand-title">ClickPost Intent AI</div>
          <div className="brand-subtitle">Outbound Activation Platform</div>
        </div>
      </div>

      <nav className="nav-links">
        <button
          className={`nav-link ${activeTab === 'dashboard' ? 'active' : ''}`}
          onClick={() => setActiveTab('dashboard')}
        >
          <LayoutDashboard size={17} /> Dashboard
        </button>
        <button
          className={`nav-link ${activeTab === 'outbound' ? 'active' : ''}`}
          onClick={() => setActiveTab('outbound')}
        >
          <Target size={17} /> Outbound Studio
        </button>
        <button
          className={`nav-link ${activeTab === 'taxonomy' ? 'active' : ''}`}
          onClick={() => setActiveTab('taxonomy')}
        >
          <ShieldCheck size={17} /> Signal Taxonomy
        </button>
        <button
          className={`nav-link ${activeTab === 'export' ? 'active' : ''}`}
          onClick={() => setActiveTab('export')}
        >
          <Download size={17} /> Export & Rank
        </button>
        <button
          className={`nav-link ${activeTab === 'memo' ? 'active' : ''}`}
          onClick={() => setActiveTab('memo')}
        >
          <FileText size={17} /> Strategy Memo
        </button>
      </nav>
    </header>
  );
};
