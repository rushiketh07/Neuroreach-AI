# NeuroReach AI

**Lightweight AI-Powered Healthcare Market Intelligence & Doctor Acquisition Platform (MVP)**

Built as a structured portfolio prototype demonstrating product execution, evidence-based healthcare market research, AI workflow engineering, and go-to-market (GTM) experimentation for a **Founders Office Intern – Execution & Experiments** context.

> **Important Disclaimers**
> - **Independent Prototype:** NeuroReach AI is **not** an official Marbles Health product, and Marbles Health does not endorse or use this software.
> - **No Clinical Recommendations:** This platform supports market research and business development workflows only. It does **not** make clinical recommendations or assess patient suitability for any treatment or device.
> - **Data Integrity:** The preloaded database contains **20 clearly labelled `Illustrative Demo` providers**, synthetic doctor placeholders, and simulated experiment numbers (`DEMO DATA`). Real, publicly verifiable Hyderabad institutions are maintained separately in [`research/provider_database.csv`](research/provider_database.csv) with source URLs and can be imported directly via the UI.

---

## Business Problem

Early-stage healthcare hardware/software startups targeting hospitals and psychiatry/neurology clinics face a repeatable execution bottleneck:
1. Public healthcare provider information is fragmented across websites and directories.
2. Founder/BD time is limited, making unprioritized cold outreach wasteful.
3. Unverified claims or overly technical cold messages erode clinician credibility.
4. Outreach teams rarely run structured A/B experiments to measure what actually earns replies and meetings.

NeuroReach AI replaces ad-hoc spreadsheets with five focused, reliable workflow modules backed by structured market research.

---

## Core Modules

1. **Dashboard** — Live database-computed metrics (no hardcoded figures): total providers, specialty/type/city distributions, lead counts, high-priority leads, contacted leads, positive responses, meetings scheduled, overall response rate, 9-stage pipeline chart, recent research & outreach.
2. **Module A — Healthcare Market Mapping** — Add, edit, delete (with confirmation), search, filter by city/specialty/type, inspect details, import/export CSV via Pandas, and convert providers into BD leads.
3. **Module B — AI-Powered Provider Research** — Uses the official `google-genai` Python SDK to generate structured JSON reports strictly grounded in supplied record fields (separating verified facts from hypotheses and flagging `Unknown` fields), saved to the database with a full offline deterministic fallback when `GEMINI_API_KEY` is unset.
4. **Module C — Lead Management & Prioritization** — CRM pipeline across all 9 stages (`New` → `Researching` → `Qualified` → `Contacted` → `Interested` → `Meeting Scheduled` → `Partnership Discussion` → `Closed` / `Not Interested`) with a **transparent Python rule-based scoring engine (0–100)**. Missing information is never penalized as negative evidence. Optional Gemini narrative explanation never alters the numeric score.
5. **Module D — AI Outreach Message Generator** — Draft concise, respectful, claim-free outreach for `Email`, `WhatsApp`, and `LinkedIn` with Generate, Regenerate, Edit, Copy, and Save Draft. Auto-sending is intentionally disabled.
6. **Module E — GTM Experiment Tracker** — Define hypotheses and variants, record actual outcomes manually, auto-calculate Response Rate, Positive Response Rate, and Meeting Conversion Rate, compare variants with Recharts, and run honest AI/deterministic experiment analysis.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide Icons
- **Backend:** Python 3.13, FastAPI, Pydantic v2, Uvicorn
- **Database:** PostgreSQL (`schema.sql` included) via SQLAlchemy 2.0 + `psycopg` (with zero-setup SQLite fallback for local prototyping)
- **AI:** Google Gemini API via official `google-genai` SDK (backend-only environment variable)
- **Data Analysis:** Pandas
- **Testing:** Pytest + FastAPI TestClient

---

## Architecture & Folder Structure

```text
Neuroreach AI/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI entrypoint, CORS, startup seed
│   │   ├── config.py              # Env configuration
│   │   ├── database.py            # SQLAlchemy engine (PostgreSQL / SQLite fallback)
│   │   ├── models.py              # 7 relational tables
│   │   ├── schemas.py             # Pydantic validation schemas
│   │   ├── seed.py                # 20 clearly labelled illustrative demo providers
│   │   ├── routers/               # Dashboard, Providers, Doctors, Research, Leads, Outreach, Experiments
│   │   └── services/              # scoring.py, gemini_service.py, csv_utils.py, analytics.py
│   ├── tests/test_api.py          # Automated backend tests (8/8 passing)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── schema.sql
├── frontend/
│   ├── src/
│   │   ├── components/            # Layout, Badge, ConfirmModal, EmptyState
│   │   ├── pages/                 # Dashboard + 5 core modules
│   │   ├── api.ts                 # Typed REST client
│   │   └── types.ts               # Shared interfaces
│   ├── package.json
│   └── vite.config.ts
├── research/
│   ├── provider_database.csv      # Publicly verifiable Hyderabad institutions + source URLs
│   ├── competitor_analysis.csv    # Evidence-based neuromodulation competitor matrix
│   └── gtm_experiment_plan.md     # 3 structured GTM experiment protocols
├── docs/API.md                    # REST API reference
├── NEUROREACH_MARKET_RESEARCH_REPORT.md
├── schema.sql                     # Canonical PostgreSQL DDL
├── requirements.txt
├── docker-compose.yml             # Local Postgres + Backend + Frontend
├── render.yaml                    # Render deployment blueprint (Postgres + FastAPI)
├── vercel.json                    # Vercel frontend deployment config
└── .env.example
```

---

## Database Schema (PostgreSQL)

Run [`schema.sql`](schema.sql) against PostgreSQL 14+ to create all 7 tables with primary keys, foreign keys, CHECK constraints, indexes, and timestamps:

1. `providers`
2. `doctors`
3. `provider_research`
4. `leads`
5. `outreach`
6. `experiments`
7. `experiment_results`

```bash
createdb neuroreach
psql -U postgres -d neuroreach -f schema.sql
```

---

## Local Setup & Running Instructions

### 1. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

| Variable | Description | Default |
| :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string (`postgresql+psycopg://...`) | `sqlite:///./neuroreach.db` |
| `GEMINI_API_KEY` | Google Gemini API key (backend only — never expose in frontend) | *(empty → fallback mode)* |
| `GEMINI_MODEL` | Gemini model name | `gemini-2.5-flash` |
| `SEED_DEMO_DATA` | Auto-seed 20 clearly labelled demo records when DB is empty | `true` |
| `CORS_ORIGINS` | Allowed frontend origins (comma-separated) | `http://localhost:5173,http://127.0.0.1:5173` |
| `VITE_API_BASE_URL` | Frontend API base URL | `http://localhost:8000` |

### 2. Run Backend (FastAPI)
```bash
python -m venv backend/.venv
# Windows: backend\.venv\Scripts\activate
# macOS/Linux: source backend/.venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```
API docs are available at `http://localhost:8000/docs`.

### 3. Run Frontend (React + Vite)
```bash
npm --prefix frontend install
npm --prefix frontend run dev
```
Open `http://localhost:5173`.

### 4. Optional: Docker Compose (with PostgreSQL 16)
```bash
docker compose up --build
```

---

## Automated Tests

```bash
backend\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v
```

Test coverage includes:
- Health & Gemini fallback mode verification
- Provider CRUD, search, and city/specialty/type filtering
- Pandas CSV import & filtered CSV export
- Structured AI research generation, persistence, and offline fallback
- Rule-based lead scoring (0–100) and `Unknown` non-penalty neutrality
- Lead status updates and narrative explanation without score mutation
- Outreach draft generation and saving
- Experiment conversion rate math, cross-field validation (`422`), analysis, and DB-driven dashboard metrics

---

## Demo Data vs. Real Research Data

- On first startup with `SEED_DEMO_DATA=true`, the app loads **20 synthetic `Illustrative Demo` providers**, 5 placeholder doctor contacts, 10 leads, 3 fallback research briefs, 3 outreach drafts, and 2 simulated GTM experiments. A prominent `DEMO DATA` badge is displayed in the header and Dashboard.
- To load real verified Hyderabad providers into the app, use **Market Mapping → Import CSV** and select [`research/provider_database.csv`](research/provider_database.csv).

---

## Screenshots

*(Add screenshots after running locally or deploying to your live environment.)*

- Dashboard (KPIs, Specialty Chart, 9-Stage Pipeline)
- Market Mapping (Search, Filter, CSV Import/Export, Detail Drawer)
- AI Provider Research (Verified Facts vs. Hypotheses, JSON Toggle)
- Lead Management & Python Scoring Calculator
- Outreach Message Generator & Compliance Guardrails
- GTM Experiment Tracker & Recharts Comparison

---

## Key Market Research Deliverables

- [`NEUROREACH_MARKET_RESEARCH_REPORT.md`](NEUROREACH_MARKET_RESEARCH_REPORT.md) — 11-section evidence-based report covering Indian brain health burden, treatment gap, specialist shortages, Hyderabad institutional map, neuromodulation competitors, opportunities, acquisition strategy, and GTM experiments.
- [`research/provider_database.csv`](research/provider_database.csv) — 11 publicly verifiable Hyderabad institutions with source URLs and access dates.
- [`research/competitor_analysis.csv`](research/competitor_analysis.csv) — 6 neuromodulation ecosystems comparing technology, setting, regulatory status, and business models.
- [`research/gtm_experiment_plan.md`](research/gtm_experiment_plan.md) — Detailed protocol for 3 ethical outreach experiments.

---

## Deployment Blueprints Included

- **Unified Full-Stack Deploy (`Dockerfile` + `render.yaml` — Recommended):** Builds the React + Vite frontend and serves both the UI and FastAPI API (plus managed PostgreSQL) from **one single HTTPS URL** with zero CORS issues. Connect `https://github.com/rushiketh07/Neuroreach-AI` as a Render Blueprint and optionally set `GEMINI_API_KEY`.
- **Split Frontend Deploy (`vercel.json`):** Optional Vercel deploy with root directory `frontend` and `VITE_API_BASE_URL` pointing to a separately hosted FastAPI backend.

> **Unified local mode:** After running `npm --prefix frontend run build`, starting FastAPI (`uvicorn app.main:app --app-dir backend --port 8000`) serves the **entire application** (React UI + API + Swagger `/docs`) from `http://localhost:8000`.

---

## Limitations & Future Improvements

**Limitations:**
- Local run defaults to SQLite unless `DATABASE_URL` points to PostgreSQL.
- Without `GEMINI_API_KEY`, AI modules run in deterministic record-grounded fallback mode.
- No authentication/RBAC yet (intended as a single-team/portfolio MVP).
- Market research relies on publicly accessible secondary data; no primary clinician interviews or outreach were executed.

**Future Improvements:**
- Workspace authentication & team role permissions
- Qualitative objection tagging on outreach replies and meetings
- Live experiment cohort assignment linking directly from Lead Management → Experiments
- Optional Alembic database migrations for production schema evolution
