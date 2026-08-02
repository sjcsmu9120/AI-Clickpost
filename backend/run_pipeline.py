"""
ClickPost AI — Full End-to-End Pipeline → Final Deliverables

Workflow:
  25 Brand Names
      → Public Sources se Data Collect
      → Useful Buying Signals Extract
      → Rule-based Intent Score Calculate
      → Companies Rank
      → Top 5 Select
      → LLM → LinkedIn + Email
      → Final Report + Memo + README pack

Outputs (app/data/exports/):
  1_signals_report_*.csv/.md
  2_intent_scores_*.csv/.md
  3_ranked_list_*.csv/.md
  4_top5_outreach_*.json/.md
  5_strategy_memo_*.md
  FINAL_REPORT_*.md
  clickpost_intent_export_*.csv

Usage:
  cd backend
  python run_pipeline.py
  python run_pipeline.py --top 5
  python run_pipeline.py --no-outbound
  python run_pipeline.py --live-collect
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.data.sample_accounts import SAMPLE_ACCOUNTS, load_brands_from_csv
from app.services.data_collector import DataCollector
from app.services.export_service import ExportService
from app.services.intent_scorer import IntentScorer
from app.services.outbound_gen import OutboundGenerator
from app.services.signal_capturer import SignalCapturer


def main():
    parser = argparse.ArgumentParser(description="ClickPost Intent AI — Full Pipeline + Deliverables")
    parser.add_argument("--live-collect", action="store_true")
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--no-outbound", action="store_true")
    args = parser.parse_args()

    print("=" * 68)
    print(" ClickPost AI Intent Pipeline  |  Final Deliverables Pack")
    print("=" * 68)

    brands = load_brands_from_csv() or SAMPLE_ACCOUNTS
    print(f"\n[1] Brand List: {len(brands)} brands")
    print("    " + ", ".join(b.brand_name for b in brands[:5]) + f", ... {brands[-1].brand_name}")

    print(f"\n[2] Public Data Collect ({'live+curated' if args.live_collect else 'curated multi-source'})")
    collections = DataCollector.collect_all(brands, live=args.live_collect)
    ok = sum(sum(1 for s in c["sources"] if s["status"] == "ok") for c in collections)
    print(f"    → {ok} source observations · saved in app/data/collected/")

    print("\n[3] Signal Extraction")
    for acc in brands:
        sigs = SignalCapturer.get_signals_for_account(acc)
        check = SignalCapturer.signal_checklist(sigs)
        flags = "".join("✔" if v else "·" for v in check.values())
        print(f"    {acc.brand_name:<22} n={len(sigs)} [{flags}]")

    print("\n[4] Rule-based Intent Score (H+30 C+20 T+30 G+10 Tr+10)")
    scored = []
    for acc in brands:
        sigs = SignalCapturer.get_signals_for_account(acc)
        score = IntentScorer.score_account(acc, sigs, use_llm=False)
        scored.append((acc, sigs, score))
        reason = (score.score_reasons[0] if score.score_reasons else "—")[:48]
        print(f"    {acc.brand_name:<22} {score.overall_intent_score:<6} {reason}")

    scored.sort(key=lambda x: x[2].overall_intent_score, reverse=True)
    print("\n[5] Ranked List (highest → lowest)")
    for i, (acc, _, score) in enumerate(scored, 1):
        print(f"    #{i:<3} {acc.brand_name:<22} {score.overall_intent_score}")

    top_n = scored[: max(1, args.top)]
    print(f"\n[6] Top {len(top_n)}")
    for i, (acc, _, score) in enumerate(top_n, 1):
        print(f"    {i}. {acc.brand_name} ({score.overall_intent_score})")

    if not args.no_outbound:
        print("\n[7] LLM Outreach (LinkedIn + Email) — sample for top 3")
        for acc, sigs, score in top_n[:3]:
            seq = OutboundGenerator.generate_sequence(acc, sigs, score)
            print(f"    ▶ {acc.brand_name}")
            print(f"      LI: {seq.linkedin_message[:120]}...")
            print(f"      Email: {seq.follow_up_email.get('subject')}")
    else:
        print("\n[7] LLM Outreach skipped (--no-outbound); heuristic templates still used in export if enabled")

    print("\n[8] Final Deliverables pack")
    result = ExportService.generate_all_deliverables(include_outbound=not args.no_outbound)
    print("    Generated files:")
    for key, path in result.get("deliverables", {}).items():
        print(f"      • {key}: {path}")

    print("\n" + "=" * 68)
    print(" DONE — outputs ready for submission")
    print(f" Folder: backend/app/data/exports/")
    print("=" * 68 + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
