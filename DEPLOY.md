# Deploy for interviews (live demo URL)

Host the **UI on Vercel** (free) and the **API on Render** (free). Total cost: $0 for demos.

```
https://your-app.vercel.app  →  https://your-api.onrender.com
```

---

## Before you deploy

### 1. One Git repo on GitHub

Vercel and Render deploy from GitHub. Use **one repo** at the project root (`Stock Prediction ML/`), not only the `web/` folder.

If `web/` has its own `.git` folder, remove it so everything is one repo:

```bash
cd "/Users/z/Projects/Stock Prediction ML"
rm -rf web/.git
git init
git add .
git commit -m "Stock prediction ML demo"
```

Create a repo on GitHub and push:

```bash
git remote add origin https://github.com/YOUR_USER/stock-prediction-ml.git
git branch -M main
git push -u origin main
```

---

## Step 1 — Deploy the API (Render)

1. Go to [render.com](https://render.com) → sign up → **New** → **Web Service**.
2. Connect your GitHub repo.
3. Settings:
   - **Name:** `stock-prediction-api` (or any name)
   - **Root directory:** leave blank (repo root)
   - **Runtime:** **Docker**
   - **Dockerfile path:** `api/Dockerfile`
   - **Docker build context:** `api`
   - **Instance type:** Free

4. **Environment variables** (Environment → Add):

   | Key | Value |
   |-----|--------|
   | `MARKET_DATA_PROVIDER` | `auto` |
   | `MARKET_DATA_FALLBACK_TO_MOCK` | `true` |
   | `CORS_ORIGINS` | `https://YOUR-APP.vercel.app` (fill in after Vercel step, or use a placeholder and update) |
   | `CORS_ORIGIN_REGEX` | `https://.*\.vercel\.app` |

5. **Create Web Service**. Wait for deploy. Copy the URL, e.g.  
   `https://stock-prediction-api.onrender.com`

6. Test: open `https://YOUR-API.onrender.com/health` → should show `{"status":"ok"}`.

**Free tier note:** Render sleeps after ~15 minutes idle. The **first request** after sleep can take 30–60 seconds. For interviews, open the API health URL in a tab **2 minutes before** the call to wake it up.

**Alternative:** [Railway](https://railway.app) or [Fly.io](https://fly.io) with the same Docker image — same env vars.

---

## Step 2 — Deploy the UI (Vercel)

1. Go to [vercel.com](https://vercel.com) → sign up → **Add New** → **Project**.
2. Import the same GitHub repo.
3. Settings:
   - **Root Directory:** `web` (click Edit → set to `web`)
   - **Framework Preset:** Next.js (auto-detected)

4. **Environment variables:**

   | Key | Value |
   |-----|--------|
   | `NEXT_PUBLIC_API_BASE_URL` | `https://YOUR-API.onrender.com` (no trailing slash) |

5. **Deploy**. Copy your URL, e.g. `https://stock-prediction-ml.vercel.app`

6. Go back to **Render** → update `CORS_ORIGINS` to include your exact Vercel URL (if you used a placeholder). Redeploy API if needed.

7. Open your Vercel URL → **Load chart** (try `AAPL`) → **Run prediction**.

---

## Step 3 — Quick demo script (interviews)

1. Open the Vercel URL (bookmark it).
2. Optional: wake API → visit `https://YOUR-API.onrender.com/health` first.
3. Symbol **AAPL**, last ~3 months, **Load chart** → point out **Live · Yahoo Finance**.
4. **Run prediction** → explain FastAPI + Pandas baseline, not financial advice.
5. If Yahoo is slow, mention **mock fallback** so the UI still works.

One-liner for resume/LinkedIn:

> Live demo: https://your-app.vercel.app

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Chart loads forever | API is waking up — hit `/health` on Render, retry. |
| CORS error in browser | Set `CORS_ORIGINS` to your exact Vercel URL; keep `CORS_ORIGIN_REGEX` for previews. |
| “Mock API active” on site | `NEXT_PUBLIC_API_BASE_URL` missing on Vercel → add env var → **Redeploy**. |
| 502 from API | Check Render logs; ensure Docker build succeeded. |
| Yahoo fails in cloud | Fallback mock still works; `MARKET_DATA_FALLBACK_TO_MOCK=true` is on by default. |

---

## Optional upgrades

- **Custom domain** on Vercel (Settings → Domains).
- **Paid Render** instance — no cold start for important demos.
- **Alpha Vantage** key on Render if Yahoo is flaky in your region.

Local development: [SETUP.md](./SETUP.md).
