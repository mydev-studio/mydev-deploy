---
name: safe-db-migration-release
description: >-
  Audits database migrations before production release using the Expand and
  Contract pattern. Blocks single-deploy destructive DROP/RENAME statements on
  live databases, verifies pre-migration backup automation, and enforces safe
  pre-traffic migration execution order.
---

# Safe DB Migration Release (`safe-db-migration-release`)

Database schema mistakes are the #1 cause of irreversible production outages for solo developers.

## Stateless Exemption
If `DATA_MODEL.md` is `N/A (Stateless)`, mark Migration Safety as **`N/A (Stateless)`** in `DEPLOY_RUNBOOK.md` and proceed.

## Mandatory Pre-Release Migration Audit
1. **Scan Every Pending Migration File:**
   - Flag and **BLOCK** any single-release destructive operations on existing live tables:
     - `DROP TABLE` / `DROP COLUMN`
     - `ALTER TABLE ... RENAME COLUMN` / `RENAME TABLE`
     - Adding `NOT NULL` column without a `DEFAULT` value on a populated table
     - Narrowing column types (`TEXT -> VARCHAR(20)`) without data check
2. **Enforce Expand & Contract for Breaking Changes:**
   - *Release 1 (Expand):* Add new nullable/defaulted column, deploy code writing both old & new fields.
   - *Backfill:* Populate existing rows safely in batches.
   - *Release 2 (Contract):* Switch reads to new column, then drop old column in a *subsequent* deploy after stability is confirmed.
3. **Backup & Execution Order Verification:**
   - Confirm automated daily backups (managed DB snapshot or S3/B2 backup) are active AND recommend a manual pre-release snapshot before running production migrations.
   - Configure migration execution as an atomic **pre-traffic release step** (never lazily inside random HTTP request handlers).
4. **Record Findings:** Save audit notes to `docs/05-deploy/<slug>/notes/01-migration-audit.md`.
