---
name: paas-container-shipper
description: >-
  Configures the lowest-ops deployment target for solo developers: Vercel,
  Cloudflare Pages/Workers, Railway/Render/Fly.io, self-hosted PaaS
  (Coolify/Dokploy) with optimized multi-stage Dockerfiles, or SemVer GitHub
  Releases / npm / PyPI publishing for CLI and OSS libraries.
---

# PaaS, Container & Package Shipper (`paas-container-shipper`)

Choose the simplest hosting model that matches `ARCH.md` and the solo budget ceiling. Avoid raw Kubernetes, Terraform state sprawl, and manual Nginx/SSL maintenance.

## Target Selection Matrix
1. **Frontend / Fullstack JS (`Next.js`, `Astro`, `Nuxt`, `SvelteKit`):**
   - **Vercel** (`vercel.json` or zero-config + Vercel MCP) or **Cloudflare Pages/Workers** (`wrangler.toml` + Cloudflare MCP).
   - Preview deploys on PRs; `--prod` restricted strictly to `main`.
2. **Managed Fullstack / Backend API (`Node`, `Python`, `Go`, `Rust`, `Rails`, `Laravel`):**
   - **Railway**, **Render** (`render.yaml`), or **Fly.io** (`fly.toml`) with automatic HTTPS and release-command migrations.
3. **Budget-Predictable Self-Hosted PaaS (`Coolify` / `Dokploy` on VPS):**
   - Write a lean, secure **multi-stage `Dockerfile`** (non-root user, minimal Alpine/distroless runtime image, explicit `HEALTHCHECK`, clean `.dockerignore` excluding `.git`, `.env*`, `node_modules`, tests) so Coolify/Dokploy handles SSL, zero-downtime swaps, and S3 DB backups automatically.
4. **CLI / Open-Source Library / Plugin (`oss` mode):**
   - Automated **GitHub Release** + SemVer tag (`v1.0.0`), changelog from Conventional Commits, and registry publish check (`npm publish --dry-run` / `twine check` / `cargo publish --dry-run`) before live release.

## Hard Rules
- Never expose debug ports or dev servers (`next dev`, `uvicorn --reload`) in production configs.
- Verify production build command locally (`exit code 0`) before pushing deployment configs.
