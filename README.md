# CityPulse AI

A civic issue reporting and triage platform: residents submit an issue with a description, image, and location; city staff review reports in a dashboard and use map and analytics views to prioritize follow-up. AI-assisted categorization is designed to help organize incoming reports.

**Live site:** [citypulse-ai-xi.vercel.app](https://citypulse-ai-xi.vercel.app)  
**Stack:** Next.js, React, Tailwind CSS, Leaflet · FastAPI, SQLAlchemy, SQLite · Optional Gemini/Ollama integrations

## Product flows

- **Citizen portal:** account access and submission of civic reports with image and location details.
- **Authority dashboard:** review and manage reports, inspect map-based hotspots, and view analytics.
- **AI-assisted triage:** analyze and categorize a report through the backend AI service, with provider integrations configured separately.

## Architecture

```text
Next.js web app ── HTTP API ── FastAPI backend ── SQLite (local default)
                                      └────────── optional AI providers
```

The frontend lives in `frontend/`; API routes, models, and AI provider services live in `backend/app/`. Local development uses SQLite by default. Gemini is optional; see [`backend/.env.example`](backend/.env.example) for configuration. Treat its development secret as a placeholder and set a unique secret before deployment.

## Run locally

Requires Python and Node.js.

```bash
cd backend
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

The API is available at `http://localhost:8000`; Next.js is available at `http://localhost:3000`. Add provider credentials only to a local, untracked environment file when needed. Never commit API keys or production secrets.

## Verification

Backend AI integration checks are in [`backend/test_ai.py`](backend/test_ai.py). Frontend scripts, including `npm run build` and `npm run lint`, are defined in [`frontend/package.json`](frontend/package.json).

## Repository layout

- `frontend/` — Next.js citizen and authority-facing web application
- `backend/app/api/` — authentication, reports, analytics, and AI API routes
- `backend/app/ai/` — AI provider abstractions and integrations
- `backend/app/models/` — report, user, analysis, and status-history models
- `backend/.env.example` — local environment-variable template