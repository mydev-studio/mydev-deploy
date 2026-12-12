---
name: human-prod-gate
description: >-
  Non-negotiable production safety gate for Stage 5. Blocks any autonomous
  production deployment, live DB migration, DNS cutover, or release tag push
  until Stage 4 GO_FOR_DEPLOY is verified, migration/secret audits pass, and
  the human explicitly confirms launch via ask_question.
---

# Human Production Launch Gate (`human-prod-gate`)

AI agents must NEVER push unreviewed changes directly into live production or mutate production databases without an explicit human green light.

## Mandatory Pre-Flight Checklist (Must All Pass Before Asking)
1. **Stage 4 Verdict Verified:** `docs/04-test/<slug>/QA_REPORT.md` shows `Release Verdict: GO_FOR_DEPLOY` and `Open P0/P1 Blockers: 0` *(unless user explicitly declared an emergency hotfix override)*.
2. **Migration Audit Verified:** `notes/01-migration-audit.md` confirms zero unapproved destructive 1-step `DROP`/`RENAME` operations and active DB backups.
3. **Secret Hygiene Verified:** `.env.example` synced, zero secrets in tracked files or runbooks, and human confirms required env vars are set in the production dashboard.
4. **Rollback Command Ready:** `DEPLOY_RUNBOOK.md` contains the exact 1-click/1-command rollback steps.

## Gate Presentation (Always Use `ask_question`)
Present a concise 5-line launch brief:
- Target Platform & Production URL/Package
- Release Version (`vX.Y.Z`) & Commit SHA
- Pending DB Migrations (count + Expand-safe status)
- Pre-Flight Audits (`QA: GO_FOR_DEPLOY`, `Secrets: 0 leaks`, `Rollback: Ready`)

Then prompt via `ask_question`:
- **Approve Production Deploy Now**
- **Deploy to Preview / Staging Only First**
- **Hold / Abort Launch**

Only proceed to Phase 4 live deployment upon explicit human approval.
