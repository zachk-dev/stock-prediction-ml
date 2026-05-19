Demo





https://github.com/user-attachments/assets/08fe95aa-c1c8-48ea-a0eb-f13903a62736














# Stock Prediction ML

Full-stack demo: **Next.js** UI, **FastAPI** API, **Yahoo Finance** data (with mock fallback), baseline **Pandas** “predictions” for experimentation.

| Doc | Purpose |
|-----|---------|
| [SETUP.md](./SETUP.md) | Run locally (two terminals) |
| [DEPLOY.md](./DEPLOY.md) | **Go live for interviews** (Vercel + Render) |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System design |

## Quick local run

```bash
# Terminal 1 — API
cd api && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2 — UI
cd web && echo 'NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000' > .env.local
npm install && npm run dev
```

Open http://localhost:3000

## Live demo

See **[DEPLOY.md](./DEPLOY.md)** — deploy API to Render, UI to Vercel, share one public URL.

Not financial advice; for portfolio and learning only.
