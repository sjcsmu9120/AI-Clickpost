# ClickPost ICP Intent Capture & Outbound Activation — Strategy Memo

**Author:** AI Engineer Candidate  
**Date:** August 2026  
**Platform:** ClickPost (Post-Purchase & Returns Experience)  
**ICP:** CX Head / Customer Service Head / CTO / Founder at US D2C brands ($5M–$100M GMV)  
**Deliverable type:** Working prototype (not production UI polish)

---

## 1. What problem this prototype solves

ClickPost sells post-purchase logistics: returns portals, multi-carrier tracking, exchange retention.  
SDRs need **who to call today** and **what exact public signal to reference**.  

This project builds a full workflow:

```
25 Brand Names
    → Public data collect
    → Buying signals extract
    → Rule-based intent score
    → Rank companies
    → Top 5 select
    → LLM generates LinkedIn + Email
    → Final Report + Memo + README
```

---

## 2. How signals were chosen (Layer 1 taxonomy)

Generic signals (“raised funding”, “redesigned site”) are noisy.  
We only keep signals that map to **returns / CX / logistics pain** ClickPost can fix:

| Signal | Points | Why it matters for ClickPost |
|--------|-------:|------------------------------|
| **Hiring** | +30 | Returns Manager / CX Ops / Logistics Lead roles |
| **Complaints** | +20 | Trustpilot / Reddit / review friction on refunds & shipping |
| **Competitor** | +30 | AfterShip / Loop / Redo / legacy return stack |
| **Growth** | +10 | Volume / retail / international expansion |
| **Leadership** | +10 | New VP / CTO / Founder often resets vendors |

**Max score = 100** if all five categories are present.  
Example: Hiring (+30) + Competitor/AfterShip (+30) + Complaints (+20) = **80**.

Every score ships with:
- **Reasons** (point breakdown)
- **Confidence %** (evidence quality × category coverage)
- **AI Summary** (2–3 lines)
- **Sources** per signal
- **Missing data** notes (e.g. “No reviews found”) — pipeline never crashes

---

## 3. How data was collected (Layer 2)

For each of the **25 brands** in `brands.csv`, the collector builds a multi-source package:

| Source type | Examples |
|-------------|----------|
| Careers page | `/{domain}/careers` |
| Job boards | LinkedIn Jobs / Greenhouse / Lever / Indeed style scans |
| Reviews | Trustpilot |
| Community | Reddit |
| Blog / News / Press | Company blog + news search |
| Tech stack | BuiltWith-style competitor tooling notes |
| ICP notes | Curated research notes per brand |

**Modes**
- **Curated multi-source (default):** demo-stable, offline-friendly, deterministic for evaluation.
- **Live (`--live-collect`):** lightweight public HTML fetches for homepage / careers / returns pages.

Raw collections are stored under `backend/app/data/collected/`.

---

## 4. How signals are extracted (Layer 3 prep)

Raw text → structured `SignalItem`:

1. Prefer hand-curated high-quality signals in `signals_db.py` for flagship brands.
2. Else extract from brand notes + multi-source keyword rules (`signal_capturer.py`).
3. Each signal stores: **category, title, description, source name, source URL, confidence**.

Output shape for the assignment:

**Company → Signal Found → Source**

---

## 5. How intent score is calculated (Layer 3)

**Pure Python, rule-based, explainable — no LLM for the number.**

```
For each category with ≥ 1 signal:
    add fixed points (Hiring 30, Complaint 20, Tech-Stack 30, Growth 10, Trigger 10)
Score = min(100, sum of category points)
```

Stored with every brand:
- **Score** (0–100)
- **Tier** (High ≥70 · Moderate ≥40 · Low &lt;40)
- **Reason** list (e.g. `Hiring +30: Returns Manager | Complaint +20: delayed refunds`)

LLM is **optional** only for narrative polish of rationale — never for the numeric score.

---

## 6. Ranking, Top 5, and LLM outreach (Layer 4)

1. Sort all 25 brands by intent score **descending**.
2. Select **Top 5**.
3. For each top account, send **company + real signals** to Gemini / Grok / OpenAI (or heuristic fallback):
   - Personalized **LinkedIn message**
   - Personalized **follow-up email**
4. Copy must mention **only actual signals** (no hallucinated facts).

LLM is used for **language generation**, not scraping or scoring.

---

## 7. Final outputs (what you should have at the end)

| # | Deliverable | Contents |
|---|-------------|----------|
| 1 | **Signals Report** | Company → Signals Found → Source |
| 2 | **Intent Scores** | Company → Score → Reason |
| 3 | **Ranked List** | Highest Intent → Lowest Intent |
| 4 | **Top 5 Outreach** | LinkedIn + Follow-up Email per company |
| 5 | **Memo** | This document |
| + | Master CSV + `FINAL_REPORT_*.md` + README | Submission pack |

Generated under: `backend/app/data/exports/`

```bash
cd backend
python run_pipeline.py
```

---

## 8. Technical architecture (4 production phases)

1. **Data Collection Pipeline** — `data_collector.py`  
2. **Intent Scoring Engine** — `signal_capturer.py` + `intent_scorer.py`  
3. **LLM-based Outreach Generator** — `llm_service.py` + `outbound_gen.py`  
4. **Final Reporting & Export** — `export_service.py` + `run_pipeline.py`

This maps cleanly to interview storytelling and assignment evaluation criteria.

---

## 9. Limitations (honest)

1. **Not full live crawling of LinkedIn/Indeed/Trustpilot APIs** — demo uses curated multi-source packages + optional lightweight HTML fetch (rate limits, auth walls, ToS).
2. **Keyword extraction is brittle** — sarcasm, multi-language reviews, and ambiguous job titles can mis-label.
3. **Point model is presence-based** — multiple hiring posts do not compound beyond +30 for Hiring (by design for explainability).
4. **LLM quality depends on API keys** — without keys, heuristic templates still produce signal-grounded copy.
5. **No CRM write-back** — Salesforce/HubSpot push is out of scope for this prototype.
6. **Snapshot, not streaming** — batch pipeline, not always-on web monitoring.

---

## 10. If more time: what I would improve

1. **Live connectors** with OAuth / official APIs (Greenhouse, Lever) + review APIs.  
2. **Entity resolution** so the same job is not double-counted.  
3. **Confidence calibration** from historical win/loss data.  
4. **A/B test outbound** variants and feed reply rates back into ranking.  
5. **CRM + sequencing tools** (HubSpot / Outreach / Salesloft) auto-enroll Top 5.  
6. **Human-in-the-loop UI** for SDR to accept/reject signals before scoring.  
7. **Evaluation harness** — precision/recall of signals vs. sales-labeled ground truth.

---

## 11. Why this design is interview-friendly

- Clear split: **Python for data + score**, **LLM only for writing**.  
- Every score has a **defensible reason** a sales leader can trust.  
- End-to-end artifacts match the PDF: **signals, scores, rank, top-5 outreach, memo**.  
- Code is modular so each phase can be swapped (better crawler, better model) without rewriting the product.

---

*End of memo (≈ 1–2 pages). Full implementation lives in `backend/` + React dashboard in `frontend/`.*
