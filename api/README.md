# API (FastAPI) — setup for testing

This folder is the **Python backend** your Next.js UI talks to. You do not need real machine learning yet: we use **Pandas** to compute simple stats from fake price history and return JSON the UI already understands.

## What is what? (30-second map)

| Piece | Role |
|-------|------|
| **FastAPI** | Web server that exposes HTTP routes (`GET /v1/...`, `POST /v1/...`). |
| **Uvicorn** | Runs the FastAPI app locally (`uvicorn app.main:app`). |
| **Pandas** | Loads price rows as a table (`DataFrame`) so you can compute returns, averages, etc. |
| **`providers/`** | Market data: **Yahoo** (via `yfinance`, no key), optional **Alpha Vantage**, **mock fallback**. |
| **`mock_series.py`** | Synthetic OHLCV when live fetch fails or `MARKET_DATA_PROVIDER=mock`. |
| **`predict.py`** | **Placeholder “model”**: momentum + moving average → forecast. Uses the same provider layer as the chart. |

The UI does not care whether the math is “ML” or a formula — it only cares that the JSON matches the contract.

## Prerequisites

- **Python 3.11+** (`python3 --version`)
- Node.js (you already use this for `web/`)

## One-time setup

From the project root:

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Market data providers

Copy `.env.example` to `.env` (optional). Defaults work without any API keys.

| `MARKET_DATA_PROVIDER` | Behavior |
|------------------------|----------|
| `auto` (default) | Try **Yahoo Finance** (`yfinance`). If `ALPHA_VANTAGE_API_KEY` is set, try Alpha Vantage when Yahoo fails. On total failure → **mock** bars if fallback is enabled. |
| `yahoo` | Yahoo only; fallback to mock on error (when enabled). |
| `alpha_vantage` | Requires `ALPHA_VANTAGE_API_KEY` in `.env`. |
| `mock` | Always synthetic data (offline / tests). |

| Variable | Default | Meaning |
|----------|---------|---------|
| `MARKET_DATA_FALLBACK_TO_MOCK` | `true` | Keep the UI working when Yahoo is down or rate-limited. |
| `ALPHA_VANTAGE_API_KEY` | unset | Free key from [Alpha Vantage](https://www.alphavantage.co/support/#api-key). |

Responses include `meta`: `{ source, live, fallback_reason }`. The dashboard shows **Live · Yahoo Finance** or a yellow banner when fallback was used.

Yahoo data is unofficial and for development; not investment advice.

## Run the API

```bash
cd api
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000  
- Interactive docs (try endpoints in the browser): http://127.0.0.1:8000/docs  
- Health: http://127.0.0.1:8000/health  

## Point the UI at FastAPI

In `web/`, create `.env.local`:

```bash
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

Restart the Next dev server (`npm run dev`). The mock banner on the dashboard should disappear; **Load chart** and **Run prediction** now hit Python.

## Endpoints (same as architecture doc)

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/v1/instruments/{symbol}/ohlcv?start=&end=&interval=1d` | Price series for the chart |
| `POST` | `/v1/predictions` | Body: `{ "symbol", "horizon": "short"|"long", "as_of": "YYYY-MM-DD" }` |
| `GET` | `/health` | Liveness check |

## Where “ML” will live later

Today: edit `app/services/predict.py` → `run_experiment()`.

Typical growth path:

1. **Now** — Rule-based baseline using Pandas (what you have).
2. **Next** — Load a saved `.pkl` from scikit-learn in `run_experiment()` and call `model.predict(features)`.
3. **Later** — Train in a notebook or batch job; version artifacts; FastAPI only does **inference**.

Training does not run inside the browser and usually not on every HTTP request — you train offline, deploy the artifact with the API.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| UI still says “Mock API active” | Set `NEXT_PUBLIC_API_BASE_URL` in `web/.env.local` and restart `npm run dev`. |
| CORS error in browser | Ensure API allows your UI origin (default `http://localhost:3000`). Set `CORS_ORIGINS` if needed. |
| `ModuleNotFoundError: app` | Run uvicorn from the `api/` directory with `app.main:app`, venv activated. |
| Port 8000 in use | Use `--port 8001` and set the env URL to `http://127.0.0.1:8001`. |

## Optional: Docker

From repo root (if you use Compose):

```bash
docker compose up api
```

See root `docker-compose.yml` when present.
