# MyDev Deploy (`mydev-deploy`)

> **Part of [MyDev Studio](https://github.com/mydev-studio)** — 6 Modular AI Agent Plugins for Solo Software Developers.

`mydev-deploy` adalah plugin **Tahap 5 (Zero-Ops CI/CD, PaaS/Container/SemVer Shipper, Safe DB Migrations, Env & Secrets Hygiene, Pre-Launch Observability, Human Production Gate & Post-Deploy Smoke + Rollback)** untuk **Antigravity** dan **Claude Code** (`plugin.json` + `.claude-plugin/plugin.json`).

Membaca hasil **`docs/04-test/<slug>/`** (`GO_FOR_DEPLOY`), menyiapkan rilis produksi paling minim *ops*, mewajibkan **persetujuan manusia** sebelum deploy ke produksi, memverifikasi *smoke test* secara langsung, lalu menyerahkan **`docs/05-deploy/<slug>/HANDOFF.md`** ke **Tahap 6 (`mydev-ops`)**.

---

## Fitur Utama

- **Zero-Ops CI/CD (`zero-ops-cicd-pipeline`):** 1 file `.github/workflows/ci-deploy.yml` ramping yang mengambil langsung command verifikasi dari Stage 4.
- **PaaS, Container & Package Shipper (`paas-container-shipper`):** Mendukung Vercel, Cloudflare Workers/Pages, Railway/Render/Fly.io, multi-stage `Dockerfile` untuk Coolify/Dokploy, serta SemVer GitHub Releases/npm/PyPI.
- **Safe DB Migrations (`safe-db-migration-release`):** Mendeteksi & memblokir migrasi destruktif 1-langkah (`DROP`/`RENAME`), mewajibkan pola **Expand & Contract** + backup pre-migrasi.
- **Env & Secrets Hygiene (`env-secrets-hygiene`):** Sinkronisasi `.env.example` tanpa nilai rahasia + built-in **Secret Leak Scanner** di `validate_deploy.py`.
- **Pre-Launch Observability (`launch-observability-wireup`):** Endpoint `/health` (cek DB nyata), error tracking (**Sentry**), & uptime alert sebelum launch.
- **Mandatory Human Production Launch Gate (`human-prod-gate`):** Melarang deploy/migrasi produksi tanpa izin eksplisit user.
- **Post-Deploy Smoke Tests & Instant Rollback (`post-deploy-smoke-rollback`):** Verifikasi live `/health -> 200`, render utama, Golden Path, SemVer tag (`v1.0.0`), dan 1-command Rollback Runbook.

---

## Struktur Komponen

### 1. 8 Skills Modular (`skills/`)
1. **`deploy-orchestrator`** *(Entry Point Utama)* — Menjalankan 6 fase penuh dari `GO_FOR_DEPLOY` hingga `LIVE_VERIFIED`.
2. **`zero-ops-cicd-pipeline`** — 1-file GitHub Actions CI/CD ramping.
3. **`paas-container-shipper`** — Konfigurasi PaaS/Edge/multi-stage Docker/OSS release.
4. **`safe-db-migration-release`** — Audit *Expand & Contract* + keamanan backup.
5. **`env-secrets-hygiene`** — `.env.example`, cek `.gitignore`, & checklist secret dashboard.
6. **`launch-observability-wireup`** — `/health`, Sentry, & uptime pinger pra-launch.
7. **`post-deploy-smoke-rollback`** — Eksekusi smoke test produksi, SemVer tag, & Rollback Runbook.
8. **`human-prod-gate`** — Hard safety gate persetujuan manusia sebelum deploy produksi.

### 2. 3 Subagents Spesialis (`agents/`)
- **`release-engineer`** *(Maker)* — Scaffold CI/CD, PaaS/Docker, `.env.example`, `/health`, & observability.
- **`migration-secret-auditor`** *(Checker)* — Audit migrasi destruktif & scan secret leak + tulis `DEPLOY_RUNBOOK.md`.
- **`smoke-rollback-verifier`** *(Verifier)* — Jalankan smoke test pasca-deploy & terbitkan `RELEASE_REPORT.md` + `HANDOFF.md`.

---

## Konvensi Output di Project (`docs/05-deploy/`)

```text
<project-root>/docs/05-deploy/<slug>/
├── notes/
│   ├── 00-deploy-scan.md
│   └── 01-migration-audit.md
├── DEPLOY_RUNBOOK.md
├── RELEASE_REPORT.md
└── HANDOFF.md
```

---

## Instalasi

### Windows (PowerShell)
```powershell
irm https://raw.githubusercontent.com/mydev-studio/mydev-deploy/main/install.ps1 | iex
```

### macOS / Linux / WSL / Git Bash
```bash
curl -fsSL https://raw.githubusercontent.com/mydev-studio/mydev-deploy/main/install.sh | bash
```

### Verifikasi Script Lokal
```bash
python -m unittest discover -s scripts -p "test_*.py" -v
```
