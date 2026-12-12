#!/usr/bin/env python3
"""Automated Quality Gate validator for MyDev Deploy (Stage 5).

Python 3.9+ stdlib only. Zero external dependencies.
Validates Stage 5 deliverables (DEPLOY_RUNBOOK.md, RELEASE_REPORT.md,
HANDOFF.md), runs a built-in secret-leak regex scanner, verifies Stage 4
GO_FOR_DEPLOY prerequisite, confirms Human Launch Gate approval, live
post-deploy smoke test PASS, Instant Rollback procedure, and Stage 6 handoff.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_FILES = ("DEPLOY_RUNBOOK.md", "RELEASE_REPORT.md", "HANDOFF.md")

PLACEHOLDER_PATTERNS = [
    (re.compile(r"\bTBD\b"), "TBD placeholder"),
    (re.compile(r"\bTODO\b"), "TODO placeholder"),
    (re.compile(r"\bFIXME\b"), "FIXME placeholder"),
    (re.compile(r"lorem\s+ipsum", re.IGNORECASE), "Lorem ipsum placeholder"),
    (
        re.compile(r"<\s*(?:slug|Project / Feature Title|short-sha|prod-domain|prev-url|exact rollback command[^>]*|https://\.\.\.)>"),
        "Unfilled template angle-bracket placeholder",
    ),
    (re.compile(r"\[\s*(?:insert|isi di sini|placeholder)[^\]]*\]", re.IGNORECASE), "Unfilled bracket placeholder"),
]

SECRET_LEAK_PATTERNS = [
    (re.compile(r"\bsk_live_[0-9a-zA-Z]{16,}\b"), "Live Stripe secret key (sk_live_...)"),
    (re.compile(r"\bgh[pousr]_[0-9a-zA-Z]{20,}\b"), "GitHub personal/OAuth token (gh*_)"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS Access Key ID (AKIA...)"),
    (re.compile(r"-----BEGIN\s+(?:RSA\s+|EC\s+|OPENSSH\s+)?PRIVATE\s+KEY-----"), "Private cryptographic key"),
    (re.compile(r"\bxox[baprs]-[0-9a-zA-Z-]{10,}\b"), "Slack token (xox...)"),
]

FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
SMOKE_PASS_RE = re.compile(r"(?:PASS\s*\(\s*200|200\s*OK|\bPASS\b)", re.IGNORECASE)


def strip_code_blocks(text: str) -> str:
    return FENCED_CODE_RE.sub("", text)


def validate_deploy_dir(deploy_dir: Path, test_dir: Path | None = None) -> dict[str, Any]:
    deploy_dir = deploy_dir.resolve()
    errors: list[str] = []
    warnings: list[str] = []

    if not deploy_dir.exists() or not deploy_dir.is_dir():
        return {
            "status": "FAIL",
            "deploy_dir": str(deploy_dir),
            "errors": [f"Deploy directory does not exist: {deploy_dir}"],
            "warnings": [],
            "metrics": {},
        }

    # 1. Required files check
    contents: dict[str, str] = {}
    for filename in REQUIRED_FILES:
        fpath = deploy_dir / filename
        if not fpath.is_file():
            errors.append(f"Missing required artifact: {filename}")
        else:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            if not text.strip():
                errors.append(f"Artifact is empty: {filename}")
            contents[filename] = text

    # 2. Placeholder check & Built-in Secret Leak Scan across ALL Stage 5 artifacts
    secret_hits = 0
    for filename, text in contents.items():
        clean = strip_code_blocks(text)
        for pattern, label in PLACEHOLDER_PATTERNS:
            if pattern.search(clean):
                errors.append(f"{filename}: contains unresolved {label}")
        for sec_pattern, sec_label in SECRET_LEAK_PATTERNS:
            if sec_pattern.search(text):
                secret_hits += 1
                errors.append(f"{filename}: SECRET LEAK DETECTED — {sec_label}")

    # 3. Cross-stage prerequisite check against Stage 4 QA_REPORT.md
    if test_dir is not None:
        qa_file = test_dir.resolve() / "QA_REPORT.md"
        if not qa_file.is_file():
            errors.append(f"Stage 4 QA_REPORT.md not found at {qa_file}")
        else:
            qa_text = qa_file.read_text(encoding="utf-8", errors="replace")
            m = re.search(
                r"release\s+verdict\*?\*?\s*:\*?\*?\s*`?(GO_FOR_DEPLOY|BLOCKED)`?",
                qa_text,
                re.IGNORECASE,
            )
            if not m or m.group(1).upper() != "GO_FOR_DEPLOY":
                errors.append("Stage 4 QA_REPORT.md does not show 'Release Verdict: GO_FOR_DEPLOY'")

    # 4. DEPLOY_RUNBOOK.md checks
    if "DEPLOY_RUNBOOK.md" in contents:
        rb = contents["DEPLOY_RUNBOOK.md"]
        rb_lower = rb.lower()
        if "rollback" not in rb_lower:
            errors.append("DEPLOY_RUNBOOK.md: missing Instant Rollback Procedure")
        if "environment variables" not in rb_lower and "secrets" not in rb_lower:
            errors.append("DEPLOY_RUNBOOK.md: missing Environment Variables / Secrets checklist")
        if "health" not in rb_lower and "observability" not in rb_lower:
            errors.append("DEPLOY_RUNBOOK.md: missing Pre-Launch Observability / Health check section")
        if "migration" not in rb_lower and "stateless" not in rb_lower:
            errors.append("DEPLOY_RUNBOOK.md: missing Database Migration & Backup plan (or N/A Stateless)")

    # 5. RELEASE_REPORT.md checks
    release_status = "UNKNOWN"
    if "RELEASE_REPORT.md" in contents:
        rr = contents["RELEASE_REPORT.md"]
        rr_lower = rr.lower()

        gate_match = re.search(
            r"human\s+launch\s+gate\s+approved\*?\*?\s*:\*?\*?\s*`?(YES|NO)`?",
            rr,
            re.IGNORECASE,
        )
        if not gate_match or gate_match.group(1).upper() != "YES":
            errors.append("RELEASE_REPORT.md: missing 'Human Launch Gate Approved: YES'")

        status_match = re.search(
            r"release\s+status\*?\*?\s*:\*?\*?\s*`?(LIVE_VERIFIED|ROLLED_BACK|FAILED)`?",
            rr,
            re.IGNORECASE,
        )
        if not status_match:
            errors.append("RELEASE_REPORT.md: missing explicit 'Release Status: LIVE_VERIFIED'")
        else:
            release_status = status_match.group(1).upper()
            if release_status != "LIVE_VERIFIED":
                errors.append(
                    f"RELEASE_REPORT.md: Release Status is '{release_status}' (must be LIVE_VERIFIED to hand off to Stage 6)"
                )

        if "smoke test" not in rr_lower and "smk-" not in rr_lower:
            errors.append("RELEASE_REPORT.md: missing Post-Deploy Production Smoke Test results")
        elif not SMOKE_PASS_RE.search(rr):
            errors.append("RELEASE_REPORT.md: no PASS / 200 OK smoke test evidence recorded")

    # 6. HANDOFF.md checks
    if "HANDOFF.md" in contents:
        handoff = contents["HANDOFF.md"]
        handoff_lower = handoff.lower()
        for ref in ("DEPLOY_RUNBOOK.md", "RELEASE_REPORT.md"):
            if ref not in handoff:
                errors.append(f"HANDOFF.md: missing reference to {ref}")
        if "rollback" not in handoff_lower:
            errors.append("HANDOFF.md: missing Rollback reference for Stage 6")
        if "mydev-ops" not in handoff_lower and "06-ops" not in handoff_lower:
            errors.append("HANDOFF.md: missing target handoff reference to Stage 6 (mydev-ops / 06-ops)")

    metrics = {
        "release_status": release_status,
        "secret_leaks_detected": secret_hits,
    }

    return {
        "status": "PASS" if not errors else "FAIL",
        "deploy_dir": str(deploy_dir),
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Stage 5 deploy artifacts for MyDev Deploy.")
    parser.add_argument("deploy_dir", help="Path to docs/05-deploy/<slug> directory")
    parser.add_argument("--test-dir", default=None, help="Optional path to Stage 4 docs/04-test/<slug> for GO_FOR_DEPLOY verification")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args(argv)

    result = validate_deploy_dir(
        Path(args.deploy_dir),
        test_dir=Path(args.test_dir) if args.test_dir else None,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"STATUS: {result['status']} ({result['deploy_dir']})")
        if result["metrics"]:
            m = result["metrics"]
            print(
                f"METRICS: release_status={m['release_status']} | secret_leaks={m['secret_leaks_detected']}"
            )
        if result["errors"]:
            print("\nERRORS:")
            for err in result["errors"]:
                print(f"  - {err}")
        if result["warnings"]:
            print("\nWARNINGS:")
            for warn in result["warnings"]:
                print(f"  - {warn}")

    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
