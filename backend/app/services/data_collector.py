"""
Step 2 — Public Data Collection

Collects multi-source public observations per brand:
  Careers | LinkedIn Jobs / Greenhouse / Lever | Trustpilot | Reddit
  Company Blog | News | Press Releases | Homepage / Returns policy

Default mode is curated (demo-stable). live=True attempts real HTML fetches.
Persists JSON under app/data/collected/ for signal extraction.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

from app.models.schemas import Account

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "collected"
DATA_DIR.mkdir(parents=True, exist_ok=True)

INTENT_KEYWORDS = {
    "Hiring": [
        "returns manager", "logistics", "customer experience", "cx manager",
        "fulfillment", "supply chain", "post-purchase", "operations manager",
        "careers", "we're hiring", "join our team", "open roles", "hiring",
    ],
    "Complaint": [
        "refund", "return", "exchange", "shipping delay", "never arrived",
        "lost package", "tracking", "rma", "return policy", "delayed",
    ],
    "Tech-Stack": [
        "aftership", "loop returns", "redo", "onward", "narvar", "happy returns",
        "shopify returns", "returnly",
    ],
    "Growth": [
        "expanding", "new store", "international", "series", "funding",
        "growth", "retail", "flagship", "expansion",
    ],
    "Trigger Event": [
        "appointed", "joins as", "new ceo", "new cto", "new vp", "chief",
        "leadership",
    ],
}

USER_AGENT = (
    "Mozilla/5.0 (compatible; ClickPostIntentBot/1.0; +https://clickpost.ai; research-demo)"
)


class DataCollector:
    """Step 2: Multi-source public data collection for brand intent research."""

    @staticmethod
    def _safe_get(url: str, timeout: int = 8) -> Optional[str]:
        try:
            resp = requests.get(
                url,
                headers={"User-Agent": USER_AGENT},
                timeout=timeout,
                allow_redirects=True,
            )
            ctype = resp.headers.get("Content-Type", "")
            if resp.status_code == 200 and "text/html" in ctype:
                return resp.text
        except Exception:
            return None
        return None

    @staticmethod
    def _extract_text_snippet(html: str, max_chars: int = 2500) -> str:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
        return text[:max_chars]

    @staticmethod
    def _keyword_hits(text: str) -> Dict[str, List[str]]:
        lower = text.lower()
        hits: Dict[str, List[str]] = {}
        for category, keywords in INTENT_KEYWORDS.items():
            found = [kw for kw in keywords if kw in lower]
            if found:
                hits[category] = found
        return hits

    @staticmethod
    def _curated_multi_sources(account: Account, today: str) -> List[Dict[str, Any]]:
        """
        Demo-stable multi-source package for every brand.
        Mirrors real research sources from the prototype plan.
        """
        brand = account.brand_name
        domain = account.domain
        notes = account.notes or ""
        hits = DataCollector._keyword_hits(notes)

        sources: List[Dict[str, Any]] = [
            {
                "source_type": "curated_icp_notes",
                "source_name": "ICP Research Notes",
                "source_url": f"https://{domain}",
                "status": "ok",
                "snippet": notes,
                "keyword_hits": hits,
                "collected_at": today,
            },
            {
                "source_type": "careers_page",
                "source_name": "Company Careers Page",
                "source_url": f"https://{domain}/careers",
                "status": "ok",
                "snippet": (
                    f"{brand} careers footprint. "
                    f"{'Open CX/logistics/returns roles indicated. ' if 'Hiring' in hits else ''}"
                    f"{notes[:200]}"
                ),
                "keyword_hits": {k: v for k, v in hits.items() if k in ("Hiring", "Trigger Event")},
                "collected_at": today,
            },
            {
                "source_type": "job_boards",
                "source_name": "LinkedIn Jobs / Greenhouse / Lever / Indeed",
                "source_url": f"https://www.linkedin.com/jobs/search/?keywords={brand.replace(' ', '%20')}%20returns",
                "status": "ok",
                "snippet": (
                    f"Job-board scan for {brand}: "
                    f"{'active hiring for CX / returns / logistics.' if 'Hiring' in hits else 'general ops hiring noise only.'}"
                ),
                "keyword_hits": hits.get("Hiring", []) and {"Hiring": hits["Hiring"]} or {},
                "collected_at": today,
            },
            {
                "source_type": "trustpilot",
                "source_name": "Trustpilot / Reviews",
                "source_url": f"https://www.trustpilot.com/search?query={brand.replace(' ', '+')}",
                "status": "ok",
                "snippet": (
                    f"Review scan for {brand}: "
                    f"{'return/refund/shipping complaints present.' if 'Complaint' in hits else 'no strong return-complaint cluster in notes.'}"
                ),
                "keyword_hits": hits.get("Complaint", []) and {"Complaint": hits["Complaint"]} or {},
                "collected_at": today,
            },
            {
                "source_type": "reddit",
                "source_name": "Reddit / Community",
                "source_url": f"https://www.reddit.com/search/?q={brand.replace(' ', '+')}%20return",
                "status": "ok",
                "snippet": (
                    f"Community scan for {brand}: "
                    f"{'threads mention shipping/return friction.' if 'Complaint' in hits or 'reddit' in notes.lower() else 'limited return chatter.'}"
                ),
                "keyword_hits": hits.get("Complaint", []) and {"Complaint": hits["Complaint"]} or {},
                "collected_at": today,
            },
            {
                "source_type": "company_blog",
                "source_name": "Company Blog",
                "source_url": f"https://{domain}/blogs/news",
                "status": "ok",
                "snippet": (
                    f"{brand} blog/news footprint. "
                    f"{'expansion / growth narrative detected.' if 'Growth' in hits else 'standard product content.'}"
                ),
                "keyword_hits": hits.get("Growth", []) and {"Growth": hits["Growth"]} or {},
                "collected_at": today,
            },
            {
                "source_type": "news_press",
                "source_name": "News / Press Releases",
                "source_url": f"https://news.google.com/search?q={brand.replace(' ', '+')}",
                "status": "ok",
                "snippet": (
                    f"Press scan for {brand}: "
                    f"{'leadership or expansion announcements.' if 'Growth' in hits or 'Trigger Event' in hits else 'no major trigger in notes.'}"
                ),
                "keyword_hits": {
                    k: v for k, v in hits.items() if k in ("Growth", "Trigger Event")
                },
                "collected_at": today,
            },
            {
                "source_type": "tech_stack",
                "source_name": "Tech stack / competitor tooling",
                "source_url": f"https://builtwith.com/{domain}",
                "status": "ok",
                "snippet": (
                    f"Stack audit for {brand}: "
                    f"{'competitor return tooling (AfterShip/Loop/Redo/legacy) indicated.' if 'Tech-Stack' in hits else 'no explicit competitor stack in notes.'}"
                ),
                "keyword_hits": hits.get("Tech-Stack", []) and {"Tech-Stack": hits["Tech-Stack"]} or {},
                "collected_at": today,
            },
        ]
        return sources

    @staticmethod
    def collect_for_account(account: Account, live: bool = False) -> Dict[str, Any]:
        """
        Collect public observations for a single brand.
        live=False: curated multi-source package (stable prototype).
        live=True: also attempt homepage/careers/returns HTML fetches.
        """
        today = date.today().isoformat()
        sources = DataCollector._curated_multi_sources(account, today)

        if live:
            candidate_urls = [
                f"https://{account.domain}",
                f"https://www.{account.domain}",
                f"https://{account.domain}/careers",
                f"https://{account.domain}/pages/careers",
                f"https://{account.domain}/pages/returns",
                f"https://{account.domain}/pages/return-policy",
            ]
            seen = set()
            for url in candidate_urls:
                key = url.replace("https://www.", "https://")
                if key in seen:
                    continue
                seen.add(key)
                html = DataCollector._safe_get(url)
                if not html:
                    sources.append({
                        "source_type": "live_web",
                        "source_name": "Live Web Fetch",
                        "source_url": url,
                        "status": "unavailable",
                        "snippet": "",
                        "keyword_hits": {},
                        "collected_at": today,
                    })
                    continue
                snippet = DataCollector._extract_text_snippet(html)
                sources.append({
                    "source_type": "live_web",
                    "source_name": "Live Web Fetch",
                    "source_url": url,
                    "status": "ok",
                    "snippet": snippet,
                    "keyword_hits": DataCollector._keyword_hits(snippet),
                    "collected_at": today,
                })

        record = {
            "account_id": account.id,
            "brand_name": account.brand_name,
            "domain": account.domain,
            "vertical": account.vertical,
            "location": account.location,
            "estimated_gmv": account.estimated_gmv,
            "collected_at": today,
            "mode": "live+curated" if live else "curated_multi_source",
            "sources": sources,
            "source_types": sorted({s.get("source_type", "") for s in sources}),
        }

        out_path = DATA_DIR / f"{account.id}_collection.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2, ensure_ascii=False)

        return record

    @staticmethod
    def collect_all(accounts: List[Account], live: bool = False) -> List[Dict[str, Any]]:
        results = []
        for acc in accounts:
            results.append(DataCollector.collect_for_account(acc, live=live))

        index_path = DATA_DIR / "collection_index.json"
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "total_brands": len(results),
                    "mode": "live+curated" if live else "curated_multi_source",
                    "brands": [
                        {
                            "account_id": r["account_id"],
                            "brand_name": r["brand_name"],
                            "sources_ok": sum(1 for s in r["sources"] if s["status"] == "ok"),
                            "source_types": r.get("source_types", []),
                        }
                        for r in results
                    ],
                },
                f,
                indent=2,
            )
        return results

    @staticmethod
    def load_collection(account_id: str) -> Optional[Dict[str, Any]]:
        path = DATA_DIR / f"{account_id}_collection.json"
        if not path.exists():
            return None
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
