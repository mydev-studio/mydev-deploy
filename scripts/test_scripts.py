#!/usr/bin/env python3
"""Unit tests for MyDev Deploy scripts (detect_deploy_target.py & validate_deploy.py)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from detect_deploy_target import detect_deploy_target, format_markdown
from validate_deploy import validate_deploy_dir


def _write_valid_deploy(deploy_dir: Path) -> None:
    (deploy_dir / "DEPLOY_RUNBOOK.md").write_text(
        """# DEPLOY RUNBOOK: Solo Invoice Tracker

- **Slug:** `invoice-tracker`
- **Hosting Target:** Vercel

## 1. Environment Variables & Secrets Checklist
- `DATABASE_URL` (Prod)
- `SENTRY_DSN` (Prod)

## 2. Database Migration & Backup Plan
- Expand & Contract additive migration verified; automated daily snapshot enabled.

## 3. Pre-Launch Observability & Health Wire-Up
- `GET /api/health` pings Postgres SELECT 1; Sentry release tag configured.

## 4. Instant Rollback Procedure
- Run `vercel rollback` to promote prior immutable production deployment.
""",
        encoding="utf-8",
    )

    (deploy_dir / "RELEASE_REPORT.md").write_text(
        """# RELEASE REPORT: Solo Invoice Tracker

- **Release Version / Tag:** `v1.0.0`
- **Deployed Commit:** `a1b2c3d`
- **Live Production URL:** `https://invoices.example.com`
- **Human Launch Gate Approved:** `YES`
- **Release Status:** `LIVE_VERIFIED`

## 2. Fresh Post-Deploy Production Smoke Test Results
- `SMK-01`: `GET https://invoices.example.com/api/health` -> `PASS (200 OK)`
- `SMK-02`: Root page render -> `PASS (200 OK)`
""",
        encoding="utf-8",
    )

    (deploy_dir / "HANDOFF.md").write_text(
        """# HANDOFF: Stage 5 -> Stage 6 (`mydev-ops`)

See `DEPLOY_RUNBOOK.md` and `RELEASE_REPORT.md` for live health endpoint, Sentry alerting, and instant rollback command in `docs/06-ops/invoice-tracker/`.
""",
        encoding="utf-8",
    )


class TestDetectDeployTarget(unittest.TestCase):
    def test_detects_vercel_workflow_destructive_sql_and_stage4_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "vercel.json").write_text("{}", encoding="utf-8")
            (root / ".env.example").write_text("DATABASE_URL=\n", encoding="utf-8")
            wf_dir = root / ".github" / "workflows"
            wf_dir.mkdir(parents=True)
            (wf_dir / "ci-deploy.yml").write_text("name: CI\n", encoding="utf-8")

            mig_dir = root / "migrations"
            mig_dir.mkdir()
            (mig_dir / "0002_cleanup.sql").write_text("ALTER TABLE users DROP COLUMN legacy_name;\n", encoding="utf-8")

            qa_dir = root / "docs" / "04-test" / "invoice-tracker"
            qa_dir.mkdir(parents=True)
            (qa_dir / "QA_REPORT.md").write_text("- **Release Verdict:** `GO_FOR_DEPLOY`\n", encoding="utf-8")
            (qa_dir / "HANDOFF.md").write_text("# Handoff\n", encoding="utf-8")

            res = detect_deploy_target(root)
            self.assertEqual(len(res["detected_targets"]), 1)
            self.assertEqual(res["detected_targets"][0]["platform"], "Vercel")
            self.assertEqual(len(res["destructive_migration_warnings"]), 1)
            self.assertEqual(res["destructive_migration_warnings"][0]["statement"], "DROP COLUMN")
            self.assertEqual(res["upstream_stage4_qa"][0]["qa_verdict"], "GO_FOR_DEPLOY")
            self.assertIn("DROP COLUMN", format_markdown(res))


class TestValidateDeploy(unittest.TestCase):
    def test_valid_deploy_with_stage4_go_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dep, tempfile.TemporaryDirectory() as tmp_test:
            dep_dir = Path(tmp_dep)
            test_dir = Path(tmp_test)
            _write_valid_deploy(dep_dir)
            (test_dir / "QA_REPORT.md").write_text("- **Release Verdict:** `GO_FOR_DEPLOY`\n", encoding="utf-8")

            res = validate_deploy_dir(dep_dir, test_dir=test_dir)
            self.assertEqual(res["status"], "PASS", res["errors"])
            self.assertEqual(res["metrics"]["release_status"], "LIVE_VERIFIED")
            self.assertEqual(res["metrics"]["secret_leaks_detected"], 0)

    def test_stage4_blocked_fails_deploy_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dep, tempfile.TemporaryDirectory() as tmp_test:
            dep_dir = Path(tmp_dep)
            test_dir = Path(tmp_test)
            _write_valid_deploy(dep_dir)
            (test_dir / "QA_REPORT.md").write_text("- **Release Verdict:** `BLOCKED`\n", encoding="utf-8")

            res = validate_deploy_dir(dep_dir, test_dir=test_dir)
            self.assertEqual(res["status"], "FAIL")
            self.assertTrue(any("GO_FOR_DEPLOY" in e for e in res["errors"]))

    def test_secret_leak_scanner_blocks_live_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dep:
            dep_dir = Path(tmp_dep)
            _write_valid_deploy(dep_dir)
            rb = (dep_dir / "DEPLOY_RUNBOOK.md").read_text(encoding="utf-8")
            fake_stripe = "sk_" + "live_" + "1234567890abcdef123456"
            fake_aws = "AKIA" + "IOSFODNN7EXAMPLE"
            (dep_dir / "DEPLOY_RUNBOOK.md").write_text(
                rb + f"\nSTRIPE={fake_stripe}\nAWS={fake_aws}\n",
                encoding="utf-8",
            )
            res = validate_deploy_dir(dep_dir)
            self.assertEqual(res["status"], "FAIL")
            self.assertEqual(res["metrics"]["secret_leaks_detected"], 2)

    def test_rolled_back_status_and_unapproved_gate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dep:
            dep_dir = Path(tmp_dep)
            _write_valid_deploy(dep_dir)
            rr = (dep_dir / "RELEASE_REPORT.md").read_text(encoding="utf-8")
            rr = rr.replace("`LIVE_VERIFIED`", "`ROLLED_BACK`").replace("`YES`", "`NO`")
            (dep_dir / "RELEASE_REPORT.md").write_text(rr, encoding="utf-8")

            res = validate_deploy_dir(dep_dir)
            self.assertEqual(res["status"], "FAIL")
            self.assertTrue(any("ROLLED_BACK" in e for e in res["errors"]))
            self.assertTrue(any("Human Launch Gate Approved: YES" in e for e in res["errors"]))


if __name__ == "__main__":
    unittest.main()
