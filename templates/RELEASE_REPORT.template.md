# RELEASE REPORT: <Project / Feature Title>

- **Slug:** `<slug>`
- **Release Version / Tag:** `<e.g., v1.0.0>`
- **Deployed Commit:** `<short-sha>`
- **Live Production URL / Artifact:** `<https://... | package@1.0.0>`
- **Human Launch Gate Approved:** `YES`
- **Release Status:** `LIVE_VERIFIED | ROLLED_BACK | FAILED`

---

## 1. Pre-Deploy Verification Summary
- **Stage 4 QA Gate (`QA_REPORT.md`):** `GO_FOR_DEPLOY`
- **CI Pipeline Run:** `<Pass / Run URL or exit 0>`
- **Migration & Secret Audit:** `PASS (0 destructive migrations, 0 leaked secrets)`

## 2. Fresh Post-Deploy Production Smoke Test Results
| Smoke Check | Target / Command | Result | Notes |
| :--- | :--- | :---: | :--- |
| `SMK-01` Health / Boot | `<GET https://.../api/health>` | `PASS (200 OK)` | `<DB check ok, latency < 200ms>` |
| `SMK-02` Entry / Render | `<GET https://.../>` | `PASS (200 OK)` | `<0 console errors, 0 5xx assets>` |
| `SMK-03` Golden Path Sanity | `<Test account core action>` | `PASS` | `<Verified end-to-end & cleaned test record>` |

## 3. Initial Observability Sanity (First 10 Minutes)
- **Error Tracker (Sentry/Logs):** `0 unhandled exceptions`
- **Uptime Monitor:** `UP`
- **Rollback Needed?** `NO`
