# DEPLOY RUNBOOK: <Project / Feature Title>

- **Slug:** `<slug>`
- **Upstream QA Verdict:** `GO_FOR_DEPLOY` (`docs/04-test/<slug>/QA_REPORT.md`)
- **Hosting Target:** `<Vercel | Cloudflare Pages/Workers | Railway | Render | Fly.io | Coolify/Dokploy | GitHub Release/npm/PyPI>`
- **CI/CD Workflow Path:** `<e.g., .github/workflows/ci-deploy.yml>`

---

## 1. Environment Variables & Secrets Checklist (Names Only — Zero Secret Values)
| Variable Name | Scope (`CI` / `Prod`) | Purpose | Set in Dashboard? |
| :--- | :---: | :--- | :---: |
| `DATABASE_URL` | `Prod` | Primary managed database connection string | `[ ]` |
| `AUTH_SECRET` | `Prod` | Session signing secret | `[ ]` |
| `SENTRY_DSN` | `Prod` | Runtime error tracking ingest endpoint | `[ ]` |

## 2. Database Migration & Backup Plan
- **Migration Mode:** `<Expand & Contract (Additive Safe) | Initial Schema | N/A (Stateless)>`
- **Pre-Migration Backup:** `<e.g., Automated daily snapshot + manual pre-release snapshot verified>`
- **Execution Order:** `<e.g., Run migration release command before routing live traffic>`

## 3. Pre-Launch Observability & Health Wire-Up
- **Health Endpoint:** `<e.g., GET /api/health (verifies app boot + DB SELECT 1)>`
- **Error Tracking:** `<e.g., Sentry DSN configured with release tag & source maps>`
- **Uptime Alerting:** `<e.g., Better Stack / UptimeRobot pinging /api/health every 1–5m -> Telegram/Discord/Email>`

## 4. Instant Rollback Procedure (Escape Hatch)
If post-deploy smoke tests fail or error rates spike within 15 minutes of launch:
1. **Trigger Rollback:** `<Exact 1-click PaaS action or 1-command CLI, e.g., vercel rollback <prev-url> / fly releases rollback / docker tag revert>`
2. **Database Safety Note:** `<Because migrations are additive Expand-only, previous app build remains compatible without destructive DB restore>`
3. **Verify Recovery:** Re-run `GET /api/health` -> `200 OK` and confirm Sentry error stream stops.
