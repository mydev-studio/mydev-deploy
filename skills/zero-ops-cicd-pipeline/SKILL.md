---
name: zero-ops-cicd-pipeline
description: >-
  Scaffolds a lean, single-file GitHub Actions CI/CD workflow
  (.github/workflows/ci-deploy.yml) wired directly to Stage 4's verified test
  and security commands—blocking broken PRs while auto-deploying main without
  enterprise YAML bloat.
---

# Zero-Ops CI/CD Pipeline (`zero-ops-cicd-pipeline`)

A solo developer's CI/CD pipeline must protect production in under 5 minutes without becoming a second full-time job.

## Pipeline Architecture (Single File: `.github/workflows/ci-deploy.yml`)
1. **Job 1 — `verify` (Runs on every PR & push to `main`):**
   - Checkout + runtime setup with built-in dependency caching (`actions/setup-node` / `setup-python` / `setup-go` with `cache:`).
   - Exact **Pre-Merge CI command** from `docs/04-test/<slug>/HANDOFF.md` (lint + typecheck + unit/integration tests).
   - Lightweight dependency audit (non-flaky high/critical gate).
2. **Job 2 — `e2e-smoke` *(Optional on PR / Required before Prod deploy if UI E2E exists)*:**
   - Run Tier-1 Critical-Path E2E (`< 2 min`) against ephemeral build/preview.
3. **Job 3 — `deploy-production` (Runs ONLY on `main` after `verify` succeeds):**
   - Concurrency group (`cancel-in-progress: false` for prod so deploys never corrupt mid-flight).
   - Minimal least-privilege `permissions:` block.
   - Calls PaaS CLI/action (`vercel`, `wrangler-action`, `flyctl`, Railway/Render hook, or container push) using GitHub Secrets (`${{ secrets.* }}` — NEVER hardcoded tokens).
4. **Job 4 — `post-deploy-smoke`:**
   - Curled `/health` check with retry loop verifying HTTP `200` after deploy completes.

## Solo Guardrails
- Keep the entire pipeline readable in `< 100` lines.
- Pin major action versions (`actions/checkout@v4`, etc.).
- Never commit secrets or print secret env vars in workflow logs.
