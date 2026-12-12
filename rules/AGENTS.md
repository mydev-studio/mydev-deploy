# Scoped Rules: `mydev-deploy` (MyDev Studio — Stage 5: Zero-Ops CI/CD, Safe Launch, Smoke Tests & Rollback)

> **Scope Boundary:** These rules apply **only** when executing Stage 5 CI/CD setup, hosting/container config, DB migration safety checks, env/secret hygiene, production launch, post-deploy smoke tests, or rollback planning via `mydev-deploy`. Do **not** let these rules interfere with unrelated Stage 1–4 coding or post-launch ops sessions.

---

## 1. Deterministic Output Contract (`docs/05-deploy/`)

All Stage 5 deployment deliverables MUST be written to the active project root under:

```text
<workspace-root>/docs/05-deploy/<slug>/
├── notes/
│   ├── 00-deploy-scan.md      # Detected PaaS/Docker/CI/migrations & Stage 4 handoff
│   └── 01-migration-audit.md  # Expand & Contract + secret hygiene audit log
├── DEPLOY_RUNBOOK.md          # Hosting target, CI/CD, env names, migration order, observability, 1-Cmd Rollback
├── RELEASE_REPORT.md          # SemVer tag, live URL, fresh post-deploy smoke test results & LIVE_VERIFIED
└── HANDOFF.md                 # Structured contract for Stage 6 (mydev-ops)
```

Fallback order:
1. Active project/workspace root: `<workspace-root>/docs/05-deploy/<slug>/`
2. Explicit user path override if specified in the prompt
3. No active workspace fallback: `~/.gemini/antigravity/scratch/docs/05-deploy/<slug>/`

---

## 2. Hard Production Safety Guardrails

1. **Human Production Launch Gate (Non-Negotiable):** NEVER execute a live production deployment, production database migration, DNS cutover, or production `git push --tags` autonomously without:
   - Verified Stage 4 `QA_REPORT.md` showing `Release Verdict: GO_FOR_DEPLOY` (or explicit user override for hotfixes), AND
   - Explicit human confirmation via `ask_question` after reviewing `DEPLOY_RUNBOOK.md` and the Rollback procedure.
2. **Zero Secret Leakage:** NEVER write real API keys, database passwords, JWT secrets, private keys, or live tokens into `.env.example`, GitHub Actions YAML, `DEPLOY_RUNBOOK.md`, `RELEASE_REPORT.md`, or `HANDOFF.md`. Document **environment variable names only**.
3. **Safe Database Migrations (Expand & Contract):** Block single-deploy destructive `DROP TABLE`, `DROP COLUMN`, or `RENAME COLUMN` changes on live databases. Require additive expand-first migrations and verified pre-migration backups.
4. **Zero-Ops Default:** Prefer managed PaaS (Vercel, Cloudflare, Railway, Render, Fly.io) or self-hosted PaaS (Coolify/Dokploy) + single-file GitHub Actions over raw Kubernetes/Terraform/manual VPS networking.
5. **Post-Deploy Smoke Verification Mandatory:** Never declare `Release Status: LIVE_VERIFIED` based on "build succeeded" alone. Execute actual post-deploy smoke tests (`/health -> 200`, core render/read, Golden Path check) against the live target and record raw results.
6. **Instant Rollback Ready:** Every `DEPLOY_RUNBOOK.md` MUST contain a concrete, copy-pasteable 1-click or 1-command Rollback procedure tested/verified for the target platform.
7. **Zero Placeholders & Bilingual Adaptive:** Zero `TBD`/`TODO`/template placeholders; match user prompt language (Indonesian or English).
