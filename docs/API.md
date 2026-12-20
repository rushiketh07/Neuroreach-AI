# NeuroReach AI — REST API Reference

Base URL (local development): `http://localhost:8000`  
Interactive OpenAPI docs: `http://localhost:8000/docs`

---

## System

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root metadata & disclaimer |
| `GET` | `/api/health` | Health status, active DB backend, Gemini SDK mode (`live` / `offline_fallback`) |

## Dashboard

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/dashboard/summary` | Live DB-computed KPIs, specialty/type/city distributions, 9-stage lead pipeline, recent research & outreach |

## Providers (Module A — Market Mapping)

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/providers` | List providers (supports `?search=`, `?city=`, `?specialty=`, `?provider_type=`) |
| `GET` | `/api/providers/meta/filters` | Distinct cities, types, and specialties for filter dropdowns |
| `POST` | `/api/providers` | Create provider record |
| `GET` | `/api/providers/{id}` | Retrieve single provider |
| `PUT` | `/api/providers/{id}` | Update provider record |
| `DELETE` | `/api/providers/{id}` | Delete provider (cascades linked leads & research reports) |
| `POST` | `/api/providers/import/csv` | Multipart CSV upload parsed and validated with Pandas |
| `GET` | `/api/providers/export/csv` | Download filtered providers as CSV (supports same query filters as `GET /api/providers`) |

## Doctors

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/doctors` | List doctor/decision-maker records (`?provider_id=`) |
| `POST` | `/api/doctors` | Create doctor record |
| `PUT` | `/api/doctors/{id}` | Update doctor record |
| `DELETE` | `/api/doctors/{id}` | Delete doctor record |

## AI Research (Module B)

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/research` | List saved structured research reports (`?provider_id=`) |
| `GET` | `/api/research/{id}` | Retrieve single research report |
| `POST` | `/api/research/analyze/{provider_id}` | Run Gemini `google-genai` structured JSON analysis (or record-grounded fallback) & save report |
| `DELETE` | `/api/research/{id}` | Delete research report |

## Leads & Prioritization (Module C)

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/leads/scoring-config` | Transparent criteria weights, options, lead stages, and disclaimer |
| `GET` | `/api/leads` | List leads sorted by score (`?status=`, `?priority=`) |
| `POST` | `/api/leads` | Convert provider into lead (conservatively infers initial inputs if omitted) |
| `GET` | `/api/leads/{id}` | Get lead detail |
| `PUT` | `/api/leads/{id}` | Update status, doctor link, notes, dates, or scoring inputs (recalculates Python score) |
| `POST` | `/api/leads/{id}/explain` | Generate optional narrative explanation via Gemini (never alters numeric score) |
| `DELETE` | `/api/leads/{id}` | Delete lead |

## Outreach Generator (Module D)

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/outreach/generate` | Generate draft for `Email`, `WhatsApp`, or `LinkedIn` (uses `variation_seed` for regenerate) |
| `GET` | `/api/outreach` | List saved drafts (`?channel=`, `?status=`) |
| `POST` | `/api/outreach` | Save outreach draft |
| `PUT` | `/api/outreach/{id}` | Edit draft text or log status (`Draft`, `Ready`, `Sent (Logged)`, `Replied`, `Archived`) |
| `DELETE` | `/api/outreach/{id}` | Delete saved draft |

## GTM Experiments (Module E)

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/experiments` | List experiments with enriched variant conversion rates & totals |
| `POST` | `/api/experiments` | Create experiment with optional initial variants |
| `GET` | `/api/experiments/{id}` | Get experiment detail |
| `PUT` | `/api/experiments/{id}` | Update experiment metadata/status |
| `DELETE` | `/api/experiments/{id}` | Delete experiment and child results |
| `POST` | `/api/experiments/{id}/results` | Add message variant / outcome row (validates `responses <= sent`, `positive <= responses`, `meetings <= sent`) |
| `PUT` | `/api/experiments/results/{result_id}` | Update variant outcome counts |
| `DELETE` | `/api/experiments/results/{result_id}` | Delete variant result |
| `POST` | `/api/experiments/{id}/analyze` | Generate honest experiment comparison analysis (Gemini or deterministic fallback) |
