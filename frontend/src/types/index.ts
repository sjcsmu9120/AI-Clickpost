export interface SignalItem {
  id: string;
  category: "Hiring" | "Complaints" | "Competitor" | "Growth" | "Leadership" | "Complaint" | "Tech-Stack" | "Trigger Event";
  title: string;
  description: string;
  source_name: string;
  source_url: string;
  confidence_score: number;
  detected_at: string;
  weight: number;
}

export interface Account {
  id: string;
  brand_name: string;
  domain: string;
  vertical: string;
  estimated_gmv: string;
  icp_fit: boolean;
  location: string;
  notes?: string;
}

export interface CategoryScore {
  score: number;
  weight: number;
  contribution: number;
  signal_count: number;
  summary: string;
}

export interface IntentScore {
  account_id: string;
  brand_name: string;
  overall_intent_score: number;
  intent_tier: "High Intent" | "Moderate Intent" | "Low Intent";
  category_scores: Record<string, CategoryScore>;
  buying_triggers: string[];
  explainable_rationale: string;
  sales_leader_defense: string;
  score_reasons?: string[];
  score_breakdown?: Record<string, number>;
  confidence_pct?: number;
  ai_summary?: string;
  missing_data?: string[];
  sources?: string[];
}

export interface OutboundSequence {
  account_id: string;
  brand_name: string;
  intent_score: number;
  target_role: string;
  primary_signal_referenced: string;
  linkedin_message: string;
  follow_up_email: {
    subject: string;
    body: string;
  };
  value_proposition: string;
}

export interface AccountDetailResponse {
  account: Account;
  signals: SignalItem[];
  score: IntentScore | null;
  outbound_sequence: OutboundSequence | null;
}

export interface SystemOverviewStats {
  total_accounts: number;
  high_intent_count: number;
  moderate_intent_count: number;
  low_intent_count: number;
  total_signals_captured: number;
  active_ai_provider: string;
  has_api_key: boolean;
}
