#!/usr/bin/env python3
"""Deployment target, migration hazard & Stage 4 QA detector for MyDev Deploy (Stage 5).

Python 3.9+ stdlib only. Zero external dependencies.
Detects PaaS/container configs (Vercel, Cloudflare, Fly, Railway, Render,
Docker), GitHub Actions workflows, .env.example, destructive SQL statements
in pending migrations (DROP/RENAME), and upstream Stage 4 QA verdicts.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DEPLOY_FILES = [
    ("vercel.json", "Vercel"),
    ("wrangler.toml", "Cloudflare Workers/Pages"),
    ("wrangler.jsonc", "Cloudflare Workers/Pages"),
    ("fly.toml", "Fly.io"),
    ("railway.json", "Railway"),
    ("railway.toml", "Railway"),
    ("render.yaml", "Render"),
    ("Dockerfile", "Docker (Coolify/Dokploy/Container)"),
    ("docker-compose.yml", "Docker Compose"),
    ("compose.yaml", "Docker Compose"),
]

MIGRATION_DIRS = (
    "migrations",
    "prisma/migrations",
    "drizzle",
    "supabase/migrations",
    "alembic/versions",
)

DESTRUCTIVE_SQL_RE = re.compile(
    r"\b(DROP\s+TABLE|DROP\s+COLUMN|RENAME\s+COLUMN|RENAME\s+TO|TRUNCATE\s+TABLE)\b",
    re.IGNORECASE,
)

QA_VERDICT_RE = re.compile(
    r"release\s+verdict\*?\*?\s*:\*?\*?\s*`?(GO_FOR_DEPLOY|BLOCKED)`?",
    re.IGNORECASE,
)


def detect_deploy_target(workspace: Path) -> dict[str, Any]:
    root = workspace.resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Workspace path does not exist or is not a directory: {root}")

    detected_targets = [
        {"file": rel, "platform": label}
        for rel, label in DEPLOY_FILES
        if (root / rel).is_file()
    ]

    workflows: list[str] = []
    wf_dir = root / ".github" / "workflows"
    if wf_dir.is_dir():
        for wf in sorted(wf_dir.glob("*.y*ml")):
            workflows.append(wf.relative_to(root).as_posix())

    migration_files: list[str] = []
    destructive_warnings: list[dict[str, str]] = []
    for rel_dir in MIGRATION_DIRS:
        mdir = root / rel_dir
        if not mdir.is_dir():
            continue
        for mf in sorted(mdir.rglob("*")):
            if mf.is_file() and mf.suffix.lower() in (".sql", ".py", ".ts", ".js"):
                rel_path = mf.relative_to(root).as_posix()
                migration_files.append(rel_path)
                content = mf.read_text(encoding="utf-8", errors="replace")
                for match in DESTRUCTIVE_SQL_RE.finditer(content):
                    destructive_warnings.append(
                        {"file": rel_path, "statement": match.group(1).upper()}
                    )

    stage4_qa: list[dict[str, str]] = []
    test_root = root / "docs" / "04-test"
    if test_root.is_dir():
        for folder in sorted(test_root.iterdir()):
            if not folder.is_dir():
                continue
            qa_file = folder / "QA_REPORT.md"
            verdict = "MISSING"
            if qa_file.is_file():
                m = QA_VERDICT_RE.search(qa_file.read_text(encoding="utf-8", errors="replace"))
                verdict = m.group(1).upper() if m else "UNKNOWN"
            stage4_qa.append(
                {
                    "path": folder.relative_to(root).as_posix(),
                    "qa_verdict": verdict,
                    "has_handoff": "yes" if (folder / "HANDOFF.md").is_file() else "no",
                }
            )

    return {
        "workspace": str(root),
        "detected_targets": detected_targets,
        "github_workflows": workflows,
        "has_env_example": (root / ".env.example").is_file(),
        "has_gitignore": (root / ".gitignore").is_file(),
        "migration_files_count": len(migration_files),
        "destructive_migration_warnings": destructive_warnings,
        "upstream_stage4_qa": stage4_qa,
    }


def format_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Stage 5 Deploy Target & Safety Scan",
        f"- **Workspace:** `{data['workspace']}`",
        "- **Detected Deploy Targets:** "
        + (", ".join(f"{t['platform']} (`{t['file']}`)" for t in data["detected_targets"]) or "None yet"),
        "- **GitHub Actions Workflows:** "
        + (", ".join(f"`{w}`" for w in data["github_workflows"]) or "None"),
        f"- **`.env.example` Present:** `{'yes' if data['has_env_example'] else 'no'}`",
        f"- **Migration Files Found:** `{data['migration_files_count']}`",
    ]

    if data["destructive_migration_warnings"]:
        lines.append("\n## Destructive Migration Warnings (Expand & Contract Audit Required)")
        for w in data["destructive_migration_warnings"]:
            lines.append(f"- `{w['file']}` contains `{w['statement']}`")

    lines.append("\n## Upstream Stage 4 QA (`docs/04-test/`)")
    if not data["upstream_stage4_qa"]:
        lines.append("- None detected")
    else:
        for item in data["upstream_stage4_qa"]:
            lines.append(
                f"- `{item['path']}` -> Verdict: `{item['qa_verdict']}` (HANDOFF: `{item['has_handoff']}`)"
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Detect deployment targets and migration hazards for MyDev Deploy.")
    parser.add_argument("path", nargs="?", default=".", help="Workspace root directory (default: .)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Output format")
    args = parser.parse_args(argv)

    try:
        result = detect_deploy_target(Path(args.path))
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(format_markdown(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
