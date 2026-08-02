import os
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response
from typing import List, Optional, Dict, Any
from app.models.schemas import (
    Account, SignalItem, IntentScore, OutboundSequence,
    AccountDetailResponse, SystemOverviewStats
)
from app.data.sample_accounts import SAMPLE_ACCOUNTS
from app.services.signal_capturer import SignalCapturer
from app.services.intent_scorer import IntentScorer
from app.services.outbound_gen import OutboundGenerator
from app.services.llm_service import LLMService
from app.services.data_collector import DataCollector
from app.services.export_service import ExportService
from app.config import settings

router = APIRouter(prefix="/api/v1", tags=["Intent Engine APIs"])

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ClickPost Intent & Outbound Engine",
        "version": "1.0.0"
    }

@router.get("/stats", response_model=SystemOverviewStats)
def get_system_stats():
    """
    Fast dashboard stats — pure Python scoring only (no LLM per brand).
    LLM is reserved for LinkedIn/email generation on demand.
    """
    accounts = SAMPLE_ACCOUNTS
    total_signals = 0
    high_count = 0
    mod_count = 0
    low_count = 0

    for acc in accounts:
        sigs = SignalCapturer.get_signals_for_account(acc)
        total_signals += len(sigs)
        # use_llm=False: intent numbers are Python-only; never block UI on provider latency
        score = IntentScorer.score_account(acc, sigs, use_llm=False)
        if score.intent_tier == "High Intent":
            high_count += 1
        elif score.intent_tier == "Moderate Intent":
            mod_count += 1
        else:
            low_count += 1

    ai_info = LLMService.get_active_provider_info()

    return SystemOverviewStats(
        total_accounts=len(accounts),
        high_intent_count=high_count,
        moderate_intent_count=mod_count,
        low_intent_count=low_count,
        total_signals_captured=total_signals,
        active_ai_provider=ai_info["active_provider"].upper(),
        has_api_key=ai_info["has_api_key"]
    )

@router.get("/accounts", response_model=List[Account])
def list_accounts(
    query: Optional[str] = Query(None, description="Search brand name or vertical"),
    icp_only: Optional[bool] = Query(False, description="Filter ICP fit only")
):
    results = SAMPLE_ACCOUNTS
    if icp_only:
        results = [a for a in results if a.icp_fit]
    if query:
        q = query.lower()
        results = [a for a in results if q in a.brand_name.lower() or q in a.vertical.lower()]
    return results

@router.get("/accounts/{account_id}", response_model=AccountDetailResponse)
def get_account_detail(
    account_id: str,
    use_llm: bool = Query(False, description="Optional LLM rationale polish (slow)"),
    generate_outbound: bool = Query(True, description="Generate LinkedIn + email sequence"),
):
    """
    Account drill-down. Score is always Python.
    Outbound copy may call Gemini/Grok/OpenAI when keys are configured.
    """
    account = next((a for a in SAMPLE_ACCOUNTS if a.id == account_id), None)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    signals = SignalCapturer.get_signals_for_account(account)
    score = IntentScorer.score_account(account, signals, use_llm=use_llm)
    outbound = None
    if generate_outbound:
        outbound = OutboundGenerator.generate_sequence(account, signals, score)

    return AccountDetailResponse(
        account=account,
        signals=signals,
        score=score,
        outbound_sequence=outbound
    )

@router.get("/scores", response_model=List[IntentScore])
def list_intent_scores(tier: Optional[str] = None):
    """
    Intent matrix for dashboard — pure Python scoring for all brands.
    No LLM calls here (that was freezing the UI when provider latency spiked).
    """
    scores = []
    for acc in SAMPLE_ACCOUNTS:
        sigs = SignalCapturer.get_signals_for_account(acc)
        score = IntentScorer.score_account(acc, sigs, use_llm=False)
        if not tier or score.intent_tier.lower() == tier.lower():
            scores.append(score)

    scores.sort(key=lambda s: s.overall_intent_score, reverse=True)
    return scores

@router.post("/signals/capture/{account_id}", response_model=List[SignalItem])
def trigger_signal_capture(account_id: str, keyword: Optional[str] = Query(None)):
    account = next((a for a in SAMPLE_ACCOUNTS if a.id == account_id), None)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    new_sig = SignalCapturer.capture_live_signal(account, keyword)
    existing = SignalCapturer.get_signals_for_account(account)
    return [new_sig] + existing

@router.post("/activate/{account_id}", response_model=OutboundSequence)
def generate_activation(account_id: str):
    """
    LLM best-fit task: personalized LinkedIn + follow-up email from captured signals.
    Falls back to signal-grounded templates if no API key / provider error.
    """
    account = next((a for a in SAMPLE_ACCOUNTS if a.id == account_id), None)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    signals = SignalCapturer.get_signals_for_account(account)
    score = IntentScorer.score_account(account, signals, use_llm=False)
    sequence = OutboundGenerator.generate_sequence(account, signals, score)
    return sequence

@router.get("/memo")
def get_strategy_memo():
    memo_path = os.path.join(os.path.dirname(__file__), "..", "..", "memo", "CLICKPOST_INTENT_MEMO.md")
    if os.path.exists(memo_path):
        with open(memo_path, "r", encoding="utf-8") as f:
            content = f.read()
        return {"filename": "CLICKPOST_INTENT_MEMO.md", "content": content}
    return {"filename": "CLICKPOST_INTENT_MEMO.md", "content": "# Memo not found."}

@router.get("/architecture")
def get_ai_architecture():
    """
    Where AI is used vs pure Python — for UI/docs and interviewer clarity.
    """
    ai_info = LLMService.get_active_provider_info()
    return {
        "philosophy": (
            "AI is not used everywhere. Python handles data/scoring; "
            "LLM is reserved for language tasks that need natural writing."
        ),
        "python_tasks": [
            {"task": "Brand list read", "module": "brands.csv / sample_accounts"},
            {"task": "Website scrape / public data collect", "module": "data_collector.py"},
            {"task": "Reviews / news / careers collect", "module": "data_collector.py"},
            {"task": "Data clean & normalize", "module": "data_collector / signals_db"},
            {"task": "Signal store & extract", "module": "signal_capturer.py + signals_db.py"},
            {"task": "Intent score calculate (weighted rules)", "module": "intent_scorer.py"},
            {"task": "Rank companies", "module": "export_service / ranking API"},
            {"task": "CSV / report export", "module": "export_service.py"},
        ],
        "llm_tasks": [
            {"task": "Personalized LinkedIn message", "module": "outbound_gen.py", "required": True},
            {"task": "Personalized follow-up email", "module": "outbound_gen.py", "required": True},
            {"task": "Signal summary in natural language", "module": "intent_scorer use_llm", "required": False},
            {"task": "Human-readable score explanation", "module": "intent_scorer use_llm", "required": False},
        ],
        "phases": [
            "1. Project setup (folder structure, deps)",
            "2. Brand dataset (brands.csv)",
            "3. Public data scraper (jobs, reviews, news)",
            "4. Signal extraction engine",
            "5. Intent scoring engine (Python)",
            "6. Gemini/Grok/OpenAI for outreach generation",
            "7. Final report (CSV + README + memo)",
        ],
        "active_ai": ai_info,
    }


# ── Module 3: Data Collection ──────────────────────────────────────────────
@router.post("/collect")
def collect_all_data(live: bool = Query(False, description="Attempt live public web fetches")):
    """Run public data collection for all brands (Module 3)."""
    results = DataCollector.collect_all(SAMPLE_ACCOUNTS, live=live)
    return {
        "message": "Data collection completed.",
        "mode": "live" if live else "curated",
        "brands_collected": len(results),
        "sources_ok": sum(
            sum(1 for s in r["sources"] if s["status"] == "ok") for r in results
        ),
    }


@router.post("/collect/{account_id}")
def collect_account_data(
    account_id: str,
    live: bool = Query(False, description="Attempt live public web fetches"),
):
    account = next((a for a in SAMPLE_ACCOUNTS if a.id == account_id), None)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    record = DataCollector.collect_for_account(account, live=live)
    return record


# ── Module 6: Ranking ──────────────────────────────────────────────────────
@router.get("/ranking")
def get_company_ranking(
    top_n: Optional[int] = Query(None, description="Return only top N brands (e.g. 5)"),
):
    """Rank all companies by intent score descending (Module 6)."""
    full = ExportService.get_ranking(top_n=None)
    ranking = full[:top_n] if top_n and top_n > 0 else full
    return {
        "total": len(full),
        "returned": len(ranking),
        "ranking": ranking,
    }


# ── Module 8: Export CSV / Report / All Deliverables ───────────────────────
@router.get("/export/csv")
def export_results_csv(
    include_outbound: bool = Query(True, description="Include LinkedIn + Email columns"),
):
    """
    Master CSV download + full deliverable pack written to disk.
    Also generates: Signals Report, Intent Scores, Ranked List, Top-5 Outreach, Memo.
    """
    result = ExportService.export_csv(include_outbound=include_outbound)
    return Response(
        content=result["csv_content"],
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{result["csv_filename"]}"'
        },
    )


@router.post("/export")
def export_results_json(
    include_outbound: bool = Query(True, description="Include LinkedIn + Email columns"),
):
    """Generate all 5 assignment deliverables + master CSV; return metadata."""
    result = ExportService.export_csv(include_outbound=include_outbound)
    return {
        "message": "All deliverables generated successfully.",
        "csv_filename": result["csv_filename"],
        "csv_path": result["csv_path"],
        "report_path": result["report_path"],
        "final_report_path": result.get("final_report_path"),
        "total_rows": result["total_rows"],
        "top_5": result["top_5"],
        "deliverables": result.get("deliverables", {}),
        "download_url": "/api/v1/export/csv",
    }


@router.get("/export/deliverables")
def list_or_generate_deliverables(
    regenerate: bool = Query(True, description="Regenerate pack before listing"),
    include_outbound: bool = Query(True),
):
    """
    Assignment pack:
      1 Signals Report | 2 Intent Scores | 3 Ranked List | 4 Top5 Outreach | 5 Memo
    """
    if regenerate:
        result = ExportService.generate_all_deliverables(include_outbound=include_outbound)
        return {
            "message": "Deliverable pack ready.",
            "stamp": result["stamp"],
            "deliverables": result["deliverables"],
            "paths": result["paths"],
            "top_5": result["top_5"],
            "total_rows": result["total_rows"],
        }

    export_dir = os.path.join(os.path.dirname(__file__), "..", "data", "exports")
    files = []
    if os.path.isdir(export_dir):
        files = sorted(os.listdir(export_dir), reverse=True)[:40]
    return {"message": "Existing export files.", "files": files}


# ── Full Pipeline (Modules 2–8) ────────────────────────────────────────────
@router.post("/pipeline/run")
def run_full_pipeline(
    live_collect: bool = Query(False),
    include_outbound: bool = Query(True),
    top_n: int = Query(5, ge=1, le=25),
):
    """
    Complete workflow:
      Brands → Collect → Signals → Score → Rank → Top5 → LLM Outreach → Deliverables
    """
    collections = DataCollector.collect_all(SAMPLE_ACCOUNTS, live=live_collect)
    export_result = ExportService.generate_all_deliverables(include_outbound=include_outbound)
    ranking = ExportService.get_ranking(top_n=top_n)

    return {
        "message": "Full pipeline completed — all deliverables written.",
        "modules": {
            "brand_dataset": len(SAMPLE_ACCOUNTS),
            "data_collection": {
                "mode": "live" if live_collect else "curated",
                "brands": len(collections),
            },
            "signal_extraction": "ok",
            "intent_scoring": "ok",
            "ranking": ranking,
            "outbound": "generated" if include_outbound else "skipped",
            "export": {
                "csv_filename": export_result["csv_filename"],
                "total_rows": export_result["total_rows"],
                "download_url": "/api/v1/export/csv",
                "deliverables": export_result.get("deliverables", {}),
                "final_report": export_result.get("final_report_path"),
            },
        },
        "top_5": export_result["top_5"],
        "deliverables": export_result.get("deliverables", {}),
    }
