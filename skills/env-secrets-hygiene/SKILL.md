---
name: env-secrets-hygiene
description: >-
  Audits environment variables and secrets before launch. Syncs .env.example
  with every referenced env var (names only, zero real values), confirms .env*
  is gitignored, verifies external webhook production URLs, and generates a
  clear checklist of secrets for the human to enter in PaaS/GitHub dashboards.
---

# Env & Secrets Hygiene (`env-secrets-hygiene`)

Missing env vars cause 50% of first-time production crashes; leaked secrets cause catastrophic breaches.

## Protocol
1. **Enumerate Every Required Variable:** Scan codebase config/env loaders (`process.env.*`, `os.environ`, `os.Getenv`, Zod/Pydantic env schemas) and Stage 4 `HANDOFF.md` to build the complete list of required `CI` and `Prod` env vars.
2. **Sync `.env.example` (Names & Safe Dummy Shapes Only):**
   - Update `.env.example` so every required variable is documented with a clearly fake placeholder (e.g., `DATABASE_URL=postgresql://user:password@localhost:5432/app`).
   - **NEVER** put real production credentials, live keys, or personal tokens in `.env.example` or docs.
3. **Verify `.gitignore` & Tracked Files:** Confirm `.env`, `.env.local`, `.env.production`, and `*.pem`/`*.key` are ignored by Git and NOT tracked (`git ls-files`).
4. **Separate Production From Staging/Test Keys:** Explicitly verify payment/auth/webhook keys are switched to live/production mode (e.g., Stripe live webhook endpoint pointing to the production domain, OAuth redirect URIs updated).
5. **Human Dashboard Checklist:** List exact variable names and target dashboards (Vercel/Cloudflare/Railway/GitHub Actions Secrets) inside `DEPLOY_RUNBOOK.md` so the human sets secrets directly without pasting them into chat.
