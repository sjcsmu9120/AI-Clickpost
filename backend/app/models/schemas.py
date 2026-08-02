from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SignalItem(BaseModel):
    id: str
    # Canonical: Hiring | Complaints | Competitor | Growth | Leadership
    # (legacy aliases Tech-Stack / Trigger Event / Complaint still accepted)
    category: str
    title: str
    description: str
    source_name: str
    source_url: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    detected_at: str
    weight: float


class Account(BaseModel):
    id: str
    brand_name: str
    domain: str
    vertical: str
    estimated_gmv: str
    icp_fit: bool
    location: str
    notes: Optional[str] = ""


class CategoryScore(BaseModel):
    score: float
    weight: float
    contribution: float
    signal_count: int
    summary: str


class IntentScore(BaseModel):
    account_id: str
    brand_name: str
    overall_intent_score: float  # 0 to 100
    intent_tier: str  # High / Moderate / Low Intent
    category_scores: Dict[str, CategoryScore]
    buying_triggers: List[str]
    explainable_rationale: str
    sales_leader_defense: str
    # Explainable points e.g. "Hiring Returns Manager (+30)"
    score_reasons: List[str] = Field(default_factory=list)
    score_breakdown: Dict[str, float] = Field(default_factory=dict)
    # Evidence confidence 0–100 (from signal confidences + coverage)
    confidence_pct: float = 0.0
    # 2–3 line AI / rule summary for sales
    ai_summary: str = ""
    # Explicit missing-data notes (no crash, graceful continue)
    missing_data: List[str] = Field(default_factory=list)
    # Flattened sources for export
    sources: List[str] = Field(default_factory=list)


class OutboundSequence(BaseModel):
    account_id: str
    brand_name: str
    intent_score: float
    target_role: str
    primary_signal_referenced: str
    linkedin_message: str
    follow_up_email: Dict[str, str]
    value_proposition: str


class AccountDetailResponse(BaseModel):
    account: Account
    signals: List[SignalItem]
    score: Optional[IntentScore] = None
    outbound_sequence: Optional[OutboundSequence] = None


class SystemOverviewStats(BaseModel):
    total_accounts: int
    high_intent_count: int
    moderate_intent_count: int
    low_intent_count: int
    total_signals_captured: int
    active_ai_provider: str
    has_api_key: bool
