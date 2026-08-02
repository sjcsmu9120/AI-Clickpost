"""
Explainable Intent Scoring (pure Python)

Categories (assignment-aligned):
  Hiring +30 | Complaints +20 | Competitor +30 | Growth +10 | Leadership +10

Also produces:
  - score_reasons  e.g. "Hiring Returns Manager (+30)"
  - confidence_pct from evidence quality
  - ai_summary     2–3 line narrative (rule-based; optional LLM)
  - missing_data   e.g. "No reviews found"
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from app.models.schemas import Account, CategoryScore, IntentScore, SignalItem
from app.services.llm_service import LLMService

# Map legacy labels → assignment labels
_CATEGORY_ALIASES = {
    "Hiring": "Hiring",
    "Complaint": "Complaints",
    "Complaints": "Complaints",
    "Tech-Stack": "Competitor",
    "Competitor": "Competitor",
    "Growth": "Growth",
    "Trigger Event": "Leadership",
    "Leadership": "Leadership",
    "Trigger": "Leadership",
}

# Human-readable missing messages
_MISSING_MSG = {
    "Hiring": "No hiring data available",
    "Complaints": "No reviews found",
    "Competitor": "No competitor / tech-stack data found",
    "Growth": "No growth / news / blog signals found",
    "Leadership": "No leadership / org-change signals found",
}


class IntentScorer:
    CATEGORY_POINTS: Dict[str, int] = {
        "Hiring": 30,
        "Complaints": 20,
        "Competitor": 30,
        "Growth": 10,
        "Leadership": 10,
    }

    CATEGORY_WEIGHTS: Dict[str, float] = {
        "Hiring": 0.30,
        "Complaints": 0.20,
        "Competitor": 0.30,
        "Growth": 0.10,
        "Leadership": 0.10,
    }

    @staticmethod
    def normalize_category(raw: str) -> str:
        return _CATEGORY_ALIASES.get(raw, raw if raw in IntentScorer.CATEGORY_POINTS else "Growth")

    @staticmethod
    def _confidence_pct(signals: List[SignalItem], categories_hit: int) -> float:
        """
        Confidence from evidence:
          60% average signal confidence + 40% category coverage (0–5).
        """
        if not signals:
            return 0.0
        avg = sum(s.confidence_score for s in signals) / len(signals)
        coverage = categories_hit / 5.0
        return round(min(100.0, max(0.0, (0.6 * avg + 0.4 * coverage) * 100)), 1)

    @staticmethod
    def _build_ai_summary(
        account: Account,
        overall_score: float,
        category_data: Dict[str, List[SignalItem]],
        missing_data: List[str],
    ) -> str:
        parts: List[str] = []
        if category_data.get("Hiring"):
            parts.append("expanding / hiring for CX or returns operations")
        if category_data.get("Complaints"):
            parts.append("facing delivery/return-related customer complaints")
        if category_data.get("Competitor"):
            parts.append("using or evaluating competitor post-purchase tooling")
        if category_data.get("Growth"):
            parts.append("showing growth or expansion pressure on logistics")
        if category_data.get("Leadership"):
            parts.append("recent leadership change that often resets vendor evaluation")

        if not parts:
            return (
                f"{account.brand_name} has limited public post-purchase signals today "
                f"({'; '.join(missing_data[:2]) if missing_data else 'sparse evidence'}). "
                f"Monitor for hiring or review spikes before prioritising SDR time."
            )

        joined = ", while ".join(parts) if len(parts) > 1 else parts[0]
        need = (
            "indicating a strong need for a post-purchase / returns platform like ClickPost."
            if overall_score >= 50
            else "suggesting moderate post-purchase interest worth light nurture."
        )
        return (
            f"{account.brand_name} is {joined}, {need} "
            f"Intent score {overall_score}/100 is driven only by collected public evidence."
        )

    @staticmethod
    def _short_reason_label(cat: str, title: str, points: int) -> str:
        # Prefer short readable reason like "Hiring Returns Manager (+30)"
        clean = title
        for prefix in (
            "Hiring signal:", "Complaint signal:", "Competitor / tech-stack signal at",
            "Growth signal:", "Trigger event:", "Hiring:", "Leadership:",
        ):
            if clean.lower().startswith(prefix.lower()):
                clean = clean[len(prefix):].strip(" :")
                break
        if len(clean) > 60:
            clean = clean[:57] + "..."
        return f"{cat}: {clean} (+{points})"

    @staticmethod
    def score_account(
        account: Account,
        signals: List[SignalItem],
        use_llm: bool = False,
    ) -> IntentScore:
        category_data: Dict[str, List[SignalItem]] = {
            "Hiring": [],
            "Complaints": [],
            "Competitor": [],
            "Growth": [],
            "Leadership": [],
        }

        sources: List[str] = []
        for sig in signals or []:
            cat = IntentScorer.normalize_category(sig.category)
            if cat not in category_data:
                cat = "Growth"
            category_data[cat].append(sig)
            if sig.source_name and sig.source_name not in sources:
                sources.append(sig.source_name)

        category_scores: Dict[str, CategoryScore] = {}
        total_points = 0
        score_reasons: List[str] = []
        buying_triggers: List[str] = []
        missing_data: List[str] = []

        for cat, points in IntentScorer.CATEGORY_POINTS.items():
            cat_signals = category_data[cat]
            count = len(cat_signals)
            weight = IntentScorer.CATEGORY_WEIGHTS[cat]

            if count == 0:
                contribution = 0.0
                score_val = 0.0
                summary = _MISSING_MSG[cat]
                missing_data.append(_MISSING_MSG[cat])
            else:
                contribution = float(points)
                score_val = float(points)
                total_points += points
                title = cat_signals[0].title
                reason = IntentScorer._short_reason_label(cat, title, points)
                score_reasons.append(reason)
                buying_triggers.append(f"{cat}: {title}")
                conf = int(sum(s.confidence_score for s in cat_signals) / count * 100)
                summary = f"+{points} pts · {count} signal(s) · conf ~{conf}%"

            category_scores[cat] = CategoryScore(
                score=score_val,
                weight=weight,
                contribution=contribution,
                signal_count=count,
                summary=summary,
            )

        overall_score = float(min(100, max(0, total_points)))
        categories_hit = sum(1 for c, sigs in category_data.items() if sigs)
        confidence_pct = IntentScorer._confidence_pct(signals or [], categories_hit)

        if overall_score >= 70:
            intent_tier = "High Intent"
        elif overall_score >= 40:
            intent_tier = "Moderate Intent"
        else:
            intent_tier = "Low Intent"

        reasons_txt = " · ".join(score_reasons) if score_reasons else "No scoring signals"
        explainable_rationale = (
            f"Score: {overall_score}/100 · Confidence: {confidence_pct}%. "
            f"Breakdown: {reasons_txt}."
        )
        sales_leader_defense = (
            f"{account.brand_name}: public evidence supports {intent_tier}. "
            f"{reasons_txt}. "
            f"{'Prioritise SDR outreach now.' if overall_score >= 50 else 'Keep on watchlist.'}"
        )

        ai_summary = IntentScorer._build_ai_summary(
            account, overall_score, category_data, missing_data
        )

        # Optional LLM polish for summary only (never changes numeric score)
        if use_llm and signals:
            prompt = (
                f"Company: {account.brand_name}\n"
                f"Intent score: {overall_score}/100 (confidence {confidence_pct}%)\n"
                f"Signals: {[f'{s.category}: {s.title} (source: {s.source_name})' for s in signals]}\n"
                f"Missing: {missing_data}\n\n"
                "Write a 2-3 sentence sales summary for ClickPost SDRs. "
                "Mention only the signals listed. No invented facts."
            )
            llm = LLMService.generate_completion(
                prompt=prompt,
                system_instruction="You write concise B2B intent summaries for ClickPost.",
            )
            if llm and len(llm.strip()) > 40:
                ai_summary = llm.strip()

        return IntentScore(
            account_id=account.id,
            brand_name=account.brand_name,
            overall_intent_score=overall_score,
            intent_tier=intent_tier,
            category_scores=category_scores,
            buying_triggers=buying_triggers,
            explainable_rationale=explainable_rationale,
            sales_leader_defense=sales_leader_defense,
            score_reasons=score_reasons,
            score_breakdown={c: category_scores[c].contribution for c in category_scores},
            confidence_pct=confidence_pct,
            ai_summary=ai_summary,
            missing_data=missing_data,
            sources=sources,
        )
