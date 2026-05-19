# Stock Prediction ML — System Architecture

This document describes how a full-stack **analysis and experimentation** platform fits together: Next.js on Vercel, a Python **FastAPI** service for data and ML, **Pandas** for tabular processing, and **Docker** for reproducible local development.

---

## 1. Goals and constraints

| Goal | Implication |
|------|----------------|
| Interactive analysis UI | Next.js (TypeScript) owns routing, auth UX, charts, and calls backend over HTTPS. |
| Heavy data + ML in Python | Business logic, ingestion, features, and models live in FastAPI, not in the browser. |
| Experiments, not a single model | Pluggable **prediction providers** (baseline → advanced) behind one HTTP contract. |
| Vercel for frontend | Long-running jobs and large in-memory Pandas work stay in the API service, not serverless UI routes. |

**Non-goals for v1:** guaranteed trading alpha, real-time WebSocket ticks (can be layered later), multi-tenant billing.

---

## 2. High-level context

```mermaid
flowchart TB
  subgraph clients["Clients"]
    Browser["Browser"]
  end

  subgraph edge["Edge / CDN"]
    Vercel["Next.js on Vercel"]
  end

  subgraph compute["Application compute"]
    API["FastAPI service"]
  end

  subgraph external["External"]
    FinAPI["Market data APIs"]
  end

  subgraph optional["Optional later"]
    Redis["Redis cache"]
    DB["Postgres / object store"]
  end

  Browser --> Vercel
  Vercel -->|"REST / JSON (server or client)"| API
  API --> FinAPI
  API -.-> Redis
  API -.-> DB
```

---

## 3. Logical components

### 3.1 Frontend — Next.js (TypeScript)

| Responsibility | Notes |
|----------------|--------|
| Symbol search, date ranges, horizon selection | Form state; validate before calling API. |
| Charts and tables | Prefer fetching **aggregated** series from API to keep payloads bounded. |
| Auth (optional) | Session or JWT for paid API keys; never embed provider secrets in client bundles. |
| Environment | `NEXT_PUBLIC_API_BASE_URL` points to deployed FastAPI origin in prod. |

**Call pattern:** Prefer **Next.js Route Handlers** or **Server Actions** as a BFF if you need to hide API keys or normalize errors. Direct `fetch` from the browser is fine when the FastAPI layer uses only server-held secrets for upstream providers.

### 3.2 Backend — FastAPI (Python)

| Layer | Role |
|-------|------|
| **HTTP routers** | Versioned paths (e.g. `/v1/...`), request/response models (Pydantic), OpenAPI docs. |
| **Services** | Orchestrate: fetch → validate → feature build → predict → format. |
| **Data adapters** | One interface per upstream (REST client, rate limits, retries). |
| **Feature pipeline** | Pandas: resampling, returns, rolling stats, calendar alignment. |
| **Prediction experiments** | Strategy pattern: `ShortHorizonModel`, `LongHorizonModel` (or same model, different windows). |

### 3.3 ML / “experiments” boundary

Treat **training** and **inference** separately unless you explicitly want on-demand fitting.

| Mode | Where | Typical use |
|------|--------|-------------|
| **Offline training** | Notebook, batch job, or CI artifact | Produce `model.pkl` / ONNX / weights versioned in object storage or image. |
| **Online inference** | FastAPI loads artifact at startup or on demand | Low-latency responses for UI. |

Short vs long term in the product sense maps to **different lookback windows, horizons (h steps), and possibly different model configs** — not necessarily two separate binaries if a single pipeline is parameterized.

---

## 4. Data flows

### 4.1 Historical series for charts

```mermaid
sequenceDiagram
  participant U as User
  participant N as Next.js
  participant A as FastAPI
  participant F as Market API

  U->>N: Select symbol + range
  N->>A: GET /v1/instruments/{symbol}/ohlcv
  A->>F: Provider request (paginated if needed)
  F-->>A: Raw OHLCV
  A-->>N: Normalized JSON (sorted, typed)
  N-->>U: Render chart
```

### 4.2 Prediction request (short vs long)

```mermaid
sequenceDiagram
  participant N as Next.js
  participant A as FastAPI
  participant P as Prediction engine

  N->>A: POST /v1/predictions { symbol, horizon_kind, as_of }
  A->>A: Load/cache history + features
  A->>P: route by horizon_kind
  P-->>A: Point forecast + intervals (optional)
  A-->>N: Structured prediction + metadata (model_id, data_cutoff)
```

**Important:** Return **metadata** (`data_last_timestamp`, `model_version`, `disclaimer`) so the UI can show transparency and you can debug mismatches between environments.

---

## 5. API sketch (contract-first)

Stable JSON shapes matter more than exact paths; adjust names to taste.

### 5.1 Instruments

- `GET /v1/instruments/{symbol}/ohlcv?interval=1d&start=...&end=...`  
  - Response: `{ symbol, interval, bars: [{ t, o, h, l, c, v }, ...] }`

### 5.2 Predictions

- `POST /v1/predictions`  
  - Body: `{ "symbol": "AAPL", "horizon": "short" | "long", "as_of": "2026-05-14" }`  
  - Response: `{ "symbol", "horizon", "as_of", "forecast": { ... }, "model": { "id", "version" }, "inputs": { "last_bar_time" } }`

### 5.3 Health

- `GET /health` — load checks for process + optional dependency pings.

Versioning: prefix with `/v1` so you can evolve fields without breaking the Vercel app.

---

## 6. Deployment topology

```mermaid
flowchart LR
  subgraph vercel["Vercel"]
    Next["Next.js"]
  end

  subgraph api_host["API host (pick one)"]
    Fast["FastAPI in container"]
  end

  User((User)) --> Next
  Next --> Fast
```

| Piece | Platform | Notes |
|-------|-----------|--------|
| Frontend | **Vercel** | Env vars for public API base URL; preview deployments point to staging API. |
| Backend | **Container platform** (Fly.io, Railway, Render, GCP Cloud Run, AWS App Runner, etc.) | FastAPI + uvicorn/gunicorn; scale to zero optional; set CORS to Vercel origins only. |
| Secrets | Provider API keys | Only on API host (and CI for training), never in Next.js `NEXT_PUBLIC_*`. |

Docker is the **portable unit** for the API: same image locally (Compose) and in production.

---

## 7. Docker (local development)

Suggested layout (repository structure — not all files exist until implementation):

- `apps/web` — Next.js  
- `apps/api` — FastAPI  
- `docker-compose.yml` — `api` service (+ optional `web` if you want one-command full stack)

**Compose responsibilities:**

- Mount API code for hot reload in dev.  
- Pass `.env` for provider keys and `CORS_ORIGINS=http://localhost:3000`.  
- Optional: volume for cached parquet responses during development.

---

## 8. Cross-cutting concerns

| Concern | Approach |
|---------|----------|
| **Rate limits** | Centralize in adapter; exponential backoff; cache GET responses briefly (Redis or in-memory LRU for dev). |
| **Time zones** | Store and exchange **UTC**; convert only in UI. |
| **CORS** | Allowlist production and preview Vercel URLs on FastAPI. |
| **Observability** | Structured logs (JSON); request id middleware; optional OpenTelemetry later. |
| **Validation** | Pydantic on all inputs; cap `start`/`end` range to protect Pandas from huge frames. |

---

## 9. Extension roadmap (ordered)

1. **Provider abstraction** — interface + two implementations (live + CSV fixture for tests).  
2. **Artifact registry** — versioned `model_id` in prediction responses.  
3. **Async jobs** — for long backfills: enqueue job, poll `GET /v1/jobs/{id}` or use SSE (later).  
4. **Persistence** — store user watchlists and last run parameters in Postgres.  

---

## 10. Summary

- **Vercel** hosts the **Next.js** UI and thin orchestration.  
- **FastAPI** owns **financial API access**, **Pandas** feature work, and **ML inference** for short/long horizons via a small internal routing layer.  
- **Docker** standardizes the API runtime for local and cloud.  
- A **small versioned REST contract** keeps the frontend stable while models and data sources change underneath.

When you implement the repo, keep this document as the single source of truth for boundaries and evolve it when components or hosts change.
