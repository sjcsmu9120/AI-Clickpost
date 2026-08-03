# ClickPost AI Engineer Take-Home Project
### Intent Capture & Outbound Activation Platform for ClickPost's ICP

An enterprise-grade, full-stack AI platform built for ClickPost's Sales Development function. It identifies buying intent signals across **25 target US D2C brands** ($5M–$100M GMV), scores accounts with explainable rationale, ranks companies, and generates personalized, signal-grounded 2-touch outbound sequences (LinkedIn message + follow-up email), then **exports results to CSV**.

Deployment on Vercel- https://ai-clickpost.vercel.app/
<img width="1920" height="1080" alt="Screenshot (1)" src="https://github.com/user-attachments/assets/abe96e4f-1d7d-4b65-8888-9ea6e7196324" />

<img width="1920" height="1080" alt="Screenshot (2)" src="https://github.com/user-attachments/assets/b9221fc6-ef0b-45a4-b343-961ac0e6d437" />
<img width="1920" height="1080" alt="Screenshot (3)" src="https://github.com/user-attachments/assets/6547eb6f-264c-4ec1-a30f-37ba059ab445" />
<img width="1920" height="1080" alt="Screenshot (4)" src="https://github.com/user-attachments/assets/44d300a1-c0d9-4d94-8683-d2c1715bdc92" />

<img width="1920" height="1080" alt="Screenshot (5)" src="https://github.com/user-attachments/assets/9a62b4e3-686c-4474-b4d6-9daee1d5355f" />
<img width="1920" height="1080" alt="Screenshot (6)" src="https://github.com/user-attachments/assets/18d35b89-ff03-4e08-9c67-24425dc0f35d" />

<img width="1920" height="1080" alt="Screenshot (7)" src="https://github.com/user-attachments/assets/64e31f44-d280-49da-82ed-33225ef76cd5" />
<img width="1920" height="1080" alt="Screenshot (8)" src="https://github.com/user-attachments/assets/fd817e3b-46e0-4279-9582-b6fbd25b6551" />
<img width="1920" height="1080" alt="Screenshot (8)" src="https://github.com/user-attachments/assets/48a08a81-388c-4dfa-99ae-2b081b70bfe9" />

<img width="1920" height="1080" alt="Screenshot (9)" src="https://github.com/user-attachments/assets/30119a93-8cdb-4036-9ed3-48beb1229a0f" />
<img width="1920" height="1080" alt="Screenshot (15)" src="https://github.com/user-attachments/assets/25bcc584-e23e-4458-a49e-080f3c4a0af7" />
<img width="1920" height="1080" alt="Screenshot (14)" src="https://github.com/user-attachments/assets/5b491458-39e8-40ff-a0e9-e6574b4635ce" />
<img width="1920" height="1080" alt="Screenshot (13)" src="https://github.com/user-attachments/assets/1638858c-e88d-4410-9a98-0650ea3a146b" />
<img width="1920" height="1080" alt="Screenshot (12)" src="https://github.com/user-attachments/assets/192f7380-aeb6-4518-83f1-3a3a908a48b0" />
<img width="1920" height="1080" alt="Screenshot (11)" src="https://github.com/user-attachments/assets/5c9143da-03cb-40c0-bf92-b6ae9f4a96bb" />
<img width="1920" height="1080" alt="Screenshot (10)" src="https://github.com/user-attachments/assets/0e2cbcf1-3bc4-4d48-915f-81b6c8775871" />






---

## Final Outputs (Assignment Pack)

| # | Deliverable | Shape | Status |
|---|-------------|-------|--------|
| 1 | **Signals Report** | Company → Signals Found → Source | ✅ `1_signals_report_*.csv/.md` |
| 2 | **Intent Scores** | Company → Score → Reason | ✅ `2_intent_scores_*.csv/.md` |
| 3 | **Ranked List** | Highest Intent → Lowest Intent | ✅ `3_ranked_list_*.csv/.md` |
| 4 | **Top 5 Outreach** | LinkedIn + Follow-up Email each | ✅ `4_top5_outreach_*.md/.json` |
| 5 | **Memo** | Method, scoring, limitations, next steps | ✅ `memo/CLICKPOST_INTENT_MEMO.md` |

Also generated: master CSV, `FINAL_REPORT_*.md`, UI dashboard.

**Input:** 25 D2C brands (`backend/app/data/brands.csv`)

---

## Complete Project Workflow

```
25 Brand Names
        │
        ▼
Public Sources se Data Collect
        │
        ▼
Useful Buying Signals Extract
        │
        ▼
Rule-based Intent Score Calculate
        │
        ▼
Companies Rank
        │
        ▼
Top 5 Select
        │
        ▼
Gemini / Grok / GPT ko Signals bhejo
        │
        ▼
Generate LinkedIn Message + Follow-up Email
        │
        ▼
Final Report + Memo + README
```

### Production-quality 4 phases
1. **Data Collection Pipeline** — `data_collector.py`
2. **Intent Scoring Engine** — `signal_capturer.py` + `intent_scorer.py`
3. **LLM-based Outreach Generator** — `llm_service.py` + `outbound_gen.py`
4. **Final Reporting & Export** — `export_service.py` + `run_pipeline.py`

---

## Module Map (Senior AI Engineer Plan)

| Module | Description | Implementation |
|--------|-------------|----------------|
| **1 — Setup** | Python, FastAPI, React, dotenv, requests, bs4, genai | `backend/`, `frontend/`, `requirements.txt` |
| **2 — Brand Dataset** | 25 company CSV input | `backend/app/data/brands.csv` |
| **3 — Data Collection** | Career / web / curated public observations | `app/services/data_collector.py` |
| **4 — Signal Extraction** | Hiring, Complaints, Tech-Stack, Growth, Triggers | `signal_capturer.py`, `signals_db.py` |
| **5 — Intent Scoring** | Weighted explainable scores + sales defense | `intent_scorer.py` |
| **6 — Ranking** | Sort all brands; Top-5 | `/api/v1/ranking?top_n=5` |
| **7 — LLM Outbound** | Gemini / Grok | `llm_service.py`, `outbound_gen.py` |
| **8 — Export** | CSV: Brand, Signals, Score, LinkedIn, Email | `/api/v1/export/csv` + UI tab |

---

## Architecture

```
AI-Clickpost/
├── backend/
│   ├── main.py                 # FastAPI entry
│   ├── run_pipeline.py         # CLI full pipeline (Modules 2–8)
│   ├── requirements.txt
│   ├── memo/CLICKPOST_INTENT_MEMO.md
│   └── app/
│       ├── config.py
│       ├── data/
│       │   ├── brands.csv      # Module 2 input
│       │   ├── sample_accounts.py
│       │   ├── signals_db.py
│       │   ├── collected/      # Module 3 output
│       │   └── exports/        # Module 8 output
│       ├── models/schemas.py
│       ├── routers/api.py
│       └── services/
│           ├── data_collector.py
│           ├── signal_capturer.py
│           ├── intent_scorer.py
│           ├── llm_service.py
│           ├── outbound_gen.py
│           └── export_service.py
└── frontend/                   # React 18 + Vite dashboard
```

### Signal Taxonomy & Point Scoring (Layer 1)
1. **Hiring** (+30) — Job postings (Careers / LinkedIn / Greenhouse)
2. **Complaints** (+20) — Trustpilot / Reddit / reviews
3. **Competitor** (+30) — AfterShip, Loop, Redo, Onward / legacy
4. **Growth** (+10) — News / company blogs / expansion
5. **Leadership** (+10) — New CX VP, CTO, Founder hires

Example: Hiring Returns Manager (+30) + Uses AfterShip (+30) + Customer complaints (+20) = **80**  
Also exported: **Confidence %**, **AI Summary**, **Sources**, **Missing data** notes.

### High-value features checklist
| Feature | Status |
|---------|--------|
| Public data collection (jobs, reviews, news, blogs, Reddit) | ✅ |
| Signal categorization (5 types) | ✅ |
| Explainable intent score + reasons | ✅ |
| Source tracking per signal | ✅ |
| Confidence score | ✅ |
| Personalized LinkedIn + Email (LLM / heuristic) | ✅ |
| AI-generated 2–3 line summary | ✅ |
| Missing data handling (no crash) | ✅ |
| CSV/JSON export pack | ✅ |
| Memo (taxonomy, scoring, limits, future) | ✅ |

---

## AI Model Support

Supports **Google Gemini**, **X.AI Grok / Groq**, **OpenAI**, and a zero-dependency **Heuristic Engine**.

```env
# backend/.env
PORT=8090
GROK_API_KEY=
AI_PROVIDER=grok   # grok
```

Keys are optional (set in `backend/.env`). Without keys, heuristic templates still generate signal-grounded LinkedIn + email copy.

---

## Quick Setup & Run

### Backend (port **8090**)

```bash
cd backend
python -m pip install -r requirements.txt
python main.py
```

- API: http://localhost:8090  
- Docs: http://localhost:8090/docs  

### Frontend (port **5190**)

```bash
cd frontend
npm install
npm run dev
```

- UI: http://localhost:5190  

> Note: Default ports in this copy are **8090 / 5190** so they don't clash with other local projects on 8080 / 5180.

### CLI Full Pipeline (generates all 5 deliverables)

```bash
cd backend
python run_pipeline.py              # collect → score → rank → top5 → outreach → pack
python run_pipeline.py --top 5
python run_pipeline.py --live-collect   # optional live web fetches
python run_pipeline.py --no-outbound    # skip LLM latency; heuristic templates still export
```

Outputs land in `backend/app/data/exports/`:

- `1_signals_report_*.csv` / `.md`
- `2_intent_scores_*.csv` / `.md`
- `3_ranked_list_*.csv` / `.md`
- `4_top5_outreach_*.md` / `.json`
- `5_strategy_memo_*.md`
- `FINAL_REPORT_*.md` + master `clickpost_intent_export_*.csv`

---

## Key API Endpoints

| Method | Path | Module |
|--------|------|--------|
| GET | `/api/v1/accounts` | Brand list |
| GET | `/api/v1/scores` | Intent scores |
| GET | `/api/v1/ranking?top_n=5` | Ranking |
| POST | `/api/v1/collect` | Data collection |
| POST | `/api/v1/activate/{id}` | LinkedIn + Email |
| GET | `/api/v1/export/csv` | CSV download |
| POST | `/api/v1/pipeline/run` | Full pipeline |
| GET | `/api/v1/memo` | Strategy memo |

---

## Deliverables

1. **Working Prototype** — FastAPI + React covering Layers / Modules 2–8  
2. **Strategy Memo** — `backend/memo/CLICKPOST_INTENT_MEMO.md` (also in UI)  
3. **Sample Outputs** — 25 scored brands + outbound sequences + CSV export  
4. **Setup Instructions** — this README  

---

## UI Tabs

1. **Dashboard** — Intent matrix for all 25 brands  
2. **Outbound Studio** — LinkedIn + email sequences  
3. **Signal Taxonomy** — Category weights & rationale  
4. **Export & Rank** — Top-5, full pipeline, CSV download  
5. **Strategy Memo** — Executive memo viewer  
