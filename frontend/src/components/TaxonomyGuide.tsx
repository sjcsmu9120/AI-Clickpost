import React from 'react';
import { ShieldCheck, Briefcase, MessageSquareWarning, Layers, TrendingUp, UserCheck } from 'lucide-react';

export const TaxonomyGuide: React.FC = () => {
  const categories = [
    {
      title: "1. Hiring",
      weight: "+30 pts",
      icon: Briefcase,
      color: "#6366f1",
      desc: "Job postings (Careers / LinkedIn / Greenhouse / Lever) for Returns Manager, Logistics Ops, CX Lead.",
      why: "Budget + priority on post-purchase ops. Source tracked per signal."
    },
    {
      title: "2. Complaints",
      weight: "+20 pts",
      icon: MessageSquareWarning,
      color: "#f43f5e",
      desc: "Trustpilot / Reddit / reviews on delayed refunds, shipping, return portal friction.",
      why: "Verbatim customer pain SDRs can cite. Missing data → 'No reviews found'."
    },
    {
      title: "3. Competitor",
      weight: "+30 pts",
      icon: Layers,
      color: "#06b6d4",
      desc: "AfterShip, Loop, Redo, Onward, or legacy return stack signals.",
      why: "Displacement / upgrade opportunity for ClickPost."
    },
    {
      title: "4. Growth",
      weight: "+10 pts",
      icon: TrendingUp,
      color: "#10b981",
      desc: "News / company blogs: GMV surge, retail expansion, international launch.",
      why: "Volume growth strains returns ops before logistics break."
    },
    {
      title: "5. Leadership",
      weight: "+10 pts",
      icon: UserCheck,
      color: "#a855f7",
      desc: "New CX Head, VP Ops, CTO, Founder appointments (press / LinkedIn).",
      why: "New leaders re-evaluate vendors in first 90 days."
    }
  ];

  return (
    <div className="glass-card fade-in" style={{ padding: 32, maxWidth: 1100, margin: '0 auto' }}>
      <div style={{ marginBottom: 28, borderBottom: '1px solid var(--border-glass)', paddingBottom: 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <ShieldCheck size={28} className="text-primary" />
          <div>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'white' }}>
              Layer 1: ClickPost ICP Buying Intent Signal Taxonomy
            </h2>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
              Strategic breakdown of what signals buying intent for ClickPost's $5M–$100M GMV US D2C target brands.
            </p>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 20 }}>
        {categories.map((cat, idx) => {
          const IconComp = cat.icon;
          return (
            <div key={idx} style={{ background: '#090d16', border: '1px solid var(--border-glass)', borderRadius: 'var(--radius-sm)', padding: 20 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <div style={{ width: 36, height: 36, borderRadius: 'var(--radius-sm)', background: `${cat.color}20`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: cat.color }}>
                    <IconComp size={20} />
                  </div>
                  <strong style={{ fontSize: '1rem', color: 'white' }}>{cat.title}</strong>
                </div>
                <span className="badge badge-category" style={{ borderColor: cat.color, color: cat.color }}>
                  {cat.weight}
                </span>
              </div>

              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: 12 }}>
                {cat.desc}
              </p>

              <div style={{ fontSize: '0.8rem', color: '#d1d5db', background: 'rgba(255,255,255,0.03)', padding: 10, borderRadius: 'var(--radius-sm)', borderLeft: `3px solid ${cat.color}` }}>
                <strong>Why it signals intent:</strong> {cat.why}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
