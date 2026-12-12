---
name: launch-observability-wireup
description: >-
  Wires essential solo pre-launch observability before opening production to
  users: a real /health endpoint checking DB/dependency readiness, error
  tracking (Sentry/Logtail) with release tags, and external uptime alerting
  (Better Stack / UptimeRobot) routed to Discord/Telegram/Email.
---

# Pre-Launch Observability Wire-Up (`launch-observability-wireup`)

Errors must find the solo developer immediately — never wait for angry user emails.

## 3 Non-Negotiable Pre-Launch Signals
1. **Real `/health` Endpoint (Not Just Static `return "ok"`):**
   - Expose a lightweight `GET /api/health` (or `/healthz`) returning `200 OK` ONLY when the app boots AND critical dependencies respond (e.g., fast `SELECT 1` DB ping with short timeout).
   - Never leak stack traces, env values, or internal hostnames in the health response.
2. **Error Tracking Wired Before Day 1 (`Sentry` / `Logtail`):**
   - Configure runtime error capture for both server and client (if UI app) using `SENTRY_DSN` (or equivalent), tagged with the exact release version (`v1.0.0` / commit SHA) so stack traces map cleanly to source code.
   - Ensure PII/authorization headers are scrubbed before sending events.
3. **External Uptime Pinger:**
   - Document and verify a free-tier synthetic monitor (Better Stack, UptimeRobot, or Checkly) pinging the production `/health` endpoint every 1–5 minutes and alerting the solo developer directly (Telegram/Discord/Email) on 2 consecutive non-200 responses.
4. *(CLI / Library Exemption)*: For local CLI/OSS packages without a hosted server, document structured error exit codes + diagnostic `--version`/`--verbose` output and mark hosted uptime checks as `N/A (CLI/Library)`.
