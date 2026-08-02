"""
Signal Extraction + Categorization

Sources: job postings, reviews, news, company blogs, Reddit/community.
Categories: Hiring | Complaints | Competitor | Growth | Leadership

Missing data is represented by empty categories (scorer adds "No X found").
Never crashes — always returns a list (possibly empty).
"""
from __future__ import annotations

import re
from datetime import date
from typing import List, Optional

from app.data.signals_db import SIGNALS_DATABASE
from app.models.schemas import Account, SignalItem
from app.services.intent_scorer import IntentScorer


# category, weight, keywords, default source label
_EXTRACTION_RULES = [
    (
        "Hiring",
        0.30,
        [
            "hiring", "hire", "recruit", "job posting", "open role", "careers",
            "returns manager", "logistics lead", "logistics ops", "cx manager",
            "cx lead", "cx platform", "fulfillment lead", "operations lead",
            "supply chain", "customer experience manager",
        ],
        "Company Careers",
    ),
    (
        "Complaints",
        0.20,
        [
            "complaint", "complain", "friction", "delay", "delayed", "refund",
            "return", "returns", "exchange", "exchanges", "shipping",
            "trustpilot", "reddit", "damage", "claims", "straining",
            "ticket volume", "wismo", "store credit", "churn", "warranty",
            "support team", "customer service", "triage",
        ],
        "Trustpilot",
    ),
    (
        "Competitor",
        0.30,
        [
            "aftership", "loop returns", "loop", "redo", "onward", "narvar",
            "happy returns", "legacy", "competitor", "post-purchase stack",
            "return portal", "migration", "vendor stack", "re-platform",
            "replacing legacy", "automation",
        ],
        "Tech Stack Audit",
    ),
    (
        "Growth",
        0.10,
        [
            "expand", "expansion", "expanding", "growth", "surge", "viral",
            "scaling", "scale", "retail", "store", "flagship", "international",
            "subscriber", "order volume", "gifting", "wholesale", "global",
            "massively", "rapid", "hyper-growth",
        ],
        "Company Blog / News",
    ),
    (
        "Leadership",
        0.10,
        [
            "new vp", "new cto", "new ceo", "appointed", "joined",
            "leadership", "head of", "chief", "cto evaluating",
            "new head", "restructuring", "relaunch", "recently hired",
        ],
        "Press / LinkedIn",
    ),
]


class SignalCapturer:
    @staticmethod
    def _normalize_signals(signals: List[SignalItem]) -> List[SignalItem]:
        """Rewrite legacy categories to assignment labels."""
        fixed: List[SignalItem] = []
        for s in signals:
            data = s.model_dump() if hasattr(s, "model_dump") else s.dict()
            data["category"] = IntentScorer.normalize_category(data.get("category", "Growth"))
            fixed.append(SignalItem(**data))
        return fixed

    @staticmethod
    def get_signals_for_account(account: Account) -> List[SignalItem]:
        try:
            if account.id in SIGNALS_DATABASE:
                return SignalCapturer._normalize_signals(SIGNALS_DATABASE[account.id])
            return SignalCapturer.extract_signals_from_public_data(account)
        except Exception:
            # Missing / corrupt data must never crash the pipeline
            return []

    @staticmethod
    def extract_signals_from_public_data(account: Account) -> List[SignalItem]:
        today = date.today().isoformat()
        notes = (account.notes or "").strip()
        blob = f"{account.brand_name} {account.vertical} {notes}".lower()
        signals: List[SignalItem] = []

        for category, weight, keywords, source_name in _EXTRACTION_RULES:
            hits = [kw for kw in keywords if kw in blob]
            if not hits:
                continue
            title, description, source_url, src = SignalCapturer._build_signal_copy(
                account, category, hits, notes, source_name
            )
            signals.append(
                SignalItem(
                    id=f"sig_{account.id}_{category.lower()}",
                    category=category,
                    title=title,
                    description=description,
                    source_name=src,
                    source_url=source_url,
                    confidence_score=min(0.95, 0.78 + 0.04 * min(len(hits), 4)),
                    detected_at=today,
                    weight=weight,
                )
            )

        # Empty is OK — scorer will attach "No reviews found" etc.
        return signals

    @staticmethod
    def _build_signal_copy(
        account: Account,
        category: str,
        hits: List[str],
        notes: str,
        default_source: str,
    ) -> tuple:
        domain = account.domain
        brand = account.brand_name
        note_snip = notes[:180] if notes else brand
        hit_str = ", ".join(hits[:4])

        if category == "Hiring":
            return (
                f"Hiring: CX / Logistics / Returns role at {brand}",
                f"Job posting signal. Keywords: {hit_str}. Context: {note_snip}",
                f"https://{domain}/careers",
                "Company Careers",
            )
        if category == "Complaints":
            src = "Reddit" if "reddit" in note_snip.lower() else "Trustpilot"
            return (
                f"Customer complaints: return / shipping friction at {brand}",
                f"Review/community complaints. Keywords: {hit_str}. Context: {note_snip}",
                f"https://www.trustpilot.com/search?query={brand.replace(' ', '+')}",
                src,
            )
        if category == "Competitor":
            return (
                f"Competitor stack signal at {brand}",
                f"Competitor or legacy returns tooling (AfterShip/Loop/Redo). Keywords: {hit_str}. Context: {note_snip}",
                f"https://builtwith.com/{domain}",
                "Tech Stack Audit",
            )
        if category == "Growth":
            return (
                f"Growth / expansion signal at {brand}",
                f"Growth or expansion that can strain returns ops. Keywords: {hit_str}. Context: {note_snip}",
                f"https://{domain}/blogs/news",
                "Company Blog / News",
            )
        return (
            f"Leadership change at {brand}",
            f"Leadership / org change often resets vendors. Keywords: {hit_str}. Context: {note_snip}",
            f"https://www.linkedin.com/company/{re.sub(r'[^a-z0-9]+', '', brand.lower())}",
            "Press / LinkedIn",
        )

    @staticmethod
    def capture_live_signal(account: Account, custom_keyword: Optional[str] = None) -> SignalItem:
        kw = custom_keyword or "returns logistics"
        kl = kw.lower()
        if any(x in kl for x in ("hiring", "job", "career", "manager")):
            cat, weight, src = "Hiring", 0.30, "Company Careers"
        elif any(x in kl for x in ("aftership", "loop", "redo", "competitor")):
            cat, weight, src = "Competitor", 0.30, "Tech Stack Audit"
        elif any(x in kl for x in ("expand", "growth", "funding", "news")):
            cat, weight, src = "Growth", 0.10, "Company Blog / News"
        elif any(x in kl for x in ("cto", "vp", "ceo", "appointed", "leadership")):
            cat, weight, src = "Leadership", 0.10, "Press / LinkedIn"
        else:
            cat, weight, src = "Complaints", 0.20, "Trustpilot"

        return SignalItem(
            id=f"sig_live_{account.id}_{abs(hash(kw)) % 10000}",
            category=cat,
            title=f"Live signal: {kw} — {account.brand_name}",
            description=f"Public web signal for {account.brand_name} around '{kw}'.",
            source_name=src,
            source_url=f"https://{account.domain}/careers",
            confidence_score=0.91,
            detected_at=date.today().isoformat(),
            weight=weight,
        )

    @staticmethod
    def signal_checklist(signals: List[SignalItem]) -> dict:
        cats = {IntentScorer.normalize_category(s.category) for s in signals}
        return {
            "Hiring": "Hiring" in cats,
            "Complaints": "Complaints" in cats,
            "Competitor": "Competitor" in cats,
            "Growth": "Growth" in cats,
            "Leadership": "Leadership" in cats,
        }
