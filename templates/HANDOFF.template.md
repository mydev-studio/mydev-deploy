# HANDOFF: Stage 5 (`mydev-deploy`) → Stage 6 (`mydev-ops`)

- **Slug:** `<slug>`
- **Release Version:** `<e.g., v1.0.0>`
- **Live Production Target:** `<https://... | package@1.0.0>`
- **Release Status:** `LIVE_VERIFIED`
- **Quality Gate (`validate_deploy.py`):** `PASS`

---

## 1. Source-of-Truth Deployment Artifacts
Stage 6 (`mydev-ops`) MUST monitor, maintain, and iterate using these locked references:
1. `docs/05-deploy/<slug>/DEPLOY_RUNBOOK.md` *(Hosting, CI/CD, env var names, migration & 1-cmd Rollback)*
2. `docs/05-deploy/<slug>/RELEASE_REPORT.md` *(Live URL, SemVer tag, baseline smoke test proof)*
3. `docs/01-plan/<slug>/PRD.md` *(30-day Success Metrics & Icebox V2+ backlog)*

## 2. Live Operations Baseline for Stage 6 (`mydev-ops`)
- **Health Endpoint:** `<https://.../api/health>`
- **Error Tracking Dashboard / MCP:** `<Sentry project / Logtail>`
- **Uptime Monitor:** `<Better Stack / UptimeRobot>`
- **Dependency Automation Target:** `<Dependabot / Renovate enabled on main>`
- **Instant Rollback Command:** `<exact rollback command from DEPLOY_RUNBOOK.md>`

## 3. Expected Next Stage Focus (`docs/06-ops/<slug>/`)
- Production incident triage & postmortem log (when alerts fire)
- Automated dependency updates & maintenance cadence
- Real user feedback collection, analytics/retention review against `PRD.md` Success Metrics
- Build–Measure–Learn cycle decision (`PERSIST` / `ITERATE` -> Stage 1 Delta Spec / `PIVOT` / `SUNSET`)
