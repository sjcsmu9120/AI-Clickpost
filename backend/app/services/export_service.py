"""
Final Reporting & Export (assignment deliverables)

1. Signals Report   — Company → Signals Found → Source
2. Intent Scores    — Company → Score → Reason
3. Ranked List      — Highest Intent → Lowest Intent
4. Top 5 Outreach   — LinkedIn + Follow-up Email per company
5. Memo             — strategy / method / limitations (markdown)

Plus master CSV and final_report.md for submission.
"""
from __future__ import annotations

import csv
import io
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.data.sample_accounts import SAMPLE_ACCOUNTS
from app.models.schemas import OutboundSequence
from app.services.intent_scorer import IntentScorer
from app.services.outbound_gen import OutboundGenerator
from app.services.signal_capturer import SignalCapturer

EXPORT_DIR = Path(__file__).resolve().parent.parent / "data" / "exports"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

MEMO_PATH = Path(__file__).resolve().parent.parent.parent / "memo" / "CLICKPOST_INTENT_MEMO.md"


class ExportService:
    """Ranking + all final assignment deliverables."""

    @staticmethod
    def _force_heuristic_for_bulk():
        import os
        from app.config import settings
        prev = settings.AI_PROVIDER
        settings.AI_PROVIDER = "heuristic"
        os.environ["AI_PROVIDER"] = "heuristic"
        return prev

    @staticmethod
    def _restore_provider(prev: str):
        import os
        from app.config import settings
        settings.AI_PROVIDER = prev
        os.environ["AI_PROVIDER"] = prev

    @staticmethod
    def build_full_results(include_outbound: bool = True) -> List[Dict[str, Any]]:
        prev_provider = ExportService._force_heuristic_for_bulk()
        try:
            return ExportService._build_rows(include_outbound)
        finally:
            ExportService._restore_provider(prev_provider)

    @staticmethod
    def _build_rows(include_outbound: bool = True) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []

        for account in SAMPLE_ACCOUNTS:
            signals = SignalCapturer.get_signals_for_account(account)
            score = IntentScorer.score_account(account, signals, use_llm=False)
            outbound: Optional[OutboundSequence] = None
            if include_outbound:
                outbound = OutboundGenerator.generate_sequence(account, signals, score)

            signal_titles = " | ".join(
                f"[{s.category}] {s.title}" for s in signals
            ) if signals else "No signals"

            checklist = SignalCapturer.signal_checklist(signals)
            checklist_str = " | ".join(
                f"{'✔' if v else '✖'} {k}" for k, v in checklist.items()
            )
            score_reasons = (
                " | ".join(score.score_reasons)
                if score.score_reasons
                else score.explainable_rationale
            )
            sources_str = " | ".join(score.sources) if score.sources else "No sources"
            missing_str = " | ".join(score.missing_data) if score.missing_data else ""

            # Flat signal rows for Signals Report (Company → Signal → Source)
            signal_rows = [
                {
                    "company": account.brand_name,
                    "signal_category": s.category,
                    "signal_found": s.title,
                    "description": s.description,
                    "source": s.source_name,
                    "source_url": s.source_url,
                    "confidence": s.confidence_score,
                    "detected_at": s.detected_at,
                }
                for s in signals
            ]
            # If no signals, still export explicit missing-data row
            if not signal_rows:
                signal_rows = [{
                    "company": account.brand_name,
                    "signal_category": "—",
                    "signal_found": "No public signals extracted",
                    "description": missing_str or "No reviews found; No hiring data available",
                    "source": "—",
                    "source_url": "",
                    "confidence": 0,
                    "detected_at": "",
                }]

            rows.append({
                "rank": 0,
                "account_id": account.id,
                "brand_name": account.brand_name,
                "domain": account.domain,
                "vertical": account.vertical,
                "estimated_gmv": account.estimated_gmv,
                "location": account.location,
                "icp_fit": account.icp_fit,
                "signals": signal_titles,
                "signal_rows": signal_rows,
                "signal_checklist": checklist_str,
                "signal_count": len(signals),
                "intent_score": score.overall_intent_score,
                "intent_tier": score.intent_tier,
                "confidence_pct": score.confidence_pct,
                "score_reasons": score_reasons,
                "ai_summary": score.ai_summary,
                "missing_data": missing_str,
                "sources": sources_str,
                "buying_triggers": " | ".join(score.buying_triggers),
                "explainable_rationale": score.explainable_rationale,
                "sales_leader_defense": score.sales_leader_defense,
                "target_role": outbound.target_role if outbound else "",
                "primary_signal": outbound.primary_signal_referenced if outbound else "",
                "linkedin_message": outbound.linkedin_message if outbound else "",
                "email_subject": outbound.follow_up_email.get("subject", "") if outbound else "",
                "email_body": outbound.follow_up_email.get("body", "") if outbound else "",
                "value_proposition": outbound.value_proposition if outbound else "",
            })

        rows.sort(key=lambda r: r["intent_score"], reverse=True)
        for i, row in enumerate(rows, start=1):
            row["rank"] = i

        return rows

    @staticmethod
    def get_ranking(top_n: Optional[int] = None) -> List[Dict[str, Any]]:
        rows = ExportService.build_full_results(include_outbound=False)
        slim = [
            {
                "rank": r["rank"],
                "account_id": r["account_id"],
                "brand_name": r["brand_name"],
                "domain": r["domain"],
                "vertical": r["vertical"],
                "estimated_gmv": r["estimated_gmv"],
                "intent_score": r["intent_score"],
                "intent_tier": r["intent_tier"],
                "confidence_pct": r.get("confidence_pct", 0),
                "signal_count": r["signal_count"],
                "buying_triggers": r["buying_triggers"],
                "score_reasons": r["score_reasons"],
                "ai_summary": r.get("ai_summary", ""),
                "sources": r.get("sources", ""),
            }
            for r in rows
        ]
        if top_n is not None and top_n > 0:
            return slim[:top_n]
        return slim

    @staticmethod
    def _write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore", quoting=csv.QUOTE_ALL)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)

    @staticmethod
    def to_csv_string(rows: List[Dict[str, Any]]) -> str:
        if not rows:
            return ""
        fieldnames = [
            "rank", "brand_name", "domain", "vertical", "estimated_gmv", "location",
            "intent_score", "confidence_pct", "intent_tier", "score_reasons",
            "ai_summary", "sources", "missing_data", "signal_count",
            "signal_checklist", "signals", "buying_triggers", "target_role",
            "primary_signal", "linkedin_message", "email_subject", "email_body",
            "value_proposition", "explainable_rationale", "sales_leader_defense",
        ]
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore", quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
        return buf.getvalue()

    @staticmethod
    def generate_all_deliverables(include_outbound: bool = True) -> Dict[str, Any]:
        """
        Produce the 5 required assignment outputs + master CSV + final report.
        Files land in app/data/exports/
        """
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        rows = ExportService.build_full_results(include_outbound=include_outbound)
        top5 = rows[:5]
        paths: Dict[str, str] = {}

        # ── 1. Signals Report: Company → Signal → Source ──────────────────
        signal_flat: List[Dict[str, Any]] = []
        for r in rows:
            for srow in r.get("signal_rows") or []:
                signal_flat.append(srow)
        if not signal_flat:
            signal_flat = [{"company": "", "signal_category": "", "signal_found": "", "source": ""}]

        sig_csv = EXPORT_DIR / f"1_signals_report_{stamp}.csv"
        ExportService._write_csv(
            sig_csv,
            ["company", "signal_category", "signal_found", "description", "source", "source_url", "confidence", "detected_at"],
            signal_flat,
        )
        paths["signals_report_csv"] = str(sig_csv)

        sig_md = EXPORT_DIR / f"1_signals_report_{stamp}.md"
        with open(sig_md, "w", encoding="utf-8") as f:
            f.write("# 1. Signals Report\n\n")
            f.write("| Company | Signal Found | Category | Source |\n")
            f.write("|---|---|---|---|\n")
            for s in signal_flat:
                title = str(s.get("signal_found", "")).replace("|", "/")
                src = str(s.get("source", "")).replace("|", "/")
                f.write(
                    f"| {s.get('company','')} | {title} | {s.get('signal_category','')} | {src} |\n"
                )
        paths["signals_report_md"] = str(sig_md)

        # ── 2. Intent Scores: Company → Score → Reason ────────────────────
        score_rows = [
            {
                "company": r["brand_name"],
                "score": r["intent_score"],
                "confidence_pct": r.get("confidence_pct", 0),
                "tier": r["intent_tier"],
                "reason": r["score_reasons"],
                "ai_summary": r.get("ai_summary", ""),
                "sources": r.get("sources", ""),
                "missing_data": r.get("missing_data", ""),
                "signal_count": r["signal_count"],
            }
            for r in rows
        ]
        score_csv = EXPORT_DIR / f"2_intent_scores_{stamp}.csv"
        ExportService._write_csv(
            score_csv,
            ["company", "score", "confidence_pct", "tier", "reason", "ai_summary", "sources", "missing_data", "signal_count"],
            score_rows,
        )
        paths["intent_scores_csv"] = str(score_csv)

        score_md = EXPORT_DIR / f"2_intent_scores_{stamp}.md"
        with open(score_md, "w", encoding="utf-8") as f:
            f.write("# 2. Intent Scores\n\n")
            f.write("Points: Hiring +30 · Complaints +20 · Competitor +30 · Growth +10 · Leadership +10\n\n")
            f.write("| Company | Score | Confidence | Reason |\n")
            f.write("|---|---:|---:|---|\n")
            for r in score_rows:
                reason = str(r["reason"]).replace("|", "/")
                f.write(f"| {r['company']} | {r['score']} | {r['confidence_pct']}% | {reason} |\n")
            f.write("\n## AI Summaries\n\n")
            for r in score_rows[:10]:
                f.write(f"**{r['company']}:** {r['ai_summary']}\n\n")
        paths["intent_scores_md"] = str(score_md)

        # ── 3. Ranked List: Highest → Lowest ──────────────────────────────
        rank_rows = [
            {
                "rank": r["rank"],
                "company": r["brand_name"],
                "score": r["intent_score"],
                "tier": r["intent_tier"],
                "domain": r["domain"],
                "vertical": r["vertical"],
            }
            for r in rows
        ]
        rank_csv = EXPORT_DIR / f"3_ranked_list_{stamp}.csv"
        ExportService._write_csv(
            rank_csv,
            ["rank", "company", "score", "tier", "domain", "vertical"],
            rank_rows,
        )
        paths["ranked_list_csv"] = str(rank_csv)

        rank_md = EXPORT_DIR / f"3_ranked_list_{stamp}.md"
        with open(rank_md, "w", encoding="utf-8") as f:
            f.write("# 3. Ranked List (Highest Intent → Lowest Intent)\n\n")
            f.write("| Rank | Company | Score | Tier |\n")
            f.write("|---:|---|---:|---|\n")
            for r in rank_rows:
                f.write(f"| {r['rank']} | {r['company']} | {r['score']} | {r['tier']} |\n")
        paths["ranked_list_md"] = str(rank_md)

        # ── 4. Top 5 Outreach ─────────────────────────────────────────────
        outreach = []
        for r in top5:
            outreach.append({
                "rank": r["rank"],
                "company": r["brand_name"],
                "score": r["intent_score"],
                "confidence_pct": r.get("confidence_pct", 0),
                "tier": r["intent_tier"],
                "score_reasons": r["score_reasons"],
                "ai_summary": r.get("ai_summary", ""),
                "sources": r.get("sources", ""),
                "primary_signal": r["primary_signal"],
                "target_role": r["target_role"],
                "linkedin_message": r["linkedin_message"],
                "email_subject": r["email_subject"],
                "email_body": r["email_body"],
            })

        top5_json = EXPORT_DIR / f"4_top5_outreach_{stamp}.json"
        with open(top5_json, "w", encoding="utf-8") as f:
            json.dump(
                {"generated_at": datetime.now().isoformat(), "top_5": outreach},
                f,
                indent=2,
                ensure_ascii=False,
            )
        paths["top5_outreach_json"] = str(top5_json)

        top5_md = EXPORT_DIR / f"4_top5_outreach_{stamp}.md"
        with open(top5_md, "w", encoding="utf-8") as f:
            f.write("# 4. Top 5 Outreach\n\n")
            f.write("For each company: LinkedIn Message + Follow-up Email (signal-grounded).\n\n")
            for o in outreach:
                f.write(f"## #{o['rank']} {o['company']} — Score {o['score']} · Confidence {o.get('confidence_pct', 0)}% ({o['tier']})\n\n")
                f.write(f"**Reason:** {o['score_reasons']}\n\n")
                f.write(f"**AI Summary:** {o.get('ai_summary', '')}\n\n")
                f.write(f"**Sources:** {o.get('sources', '')}\n\n")
                f.write(f"**Target role:** {o['target_role']}\n\n")
                f.write(f"**Primary signal:** {o['primary_signal']}\n\n")
                f.write("### LinkedIn Message\n\n")
                f.write(f"{o['linkedin_message']}\n\n")
                f.write("### Follow-up Email\n\n")
                f.write(f"**Subject:** {o['email_subject']}\n\n")
                f.write(f"{o['email_body']}\n\n")
                f.write("---\n\n")
        paths["top5_outreach_md"] = str(top5_md)

        # ── 5. Memo (copy snapshot into exports) ──────────────────────────
        memo_export = EXPORT_DIR / f"5_strategy_memo_{stamp}.md"
        if MEMO_PATH.exists():
            memo_export.write_text(MEMO_PATH.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            memo_export.write_text("# Memo not found.\n", encoding="utf-8")
        paths["memo_md"] = str(memo_export)

        # ── Master CSV (all columns) ──────────────────────────────────────
        master_name = f"clickpost_intent_export_{stamp}.csv"
        master_path = EXPORT_DIR / master_name
        csv_text = ExportService.to_csv_string(rows)
        master_path.write_text(csv_text, encoding="utf-8-sig")
        paths["master_csv"] = str(master_path)

        # ── Final combined report ─────────────────────────────────────────
        final_md = EXPORT_DIR / f"FINAL_REPORT_{stamp}.md"
        with open(final_md, "w", encoding="utf-8") as f:
            f.write("# ClickPost Intent Capture — Final Report\n\n")
            f.write(f"**Generated:** {datetime.now().isoformat()}\n\n")
            f.write("## Project Workflow\n\n")
            f.write(
                "```\n"
                "25 Brand Names\n"
                "    → Public Sources se Data Collect\n"
                "    → Useful Buying Signals Extract\n"
                "    → Rule-based Intent Score Calculate\n"
                "    → Companies Rank\n"
                "    → Top 5 Select\n"
                "    → LLM (Gemini/Grok/GPT) → LinkedIn + Email\n"
                "    → Final Report + Memo + README\n"
                "```\n\n"
            )
            f.write("## Deliverables\n\n")
            f.write("1. **Signals Report** — Company → Signals Found → Source\n")
            f.write("2. **Intent Scores** — Company → Score → Reason\n")
            f.write("3. **Ranked List** — Highest → Lowest Intent\n")
            f.write("4. **Top 5 Outreach** — LinkedIn + Follow-up Email\n")
            f.write("5. **Memo** — method, scoring, limitations, next steps\n\n")
            f.write("### Files in this export batch\n\n")
            for k, v in paths.items():
                f.write(f"- `{k}`: `{Path(v).name}`\n")
            f.write("\n## Top 5 Snapshot\n\n")
            f.write("| Rank | Company | Score | Tier |\n|---:|---|---:|---|\n")
            for o in outreach:
                f.write(f"| {o['rank']} | {o['company']} | {o['score']} | {o['tier']} |\n")
            f.write("\n## Full Ranking\n\n")
            f.write("| Rank | Company | Score |\n|---:|---|---:|\n")
            for r in rank_rows:
                f.write(f"| {r['rank']} | {r['company']} | {r['score']} |\n")
        paths["final_report_md"] = str(final_md)

        # Keep legacy top5_report_*.json name used by older callers
        legacy_top5 = EXPORT_DIR / f"top5_report_{stamp}.json"
        with open(legacy_top5, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "generated_at": datetime.now().isoformat(),
                    "total_brands": len(rows),
                    "top_5": outreach,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        paths["top5_report_json"] = str(legacy_top5)

        return {
            "stamp": stamp,
            "paths": paths,
            "csv_path": str(master_path),
            "csv_filename": master_name,
            "report_path": str(legacy_top5),
            "final_report_path": str(final_md),
            "total_rows": len(rows),
            "top_5": [
                {
                    "rank": o["rank"],
                    "brand_name": o["company"],
                    "intent_score": o["score"],
                    "intent_tier": o["tier"],
                }
                for o in outreach
            ],
            "csv_content": csv_text,
            "deliverables": {
                "1_signals_report": paths["signals_report_csv"],
                "2_intent_scores": paths["intent_scores_csv"],
                "3_ranked_list": paths["ranked_list_csv"],
                "4_top5_outreach": paths["top5_outreach_md"],
                "5_memo": paths["memo_md"],
                "final_report": paths["final_report_md"],
                "master_csv": paths["master_csv"],
            },
        }

    @staticmethod
    def export_csv(include_outbound: bool = True, filename: Optional[str] = None) -> Dict[str, Any]:
        """
        Full deliverable pack (preferred) + master CSV.
        `filename` is kept for API compatibility (applies to master CSV only).
        """
        result = ExportService.generate_all_deliverables(include_outbound=include_outbound)

        # Optional custom master filename
        if filename:
            custom = EXPORT_DIR / filename
            custom.write_text(result["csv_content"], encoding="utf-8-sig")
            result["csv_path"] = str(custom)
            result["csv_filename"] = filename
            result["paths"]["master_csv"] = str(custom)

        return result
