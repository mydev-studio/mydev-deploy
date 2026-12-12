---
name: post-deploy-smoke-rollback
description: >-
  Executes live Post-Deploy Production Smoke Tests immediately after launch,
  verifies zero initial error spikes, tags the SemVer release (v1.0.0), and
  maintains a verified 1-click/1-command Instant Rollback procedure in
  DEPLOY_RUNBOOK.md + RELEASE_REPORT.md + HANDOFF.md for Stage 6 (mydev-ops).
---

# Post-Deploy Smoke Tests & Instant Rollback (`post-deploy-smoke-rollback`)

A deploy is NOT complete when CI prints *"Deployed"* — it is complete only when production passes live smoke verification and has a verified escape hatch.

## Step 1: Execute Production Smoke Tests (Immediately After Live)
Run every smoke check declared in `docs/04-test/<slug>/HANDOFF.md`:
1. **`SMK-01` Health & Dependency Check:** `GET https://<prod-domain>/api/health` → confirm HTTP `200 OK` and clean response time.
2. **`SMK-02` Primary Entry / Render Check:** Load root/login route (or install/run published CLI package) → confirm HTTP `200`, valid TLS/HTTPS, `0` console errors, `0` 5xx asset errors.
3. **`SMK-03` Golden Path Sanity Check:** Using a dedicated non-customer test account (cleaning up test records afterward), verify the core value loop works end-to-end on production.
4. **First-10-Minute Error Check:** Check Sentry (or Sentry MCP / PaaS runtime logs) for unhandled exceptions or spike in 5xx responses.

## Step 2: Rollback Trigger Protocol
If ANY smoke check fails or unhandled 5xx errors appear:
1. **DO NOT panic-debug on broken production.** Immediately invoke or present the exact **Instant Rollback** command from `DEPLOY_RUNBOOK.md` (`vercel rollback`, `fly releases rollback`, Coolify/Render/Railway previous release, or container tag revert).
2. Confirm `/health` returns `200 OK` on the rolled-back version.
3. Record `Release Status: ROLLED_BACK` in `RELEASE_REPORT.md` and hand back to Stage 3/4 for root-cause fix.

## Step 3: Release Tag & Stage 6 Handoff (On Smoke PASS)
- Create/confirm SemVer release tag (e.g., `v1.0.0`).
- Write `docs/05-deploy/<slug>/RELEASE_REPORT.md` (`Release Status: LIVE_VERIFIED`) and `docs/05-deploy/<slug>/HANDOFF.md` for **Stage 6 (`mydev-ops`)**.
